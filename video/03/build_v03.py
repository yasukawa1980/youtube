"""第3話 v03。/usr/bin/python3 -B video/03/build_v03.py
v02の本編、Swift組版、全体音声v04から再現。既存ファイルは上書きしない。
"""
import argparse
import hashlib
import json
import subprocess as sp
from pathlib import Path

import cv2
import numpy as np
import build_v02 as old

R = Path(__file__).resolve().parent
BUILD = R / 'build'
SSD = Path('/Volumes/ESD-EPB/BGM/みずいろ商店街の歌')
BASE = SSD / '第3話_試写v02'
NAME = '終電のレモンソーダ_試写v03'
RATE, N, END = 24, 8958, 9126
FPS = str(RATE)
SRC = BASE / '終電のレモンソーダ_試写v02.mp4'
CASES = [('', 498, '39420e9dae5a33e51ce021e7b7cc3235'),
         ('_字幕なし', 482, '125db3be80faaa726e0fb572933b6463')]


def md5(p):
    h = hashlib.md5()
    with p.open('rb') as f:
        for part in iter(lambda: f.read(1024*1024), b''):
            h.update(part)
    return h.hexdigest()


def ff(*args):
    sp.run(['ffmpeg', '-nostdin', '-n', '-v', 'error', '-xerror', *map(str, args)], check=True)


def packets(p):
    return sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'a',
        '-show_packets', '-show_entries', 'packet=pts,size,data_hash', '-show_data_hash',
        'sha256', '-of', 'csv', str(p)]).splitlines()


def cards(work):
    # 承認版のSwiftを読み込み、同じ背景と組版を別レイヤーで動画に渡す。
    src = (R/'series_cards_v01.swift').read_text().split('let sheet=canvas(')[0]
    src += """
for i in [0,2] {
    let art=canvas(), type=canvas()
    place(art,"絵/"+sources[i]+".png")
    if i==0 {fade(art,0,684,0.94)} else {fade(art,0,516,0.86)}
    layers(i,type)
    let clean=canvas()
    clean.draw(art.makeImage()!,in:CGRect(x:0,y:0,width:1920,height:1080))
    if i==0 {sign(clean)}
    try save(clean,ids[i]+"_clean.png")
    art.draw(type.makeImage()!,in:CGRect(x:0,y:0,width:1920,height:1080))
    try save(art,ids[i]+"_full.png")
    try save(art,ids[i]+".jpg")
}
"""
    code = work/'plates.swift'
    code.write_text(src)
    sp.run(['swift','-module-cache-path',str(work/'cache'),str(code),str(work)],cwd=R,check=True)
    for key in ['OP1_駅名標','ED1_朝の商店街']:
        jpg = key+'.jpg'
        assert md5(work/jpg) == md5(BUILD/'共通カード_v01'/jpg), jpg


def smooth(x):
    x = max(0., min(1., x))
    return x*x*(3.-2.*x)


def blend(a, b, t):
    return cv2.addWeighted(a, 1-t, b, t, 0)


def encode(out, seq):
    cmd = ['ffmpeg','-nostdin','-n','-v','error','-xerror','-f','rawvideo',
           '-pix_fmt','bgr24','-s','1920x1080','-framerate',FPS,'-i','-',
           '-c:v','libx264','-preset','veryfast','-crf','12','-threads','4',
           '-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709',
           '-color_trc','bt709','-vf','scale=out_color_matrix=bt709',str(out)]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for frame in seq:
            proc.stdin.write(memoryview(frame))
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(out)


def segment(work, stop, burn):
    clean = cv2.imread(str(work/'OP1_駅名標_clean.png'))
    title = cv2.imread(str(work/'OP1_駅名標_full.png'))
    for k in range(170, stop):
        if not 245 <= k < 336:
            yield old.frame(old.at(k), k, burn)
            continue
        # 10.4秒までの歌詞は保持。旧題字は使用しない。
        t = k/RATE
        opacity = max(0., min(1., (t-10.6)/.3, (13.7-t)/.3)) if burn else 0.
        f = blend(clean, title, opacity) if opacity else clean
        if k < 257:
            f = blend(old.frame(3, k, burn and t < 10.4), f, smooth((k-244)/13))
        if k >= 320:
            f = blend(f, old.pic(4, k), smooth((k-319)/17))
        yield f


def ending(work, burn):
    card = cv2.imread(str(work/('ED1_朝の商店街_'+('full' if burn else 'clean')+'.png')))
    black = np.zeros_like(card)
    for i in range(168):
        if i < 24:
            yield black
        elif i < 36:
            yield blend(black, card, smooth((i-23)/12))
        elif i < 144:
            yield card
        else:
            yield blend(black, card, smooth((167-i)/24))


def verify_fade(path):
    # 最終24コマを動画から読み戻し、輝度が単調に下がり、黒で終わることを確認。
    pixels = sp.check_output(['ffmpeg','-v','error','-xerror','-sseof','-1',
        '-i',str(path),'-an','-vf','scale=160:90,format=gray','-f','rawvideo','-'])
    y = np.frombuffer(pixels,dtype='uint8').reshape(24,-1).mean(axis=1)
    print('ED',np.round(y,2),flush=True)
    assert y[0]>30 and np.all(np.diff(y)<=0) and y[-1]<0.1


