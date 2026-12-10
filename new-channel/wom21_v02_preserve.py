"""Retain v01 pixels outside T07-A after v01-style single-encoder assembly."""
import argparse
from itertools import pairwise
from wom18_v02_splice import avcc, packets, file_samples, write_track
from wom18_v02_bridge import samples, parameters
from wom21_revision_v02 import ROOT, V01, KEY, master, subtitle_path, assembled
from wom21_voice import read, save
from wom21_render import run, FF


def config(src, revised, scale, bridge):
    head, sets, tail = avcc(src)
    new_head, new_sets, new_tail = avcc(revised)
    assert (head, tail) == (new_head, new_tail)
    assert all(group[:1] == new for group, new in zip(sets, new_sets))
    if bridge:
        for group, unit in zip(sets, parameters(1920*scale,1080*scale,head[3])):
            if unit not in group:
                assert len(group)==1
                group.append(unit)
    sps, pps = sets
    def pack(units):
        return b''.join(len(unit).to_bytes(2,'big')+unit for unit in units)
    return head+bytes([224+len(sps)])+pack(sps)+bytes([len(pps)])+pack(pps)+tail


def preserve(lang, scale, sub):
    src, out = master(lang,scale,V01), master(lang,scale)
    if sub:
        src, out = subtitle_path(src), subtitle_path(out)
    raw = assembled(out)
    shot = next(s for s in read(V01/lang/'records/shot_plan.json') if s['key']==KEY)
    splice_shot(src, out, raw, shot, scale, ROOT, ('v01', 'v02'))


def splice_shot(src, out, raw, shot, scale, root, versions):
    folder = raw.parent
    old, new = packets(src), packets(raw)
    n = len(old)
    assert n == len(new)
    a,b = shot['start'],shot['end']
    def keys(index):
        return sorted(f for f,k,*_ in index if k)+[n]
    regions = []
    for source,index,p,q in [(src,old,0,a),(raw,new,a,b),(src,old,b,n)]:
        for left,right in pairwise(keys(index)):
            start,end = max(p,left),min(q,right)
            if start>=end:
                continue
            mode = 'copy' if (start,end)==(left,right) else 'exact'
            if regions and regions[-1][:2]==(source,mode) and regions[-1][3]==start:
                regions[-1] = source,mode,regions[-1][2],end
            else:
                regions.append((source,mode,start,end))
    conf = config(src,raw,scale,any(mode=='exact' for _,mode,_,_ in regions))
    def groups():
        for source,mode,start,end in regions:
            if mode=='copy':
                rows = old if source==src else new
                yield end,file_samples(source,[r for r in rows if start<=r[0]<end],0)
            else:
                yield end,samples(source,start,end,scale,None)
    temp = folder/(out.stem+'.video.mp4')
    write_track(src,temp,conf,n,groups())
    part = out.with_suffix('.preserve.mp4')
    run([*FF,'-i',temp,'-i',src,'-map','0:v:0','-map','1:a:0','-c','copy',
         '-video_track_timescale',15360,'-movie_timescale',48000,'-movflags','+faststart',part])
    part.replace(out)
    save(root/'records'/(out.stem+'_regions.json'),[
        dict(source=versions[0] if f==src else versions[1],mode=mode,start=p,end=q) for f,mode,p,q in regions])
    print(out.name,[(m,p,q) for _,m,p,q in regions],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lang',choices=['en','ja'])
    parser.add_argument('scale',type=int,choices=[1,2])
    parser.add_argument('--sub',action='store_true')
    args=parser.parse_args()
    preserve(args.lang,args.scale,args.sub)
