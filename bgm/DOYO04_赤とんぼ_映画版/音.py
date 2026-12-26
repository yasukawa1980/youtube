"""赤とんぼ映画版の音。03_赤とんぼ.wav の5回分をつなぎ、楽器ごとの音量差を縮める。/usr/bin/python3 音.py"""
import subprocess as sp, re, json
SRC='/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/03_赤とんぼ.wav'
P=30.667; S0=8.10
SEG=[('箏',S0,S0+P),('尺八',S0+P,S0+2*P),('箏高音',S0+2*P,S0+3*P),('笙',S0+3*P,S0+4*P),('尺八おわり',376.28,415.07)]
AIM=[-17.0,-16.0,-17.5,-15.5,-15.5]; X=0.20
def lufs(a,b,src=SRC):
    e=sp.run(['ffmpeg','-hide_banner','-nostats','-ss',str(a),'-t',str(b-a),'-i',src,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
f=[];cur=0;marks=[]
for i,((n,a,b),t) in enumerate(zip(SEG,AIM)):
    L,pk=lufs(a,b); g=t-L; marks.append(dict(name=n,start=round(cur,3),src=[round(a,3),b],lufs=L,gain=round(g,1)))
    f.append(f'[0:a]atrim={a}:{b+(X if i<4 else 0)},asetpts=PTS-STARTPTS,volume={g:.2f}dB[s{i}]'); cur+=b-a
p='s0'
for i in range(1,5): f.append(f'[{p}][s{i}]acrossfade=d={X}:c1=qsin:c2=qsin[m{i}]'); p=f'm{i}'
f.append(f'[{p}]afade=t=in:d=0.3,alimiter=limit=0.7:attack=5:release=120:level=false:latency=1[o]')
sp.run(['ffmpeg','-v','error','-y','-i',SRC,'-filter_complex',';'.join(f),'-map','[o]','-ar','48000','-c:a','pcm_s24le','work/master.wav'],check=True)
d=float(sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','work/master.wav'],capture_output=True,text=True).stdout)
r=dict(marks=marks,duration=d,out=lufs(0,d,'work/master.wav'))
json.dump(r,open('音の区切り.json','w'),ensure_ascii=False,indent=1); print(json.dumps(r,ensure_ascii=False,indent=1))
