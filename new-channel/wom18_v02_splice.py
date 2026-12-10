"""Splice H.264 samples with their presentation order; keep the v01 MP4 audio.

Original closed GOPs, replacement cards and exact boundary slices use separate
parameter-set IDs in a single AVC configuration. Preserve the original edit
list and track timescale. FFmpeg interleaves the resulting tracks for delivery.
"""
import json
import struct
import subprocess
import sys
from itertools import groupby
from wom18_v02_layout import V1,WORK,OUT,SHOTS,RECORD
from wom18_v02_render import CUE
from wom18_v02_bridge import samples,parameters
from wom18_voice import read,save
from wom18_render import FF,run

u32=struct.Struct('>I')
def atom(tag,data):return u32.pack(8+len(data))+tag+data
def atoms(data):
    i=0
    while i<len(data):
        n,tag=struct.unpack_from('>I4s',data,i)
        assert n>=8 and i+n<=len(data)
        yield tag,data[i+8:i+n]
        i+=n

def moov(src):
    with src.open('rb') as f:
        while buf:=f.read(8):
            n,tag=struct.unpack('>I4s',buf)
            if tag==b'moov':return f.read(n-8)
            f.seek(n-8,1)
    raise ValueError(src)

def child(data,key):return next(v for tag,v in atoms(data) if tag==key)
def video_trak(movie):
    return next(v for t,v in atoms(movie) if t==b'trak' and child(child(v,b'mdia'),b'hdlr')[8:12]==b'vide')
def table(trak):return child(child(child(trak,b'mdia'),b'minf'),b'stbl')
def avcc(src):
    stsd=child(table(video_trak(moov(src))),b'stsd')
    avc1=child(stsd[8:],b'avc1')
    data=child(avc1[78:],b'avcC')
    n=data[5]&31
    sets=[];i=6
    for j in range(2):
        arr=[]
        for _ in range(n):
            size=int.from_bytes(data[i:i+2],'big');i+=2
            arr.append(data[i:i+size]);i+=size
        sets.append(arr)
        if j==0:n=data[i];i+=1
    return data[:5],sets,data[i:]

