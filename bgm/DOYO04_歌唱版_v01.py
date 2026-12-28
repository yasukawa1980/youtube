"""DOYO04. Full vocal film from the v08 picture, v02 test vocal and Merrow takes."""
import csv
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET
import subprocess as sp
import numpy as np
from scipy.io import wavfile
from scipy import signal

BASE = Path.home() / 'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
FILM = BASE / '映画版_v08_20261228'
TEST = BASE / '映画版_v08_歌唱試作_v02_めろう_20261229/音声素材'
B = Path(__file__).resolve().parent / 'DOYO04_赤とんぼ_映画版'
W = B / '_work/歌唱版_v01'
W.mkdir(parents=True, exist_ok=True)
OUT = W / '納品'
XML = W / 'doyo04_merrow_234.musicxml'
NAME = '赤とんぼ_映画版_v08_めろう歌唱版_v01'
SR = 48000
N = 3875 * 2000
# 山田耕作童謠百曲集 普及版II (1928) pp.14-15. 発音表記、ーは前の母音。
TEXT = [
    'ゆ ー や け こ や け ー の あ か と ん ぼ お わ れ て み た の ー わ ー い つ の ー ひ ー か',
    'や ー ま の は た け ー の く わ の み お こ か ご に つ ん だ ー わ ー ま ぼ ろ ー し ー か',
    'じゅ ー ご で ね え や ー わ よ め に ゆ き お さ と の た よ り ー も ー た え は ー て ー た',
    'ゆ ー や け こ や け ー の あ か と ん ぼ と ま ー っ て い る ー よ ー さ お の ー さ ー き',
]
assert all(len(v.split()) == 31 for v in TEXT)


def score():
    from copy import deepcopy
    root = ET.parse(TEST/'doyo04_verse1.musicxml').getroot()
    part = root.find('part')
    bars = list(part)
    assert len(bars) == 10
    part.clear()
    part.set('id', 'P1')
    part.append(bars[0])
    for verse in TEXT[1:]:
        words = iter(verse.split())
        for m in deepcopy(bars[1:-1]):
            if m.get('number') == '2':
                m.insert(0,deepcopy(bars[0].find('direction')))
            for lyric in m.findall('note/lyric/text'):
                lyric.text = next(words)
            part.append(m)
        assert next(words, None) is None
    part.append(bars[-1])
    for i,m in enumerate(part):
        m.set('number',str(i+1))
    ET.indent(root)
    with XML.open('xb') as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(b'<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n')
        f.write(ET.tostring(root,encoding='utf-8'))
    print(XML)


if __name__ == '__main__' and sys.argv[1:] == ['score']:
    score()


def pcm(path):
    sr, data = wavfile.read(path)
    assert sr == SR and data.dtype.kind == 'i'
    return data.astype(float) / 2**(8*data.dtype.itemsize-1)


def write(path, data):
    peak = np.max(np.abs(data))
    print(path.name, data.shape, 'peak', round(20*np.log10(peak),3))
    assert peak < .999
    sp.run(['ffmpeg','-v','error','-n','-f','f64le','-ar','48000','-ac','2',
            '-i','pipe:0','-c:a','pcm_s24le',path], input=data.astype('<f8').tobytes(),check=True)


def loud(data):
    import re
    log = sp.run(['ffmpeg','-hide_banner','-nostats','-f','f64le','-ar','48000','-ac','2',
                  '-i','pipe:0','-af','ebur128','-f','null','-'],
                 input=data.astype('<f8').tobytes(),stderr=sp.PIPE,check=True).stderr.decode()
    return float(re.findall(r'I:\s+([-0-9.]+) LUFS',log)[-1])


def db(x):
    return 10**(x/20)


def shade(t,x,y):
    r = np.clip((t-x)/(y-x),0.,1.)
    return r*r*(3-2*r)


# Same room and contour as the approved 30.5 second test.
def dress(dry):
    size,sr = len(dry),SR
    t = np.arange(size) / sr
    env = np.interp(t,[0,1.5,2.7,4.3,5.1,6,7.5,9,11,12.2,13.45,14.15,14.62,15.1,
                       16.6,18.2,18.8,19.6,21,23,24.8,26,27.3,28.3,29.1,29.55],
                      [1,1,.6,0,-1.4,-.6,0,.6,0,-.2,-1.3,-3.5,-7,0,
                       -.3,0,-1.5,-.6,0,0,.4,1.5,1.2,.2,-2.5,-8])
    dry = signal.sosfilt(signal.butter(2,100,'highpass',fs=sr,output='sos'),dry)*10**(env/20)
    rng = np.random.default_rng(402)
    def room(taps):
        rt = np.arange(int(1.65*sr))/sr
        ir = rng.normal(size=len(rt))*np.exp(-6.91*rt/1.52)*np.clip((rt-.033)/.045,0,1)
        ir = signal.sosfilt(signal.butter(2,[240,5800],'bandpass',fs=sr,output='sos'),ir)
        ir *= .115/np.linalg.norm(ir)
        for delay, mag in taps:
            ir[round(delay*sr)] += mag
        return signal.fftconvolve(dry,ir)[:size]
    v = dry[:,None] + np.column_stack([room([(.021,.081),(.041,.049),(.063,-.031)]),
                                      room([(.026,.074),(.036,.043),(.057,-.038)])])
    v *= np.clip((30.5-t)/.22,0,1)[:,None]
    return v


