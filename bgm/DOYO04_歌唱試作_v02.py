"""DOYO04. Reuse v01 picture and accompaniment. Score for NEUTRINO Merrow only."""
from pathlib import Path
import csv
import sys
import xml.etree.ElementTree as ET

BASE = Path.home() / 'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
SRC = BASE / '映画版_v08_歌唱試作_v01_20261228'
WORK = Path(__file__).resolve().parent / 'DOYO04_赤とんぼ_映画版/_work/歌唱試作_v02'
OUT = WORK / '納品'
SCORE = WORK / 'doyo04_verse1.musicxml'


def score():
    WORK.mkdir(exist_ok=True, parents=True)
    with (SRC / '音声素材/発音_歌唱試作_v01.csv').open(encoding='utf-8-sig') as f:
        notes = list(csv.reader(f))[1:]
    kana = dict(zip('yu _ ya ke ko no a ka to m bo o wa re te mi ta i tsu hi'.split(),
                    'ゆーやけこのあかとんぼおわれてみたいつひ'))
    sub = ET.SubElement
    root = ET.Element('score-partwise', version='3.1')
    sub(sub(sub(root, 'part-list'), 'score-part', id='P1'), 'part-name').text = 'Voice'
    part = sub(root, 'part', id='P1')
    timeline = 0
    index = 0
    for bar, count in enumerate([0, 4, 5, 4, 1, 4, 6, 6, 1, 0]):
        bpm = 40 if bar in (4, 8, 9) else 52
        m = sub(part, 'measure', number=str(bar+1))
        if bar == 0:
            a = sub(m, 'attributes')
            sub(a, 'divisions').text = '480'
            sub(sub(a, 'key'), 'fifths').text = '-3'
            t = sub(a, 'time')
            sub(t, 'beats').text = '3'
            sub(t, 'beat-type').text = '4'
            c = sub(a, 'clef')
            sub(c, 'sign').text = 'G'
            sub(c, 'line').text = '2'
        if bar in (0, 4, 5, 8):
            d = sub(m, 'direction', placement='above')
            met = sub(sub(d, 'direction-type'), 'metronome')
            sub(met, 'beat-unit').text = 'quarter'
            sub(met, 'per-minute').text = str(bpm)
            sub(d, 'sound', tempo=str(bpm))
        ticks = 0
        for _, start, length, phone, midi in notes[index:index+count]:
            assert abs(float(start) - timeline - .44) < .00001
            duration = round(float(length) * bpm * 8)
            if count == 1:
                duration = 1200  # 3.75 s plus a breath before the next phrase
            n = sub(m, 'note')
            p = sub(n, 'pitch')
            pitch = int(midi)
            name = {0:'C', 3:'Eb', 5:'F', 7:'G', 10:'Bb'}[pitch % 12]
            sub(p, 'step').text = name[0]
            if len(name) == 2:
                sub(p, 'alter').text = '-1'
            sub(p, 'octave').text = str(pitch//12-1)
            def notation(note, units):
                sub(note, 'duration').text = str(units)
                sub(note, 'type').text = {240:'eighth',480:'quarter',720:'quarter',960:'half'}[units]
                if units == 720:
                    sub(note, 'dot')
            if duration == 1200:
                sub(n, 'duration').text = '960'
                sub(n, 'tie', type='start')
                sub(n, 'type').text = 'half'
                sub(sub(n, 'notations'), 'tied', type='start')
            else:
                notation(n, duration)
            sub(sub(n, 'lyric', number='1'), 'text').text = kana[phone]
            if duration == 1200:
                tail = sub(m, 'note')
                tail.append(ET.fromstring(ET.tostring(p)))
                sub(tail, 'duration').text = '240'
                sub(tail, 'tie', type='stop')
                sub(tail, 'type').text = 'eighth'
                sub(sub(tail, 'notations'), 'tied', type='stop')
            timeline += duration / (8*bpm)
            ticks += duration
        index += count
        if ticks < 1440:
            n = sub(m, 'note')
            sub(n, 'rest', **({'measure':'yes'} if not ticks else {}))
            sub(n, 'duration').text = str(1440-ticks)
            if ticks:
                sub(n, 'type').text = 'eighth'
                timeline += (1440-ticks) / (8*bpm)
    assert index == len(notes) == 31
    ET.indent(root)
    with SCORE.open('xb') as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(b'<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n')
        f.write(ET.tostring(root, encoding='utf-8'))
    print(SCORE)


if __name__ == '__main__' and sys.argv[1:] == ['score']:
    score()


def render(raw):
    import shutil
    import subprocess as sp
    import re
    import numpy as np
    from scipy.io import wavfile
    from scipy import signal

    sr = 48000
    size = 1464000
    source = SRC / '赤とんぼ_歌唱試作_v01_1番.mp4'
    stem = SRC / '音声素材/和楽器伴奏.wav'
    assets = OUT / '音声素材'
    movie = OUT / '赤とんぼ_歌唱試作_v02_めろう_1番.mp4'
    compare = OUT / '赤とんぼ_聴き比べ_v01からv02めろう.mp4'
    if OUT.exists():
        raise FileExistsError(OUT)
    assets.mkdir(parents=True)
    for f in [raw, stem, SCORE, SRC / '音声素材/発音_歌唱試作_v01.csv']:
        shutil.copyfile(f, assets / f.name)
    shutil.copyfile(SRC / '場面表_歌唱試作_v01.csv', OUT / '場面表_歌唱試作_v02.csv')
    shutil.copyfile(__file__, OUT / Path(__file__).name)

    def pcm(path):
        rate, data = wavfile.read(path)
        assert rate == sr and data.dtype.kind == 'i'
        return data.astype(float) / 2**(8*data.dtype.itemsize-1)

    def write(path, data):
        assert np.max(np.abs(data)) < .999
        sp.run(['ffmpeg','-v','error','-n','-f','f64le','-ar','48000','-ac','2',
                '-i','pipe:0','-c:a','pcm_s24le',path], input=data.astype('<f8').tobytes(),check=True)

    def lufs(data):
        log = sp.run(['ffmpeg','-hide_banner','-nostats','-f','f64le','-ar','48000','-ac','2',
                      '-i','pipe:0','-af','ebur128','-f','null','-'],
                     input=data.astype('<f8').tobytes(),stderr=sp.PIPE,check=True).stderr.decode()
        return float(re.findall(r'I:\s+([-0-9.]+) LUFS',log)[-1])

    backing = pcm(stem)
    first = pcm(source.with_suffix('.wav'))
    dry = pcm(raw)[sr*3:sr*3+size]
    assert dry.shape == (size,) and backing.shape == first.shape == (size,2)
    # Keep the singer's original intonation. Make room for the koto on high notes and phrase ends.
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
    target = lufs(first)
    gain = 0.
    for _ in range(4):
        delta = target - lufs(backing + v*10**(gain/20))
        if abs(delta) < .06:
            break
        gain += delta * 1.16
    v *= 10**(gain/20)
    print('Vocal gain dB',gain,'LUFS v01, v02',target,lufs(backing+v))
    write(assets / '歌声_めろう.wav',v)
    master = movie.with_suffix('.wav')
    write(master,backing+v)
    def ff(*args):
        sp.run(['ffmpeg','-nostdin','-v','error','-n',*args],check=True)
    opts = ['-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart']
    ff('-i',source,'-i',master,'-map','0:v','-map','1:a',*opts,movie)
    ff('-i',source,'-map','0:v','-c:v','copy',WORK / 'picture.mp4')
    listing = WORK / 'twice.txt'
    with listing.open('x') as f:
        f.write("file 'picture.mp4'\nduration 30.500\n"*2)
    ff('-f','concat','-i',listing,'-i',source.with_suffix('.wav'),'-i',master,
       '-filter_complex','[1:a][2:a]concat=n=2:v=0:a=1[mix]','-map','0:v','-map','[mix]',*opts,compare)


if __name__ == '__main__' and sys.argv[1:2] == ['render']:
    render(Path(sys.argv[2]))
