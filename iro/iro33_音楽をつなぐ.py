"""IRO33 の1時間の音を組む（Claude 2026-12-28）。

曲順は bgm/volumes/iro33.yaml の order_tracks（16曲・1回ずつ）。1曲ごとに頭と尾の無音を切り（−50dB）、
検品の LUFS から −14 LUFS に合わせ、4秒の等電力クロスフェードでつなぐ（IRO08 と同じ4秒）。最後は6秒フェード。
出力：ESD-02 の music_bed.wav（48kHz・24bit）と 選曲と時刻.json（本編の音の頭を0とする秒）
"""
import json, os, re, subprocess
from pathlib import Path
import numpy as np

SR, XF, TARGET = 48000, 4.0, -14.0
ROOT = Path(__file__).resolve().parent
SSD = Path('/Volumes/ESD-02/IRO/IRO33_素材_大掃除1時間')
SRC = Path('/Volumes/ESD-02/Suno書き出し/IRO33_全36曲')
QC = json.loads((ROOT / 'iro33_全曲検品.json').read_text())
ORDER = re.findall(r'- (\S+)\.wav', (ROOT.parent / 'bgm/volumes/iro33.yaml').read_text().split('order_tracks:')[1])
KIND = dict(A='クラリネット', B='トロンボーン', C='オルガン', D='ハーモニカ', E='ユーフォニアム', F='チェレスタ')  # 生成指示の主役


def load(name):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC / f'{name}.wav', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); w = SR // 50
    e = np.sqrt((x[:len(x) // w * w].reshape(-1, w, 2) ** 2).mean(axis=(1, 2)))
    on = np.where(20 * np.log10(e + 1e-9) > -50)[0]
    x = x[max(0, on[0] * w - int(.15 * SR)):min(len(x), (on[-1] + 1) * w + int(.3 * SR))]
    return x * np.float32(10 ** ((TARGET - QC[name]['LUFS']) / 20))


if __name__ == '__main__':
    assert len(ORDER) == len(set(ORDER)) == 16
    raw = SSD / 'music_bed_raw.f32'; n = int(XF * SR); tl = []; pos = 0; tail = None
    r = np.sin(np.linspace(0, np.pi / 2, n, dtype=np.float32))[:, None]
    with open(raw, 'wb') as fh:
        for i, name in enumerate(ORDER):
            x = load(name); tl.append(dict(name=name, kind=KIND[name[6]], at=round(pos / SR, 3)))
            if tail is not None: x[:n] = x[:n] * r + tail
            if i < 15:
                tail = x[-n:] * r[::-1]; x = x[:-n]
            else:
                m = 6 * SR; x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m, dtype=np.float32))[:, None]
            fh.write(x.tobytes()); pos += len(x)
            print(f"{tl[-1]['at']:8.1f} {name} {tl[-1]['kind']}", flush=True)
    (SSD / '選曲と時刻.json').write_text(json.dumps(dict(total=pos / SR, tracks=tl), ensure_ascii=False, indent=1))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw,
                    '-af', 'alimiter=limit=0.794:attack=3:release=60:level=0', '-c:a', 'pcm_s24le', SSD / 'music_bed.wav'], check=True)
    os.remove(raw); print('合計', pos / SR, '秒')