# Koto attack positions, in seconds, relative to film time zero.
STARTS = [0.4815,31.15073,61.81998,92.48921]
END = 122.668
DUR = 2*(9*60/52+4.5)


def backing(master):
    # Retain the original instrumental colours, with space for the sung melody.
    src = pcm(master)
    assert src.shape == (N-16,2)
    inst = np.pad(src,((0,16),(0,0)))
    pad = pcm(TEST/'和楽器伴奏.wav')
    cut = [0.,30.667,61.334,92.001,END]
    t = np.arange(round(END*SR))/SR
    gains = [-10.1,-14.0,-10.7,-15.5]
    curve = np.full(len(t),gains[0])
    for i in range(1,4):
        curve += (gains[i]-gains[i-1])*shade(t,cut[i]-.72,cut[i]+.19)
    curve -= 2.2*(1-shade(t,.72,3.4))
    curve += (-1.9-curve)*shade(t,121.18,END)
    inst[:len(t)] *= db(curve[:,None])
    # Restore the koto arpeggios under the sustained flute and sho sections.
    u = np.arange(len(pad)) / SR
    for i,at in enumerate(STARTS):
        start = round((at-.44)*SR)
        air = db([-4.6,-1.,-3.2,-.7][i])
        taper = 1-shade(u,29.86,30.48)
        inst[start:start+len(pad)] += pad * (air*taper)[:,None]
    tail = np.arange(len(t),N)/SR
    inst[len(t):] *= db(-1.9+.95*shade(tail,125,137)+.95*shade(tail,144,153))[:,None]
    assert np.array_equal(inst[153*SR:len(src)],src[153*SR:])
    return inst


def vocals(raw):
    v = np.zeros((N,2))
    first = pcm(TEST/'歌声_めろう.wav')
    audio = pcm(raw)
    assert audio.shape == (4668960,)
    u = np.arange(len(first))/SR
    for i, at in enumerate(STARTS):
        if not i:
            take = first
        else:
            offset = round((3+(i-1)*DUR)*SR)
            dry = audio[offset:offset+len(u)].copy()
            # Cut in the silent interval between verses, before adding room reflections.
            dry *= shade(u,0,.115)*(1-shade(u,29.65,29.92))
            take = dress(dry)
            shape = [[0,.15,-.35,-.1,-.7,-.9],
                     [-.25,-.45,-.8,-.55,-.65,-1.9],
                     [.0,-.45,-.2,-.4,-.45,-2.2]][i-1]
            take *= db(np.interp(u,[0,5,12,16,24,29.42],shape))[:,None]
            gain = [-17.25,-17.95,-17.35][i-1]-loud(take)
            take *= db(gain)
        start = round((at-.44)*SR)
        v[start:start+len(take)] = take
        print('verse',i+1,'at',at,'vocal',loud(take))
    return v


def render(raw, master, preview):
    inst = backing(master)
    voice = vocals(raw)
    mix = voice + inst
    for start, end in zip([0,30.667,61.334,92.001,END],[30.667,61.334,92.001,END,N/SR]):
        sl = slice(round(start*SR),round(end*SR))
        print(start,'backing / mix',loud(inst[sl]),loud(mix[sl]))
    if preview:
        write(W/preview,mix)
        return
    assert not OUT.exists()
    store = OUT/'音声素材'
    store.mkdir(parents=True)
    for f in (TEST/'歌声_めろう.wav',TEST/'和楽器伴奏.wav',TEST/'doyo04_verse1.wav',
              TEST/'doyo04_verse1.musicxml',TEST/'発音_歌唱試作_v01.csv',raw,XML,master):
        shutil.copyfile(f,store/f.name)
    shutil.copyfile(__file__,OUT/Path(__file__).name)
    shutil.copyfile(FILM/'場面表_v08.csv',OUT/'場面表_v08.csv')
    with (TEST/'発音_歌唱試作_v01.csv').open(encoding='utf-8-sig') as f:
        notes = list(csv.reader(f))[1:]
    with (OUT/'歌唱時刻_歌唱版_v01.csv').open('x',encoding='utf-8-sig') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['番','音番号','開始秒_拍基準','音価秒_休符除外','発音','MIDI音高','開始f_最寄り'])
        for k, (s, words) in enumerate(zip(STARTS,TEXT)):
            for (j,t,d,_,p),word in zip(notes,words.split()):
                at = s+float(t)-.44
                w.writerow([k+1,j,round(at,6),min(float(d),3.75),word,p,round(at*24)])
    # Sum the exported 24-bit stems exactly. Never normalize the instrumental coda.
    write(store/'歌声_全4節.wav',voice)
    write(store/'和楽器_全編.wav',inst)
    write(OUT/(NAME+'.wav'),pcm(store/'歌声_全4節.wav')+pcm(store/'和楽器_全編.wav'))
    mux()


def mux():
    sp.run(['ffmpeg','-nostdin','-n','-v','error','-xerror','-i',FILM/'赤とんぼ_映画版_v08.mp4',
            '-i',OUT/(NAME+'.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy',
            '-c:a','aac','-b:a','320k','-metadata:s:a:0','language=jpn',
            '-metadata','title=赤とんぼ ｜ めろう（NEUTRINO）・Whispers of Japan',
            '-movflags','+faststart',OUT/(NAME+'.mp4')],check=True)


if __name__ == '__main__' and sys.argv[1:2] == ['render']:
    render(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else None)
