"""24fps H.264のキーフレーム間を再描画。カット外の映像はコピーし、音声はPCMから一度だけAAC化。"""
import json
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.io import wavfile

def run(*args):
    sp.run(['ffmpeg','-v','error','-n',*map(str,args)],check=True)

def audio(src,out,process):
    rate,x=wavfile.read(src)
    assert rate==48000 and x.shape[1]==2
    for start,end,func in process:
        a,b=round(start*rate),round(end*rate)
        q=x[a:b].astype(float)
        q=func(q, np.arange(len(q))[:,None]/rate+start)
        assert abs(q).max()<2**(8*x.itemsize-1)
        x[a:b]=q.round().astype(x.dtype)
    # Preserve bit depth, including PCM24 stored left-aligned by scipy.
    bits=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=bits_per_sample','-of','json',str(src)]))['streams'][0]['bits_per_sample']
    sp.run(['ffmpeg','-n','-v','error','-f',f's{x.itemsize*8}le','-ar',str(rate),'-ac','2',
            '-i','pipe:0','-c:a',f'pcm_s{bits}le',str(out)],input=memoryview(x),check=True)

def patch(src,out,wav,start,stop,total,draw,crf,bitrate):
    assert not out.exists() and 0<start<stop<=total
    keys=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets',
        '-show_entries','packet=pts,flags','-of','csv=p=0',str(src)],text=True)
    pts=[int(s.split(',')[0]) for s in keys.splitlines() if ',K' in s]
    assert start*512 in pts and (stop==total or stop*512 in pts)
    with TemporaryDirectory(dir=out.parent,prefix='render02_') as tmp:
        root=Path(tmp)
        run('-i',src,'-map','0:v:0','-c:v','copy','-frames:v',start,root/'a.mp4')
        p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080',
            '-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-c:v','libx264','-preset','veryfast','-threads','2','-crf',str(crf),str(root/'b.mp4')],stdin=sp.PIPE)
        try:
            for k in range(start,stop):
                if (k-start)%96==0: print(out.name,k,stop,flush=True)
                frame=draw(k)
                assert frame.shape==(1080,1920,3) and frame.dtype==np.uint8
                p.stdin.write(memoryview(np.ascontiguousarray(frame)))
        finally:
            p.stdin.close()
            status=p.wait()
        assert status==0
        lines=f'file a.mp4\nduration {start/24:.9f}\nfile b.mp4\nduration {(stop-start)/24:.9f}\n'
        if stop<total:
            run('-ss',f'{stop/24:.9f}','-i',src,'-map','0:v:0','-c:v','copy',root/'c.mp4')
            lines+='file c.mp4\n'
        (root/'list').write_text(lines)
        run('-f','concat','-i',root/'list','-i',wav,'-map','0:v','-map','1:a','-c:v','copy',
            '-c:a','aac','-b:a',bitrate,'-movflags','+faststart',out)

def preview(src,out):
    run('-i',src,'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-threads','4',
        '-preset','veryfast','-crf',23,'-c:a','copy','-movflags','+faststart',out)