def packets(src):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts,dts,pos,size,flags','-of','json',src]))['packets']
    return [(int(v['pts'])//512,'K' in v['flags'],int(v['pos']),int(v['size'])) for v in data]

def file_samples(src,index,offset):
    with src.open('rb') as f:
        for pts,key,pos,size in index:
            f.seek(pos);yield pts+offset,key,f.read(size)

def replace(data,which):
    return b''.join(atom(k,which.get(k,v)) for k,v in atoms(data))

def full_table(tag,fmt,rows):
    return atom(tag,bytes(4)+u32.pack(len(rows))+b''.join(struct.pack(fmt,*r) for r in rows))

def write_track(src,temp,conf,n,groups):
    sizes=[];sync=[];composition=[]
    with temp.open('w+b') as f:
        f.write(atom(b'ftyp',b'isom\0\0\2\0isomiso2avc1mp41'))
        start=f.tell();f.write(bytes(4)+b'mdat')
        for b,it in groups:
            for pts,is_key,buf in it:
                i=len(sizes)
                if is_key:sync.append((i+1,))
                composition.append((pts-i+2)*512)
                sizes.append((len(buf),));f.write(buf)
            assert len(sizes)==b
        end=f.tell();f.seek(start);f.write(u32.pack(end-start));f.seek(end)
        movie=moov(src);trak=video_trak(movie)
        mdia=child(trak,b'mdia');minf=child(mdia,b'minf');stbl=table(trak)
        stsd=child(stbl,b'stsd');entry=child(stsd[8:],b'avc1')
        stsd=stsd[:8]+atom(b'avc1',entry[:78]+replace(entry[78:],{b'avcC':conf}))
        counts=[(sum(1 for _ in g),v) for v,g in groupby(composition)]
        assert min(composition)>=0 and n==len(sizes)
        tables=(atom(b'stsd',stsd)+full_table(b'stts','>II',[(n,512)])+full_table(b'ctts','>II',counts)
                +full_table(b'stss','>I',sync)+full_table(b'stsc','>III',[(1,n,1)])
                +atom(b'stsz',bytes(8)+u32.pack(n)+b''.join(u32.pack(x[0]) for x in sizes))
                +full_table(b'stco','>I',[(start+8,)]))
        track=replace(trak,{b'mdia':replace(mdia,{b'minf':replace(minf,{b'stbl':tables})})})
        f.write(atom(b'moov',atom(b'mvhd',child(movie,b'mvhd'))+atom(b'trak',track)))

def splice(lang,s,review=False):
    suf='_subtitled_review' if review else ''
    src=next((V1/'deliverables').glob(f'*_{lang}_v01{suf}_{1080*s}p30.mp4'))
    OUT.mkdir(parents=True,exist_ok=True)
    out=OUT/src.name.replace('v01','v02')
    if out.exists():return
    folder=WORK/f'{lang}_{s}'
    source=packets(src);n=len(source)
    plan=read(V1/lang/'records/shot_plan.json')
    old=read(V1/lang/('records/render_shots'+('_4k' if s==2 else '')+'.json'))
    sh=next(x for x in old if x['key']=='H08-A')
    ox,oy,_,_=sh['stages'][-1]['geometry']['output_box']
    # Head, beard and both horns in the source engraving.
    box=[round(ox+x-4088*.77) if i%2==0 else round(oy+x-3238*.43)
         for i,x in enumerate([3173,1400,3375,1656])]
    mode=['boundary']*n
    clips={}
    for sh in plan:
        k=sh['key']
        if k not in SHOTS:continue
        a,b=sh['start'],sh['end']
        if k=='H08-A':a=CUE[lang]
        else:clips[k]=folder/(k+('_sub' if review else '')+'.mp4')
        mode[a:b]=[k]*(b-a)
    keys=sorted(f for f,key,_,_ in source if key)+[n]
    for a,b in zip(keys,keys[1:]):
        if all(v=='boundary' for v in mode[a:b]):mode[a:b]=['original']*(b-a)
    regions=[];pos=0
    for k,g in groupby(mode):
        length=sum(1 for _ in g);regions.append((k,pos,pos+length));pos+=length
    parts=[avcc(src),*(avcc(f) for f in clips.values())]
    head,_,tail=parts[0]
    extra=parameters(1920*s,1080*s,head[3])
    sps,pps=[list(dict.fromkeys([v for _,sets,_ in parts for v in sets[i]]+[extra[i]])) for i in range(2)]
    assert len(sps)==len(pps)==3
    conf=head+bytes([224+len(sps)])+b''.join(len(v).to_bytes(2,'big')+v for v in sps)+bytes([len(pps)])+b''.join(len(v).to_bytes(2,'big')+v for v in pps)+tail
    def region_samples(k,a,b):
        if k=='original':return file_samples(src,[v for v in source if a<=v[0]<b],0)
        elif k in clips:return file_samples(clips[k],packets(clips[k]),a)
        else:return samples(src,a,b,s,box if k=='H08-A' else None)
    temp=folder/('video'+suf+'.mp4')
    write_track(src,temp,conf,n,((b,region_samples(k,a,b)) for k,a,b in regions))
    part=out.with_suffix('.part.mp4')
    # Some bundled libass builds signal the filter time base as the codec rate.
    # Match the source level and 30 Hz timing in every review parameter set.
    headers=['-bsf:v','h264_metadata=level=4:tick_rate=60/1'] if review else []
    run([*FF,'-i',temp,'-i',src,'-map','0:v','-map','1:a','-c','copy',*headers,'-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',part])
    part.replace(out)
    save(RECORD/(out.stem+'_splice.json'),dict(regions=regions,horn_box=box,horn_frame=CUE[lang]))
    print(out.name,out.stat().st_size,flush=True)

if __name__=='__main__':splice(sys.argv[1],int(sys.argv[2]),'sub' in sys.argv[3:])
