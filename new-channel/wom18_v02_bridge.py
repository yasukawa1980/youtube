"""High-profile 4:2:0 I_PCM/P-skip boundary samples. Unmodified pixels are lossless.

A cut can fall inside a v01 GOP. Reference pictures on the other side of the
cut cannot be copied independently. Use exact PCM macroblocks only across that
short boundary, copying unchanged macroblocks from the previous frame.
"""
import re
import struct
import subprocess
import numpy as np

def ue(n):
    binary=bin(n+1)[2:]
    return '0'*(len(binary)-1)+binary

def align(bits,trail=False):
    bits+='1' if trail else ''
    bits+='0'*(-len(bits)%8)
    return int(bits,2).to_bytes(len(bits)//8,'big')

def nal(header,data):
    # Escape 00 00 00/01/02/03, including overlapping runs of zeros.
    data=re.sub(rb'\x00\x00(?=[\x00-\x03])',b'\x00\x00\x03',data)
    return bytes([header])+data

def parameters(w,h,level):
    mbw,mbh=(w+15)//16,(h+15)//16
    sps=ue(2)+ue(1)+ue(0)*2+'00'+ue(0)+ue(2)+ue(1)+'0'+ue(mbw-1)+ue(mbh-1)+'11'
    crop=(h%16!=0)
    sps+=str(int(crop))
    if crop:sps+=ue(0)*3+ue((mbh*16-h)//2)
    # Annex E: limited-range BT.709. 30 Hz presentation comes from MP4 time tables.
    vui='001'+'101'+'0'+'1'+'00000001'*3+'000000'
    sps=nal(0x67,bytes([100,0,level])+align(sps+'1'+vui,True))
    pps=ue(2)*2+'00'+ue(0)*3+'000'+ue(0)*3+'100'
    return sps,nal(0x68,align(pps,True))

def blocks(raw,w,h):
    out=[]
    for i,(offset,width,height,side) in enumerate([(0,w,h,16),(w*h,w//2,h//2,8),(w*h*5//4,w//2,h//2,8)]):
        a=np.frombuffer(raw,np.uint8,count=width*height,offset=offset).reshape(height,width)
        if height%side:a=np.pad(a,((0,-height%side),(0,0)),mode='edge')
        out.append(a.reshape(-1,side,width//side,side).transpose(0,2,1,3).reshape(-1,side*side))
    return np.concatenate(out,axis=1)

def samples(src,a,b,s,box):
    w,h=1920*s,1080*s
    cmd=['ffmpeg','-v','error','-threads','1','-filter_threads','1','-ss',f'{int(a*1e6/30)/1e6:.6f}','-i',src,'-map','0:v','-an']
    if box:
        x,y,r,z=box
        cmd+=['-vf',f'drawbox=x={x}:y={y}:w={r-x+1}:h={z-y+1}:t={2*s}:c=0x873b2e']
    cmd+=['-frames:v',str(b-a),'-pix_fmt','yuv420p','-threads:v','1','-f','rawvideo','-']
    prev=None
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for i in range(b-a):
            buf=proc.stdout.read(w*h*3//2)
            if len(buf)!=w*h*3//2:raise ValueError(('short decode',src,a,i))
            cur=blocks(buf,w,h)
            intra=i==0
            header=ue(0)+ue(2 if intra else 0)+ue(2)+format(i%16,'04b')
            header+=(ue(0)+'00') if intra else '000' # ref override, ref list, ref marking
            header+=ue(0)+ue(1) # slice QP delta, disable deblocking
            pos=0
            changed=range(len(cur)) if intra else np.flatnonzero(np.any(prev!=cur,axis=1))
            data=bytearray()
            for j in changed:
                j=int(j)
                header+=ue(25) if intra else ue(j-pos)+ue(30)
                data.extend(align(header));data.extend(cur[j]);header='';pos=j+1
            if not intra and pos<len(cur):header+=ue(len(cur)-pos)
            data.extend(align(header,True))
            unit=nal(0x65 if intra else 0x41,data)
            yield a+i,intra,struct.pack('>I',len(unit))+unit
            prev=cur
        if proc.wait():raise RuntimeError(cmd)