def render(work, dest, suffix, stop, audio):
    burn = not suffix
    src = BASE/(SRC.stem+suffix+'.mp4')
    d = work/('main' if burn else 'clean')
    d.mkdir()
    # 既存の独立したキーフレーム境界で映像をつなぐ。
    ff('-i',src,'-map','0:v','-c','copy','-frames:v',170,d/'first.mp4')
    ff('-ss',f'{stop/RATE:.6f}','-i',src,'-map','0:v','-c','copy',d/'body.mp4')
    encode(d/'op.mp4', segment(work,stop,burn))
    finish(work,dest,suffix,stop,audio)


def finish(work,dest,suffix,stop,audio):
    burn = not suffix
    d = work/('main' if burn else 'clean')
    encode(d/'ed.mp4', ending(work,burn))
    pieces = [('first',170), ('op',stop-170), ('body',N-stop), ('ed',END-N)]
    playlist = d/'join.txt'
    playlist.write_text(''.join(f"file '{s}.mp4'\nduration {n/RATE:.9f}\n" for s,n in pieces))
    out = dest/(NAME+suffix+'.mp4')
    ff('-f','concat','-safe','0','-i',playlist,'-i',audio,'-map','0:v','-map','1:a',
       '-c','copy','-movflags','+faststart',out)
    spec = json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(out)]))
    v,a = spec['streams']
    assert (int(v['nb_frames']), v['r_frame_rate'],v['width'],v['height']) == (END,'24/1',1920,1080)
    assert all(float(s['duration'])==END/RATE and not float(s['start_time']) for s in [v,a])
    assert packets(out) == packets(audio)
    verify_fade(out)
    print(out, md5(out),flush=True)


def table(data, dest):
    data.update(version='試写v03',frames=END,length=END/RATE,
                audio_tail={'start':373.25,'end':380.25,'silence':True})
    shots = data['shots']
    shots[3].update(img='OP1',source='video/03/絵/編集用/A15_月なし.png',zoom=[1,1],
        anchor=[.5,.5],fx='OP1',dissolve=16,description='駅名標。最初の12コマで旧車窓から溶かす',
        transition_source=old.shots[3],card='video/03/build/共通カード_v01/OP1_駅名標.jpg')
    shots[2]['transition_to'] = 'L04.transition_source'
    data['cards'] = {'script':'video/03/series_cards_v01.swift',
        'OP1':{'sign':'みずいろ / MIZUIRO','series':'みずいろ商店街の歌','episode':'第三話',
               'title_interval':[10.6,13.7],'title_fade_seconds':.3},
        'ED1':{'title':['みずいろ商店街の歌','Stories from Mizuiro','Whispers of Japan'],
               'fade_in_frames':12,'fade_out_frames':24}}
    for key, start, stop, img, text in [('L96',N,8982,'black','暗転後の黒'),
            ('L97',8982,END,'ED1','朝の商店街。最後の24コマで暗転')]:
        shot = dict(id=key,first=start,stop=stop,start=start/RATE,end=stop/RATE,img=img,
            description=text,source=None,era='共通',zoom=[1,1],anchor=[.5,.5],dissolve=0,fx=img)
        if img=='ED1':
            shot.update(source='video/03/絵/冬の朝_みずいろ商店街_v01.png',
                        card='video/03/build/共通カード_v01/ED1_朝の商店街.jpg')
        shots.append(shot)
    assert all(a['stop']==b['first'] for a,b in zip(shots,shots[1:]))
    with (dest/'timeline_v03.json').open('x') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=BUILD/'第3話_試写v03')
    args = p.parse_args()
    dest = args.out.resolve()
    data = json.loads((R/'timeline_v02.json').read_text())
    assert data['shots']==old.shots and data['text']==old.E
    for suffix,_,expected in CASES:
        assert md5(BASE/(SRC.stem+suffix+'.mp4'))==expected
    wav = BUILD/'全体音声_v04.wav'
    assert md5(wav)=='0e4524721b4b180fa0e84930a3b960fd'
    dest.mkdir(parents=True, exist_ok=False)
    work = dest/'_work'
    work.mkdir()
    cards(work)
    audio = work/'audio.m4a'
    ff('-i',wav,'-af','apad=pad_dur=7','-c:a','aac','-b:a','320k',audio)
    orig = packets(SRC)
    assert len(orig)==17498 and packets(audio)[:len(orig)]==orig
    for suffix,stop,_ in CASES:
        render(work, dest, suffix, stop, audio)
    table(data,dest)
    mobile(dest)


def mobile(dest):
    ff('-i',dest/(NAME+'.mp4'),'-vf','scale=960:540:flags=lanczos','-c:v','libx264',
       '-preset','veryfast','-crf','21','-c:a','copy','-movflags','+faststart',
       dest/(NAME+'_スマホ.mp4'))
    verify_fade(dest/(NAME+'_スマホ.mp4'))


if __name__=='__main__':
    main()
