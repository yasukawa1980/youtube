# -*- coding: utf-8 -*-
"""和楽器の合成（numpy と scipy だけ）。箏＝撥弦、笙＝加算、尺八＝倍音＋息。"""
import numpy as np

SR = 48000


def midi_hz(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


_KOTO_CACHE = {}


def koto(note, dur, vel=1.0, sr=SR, bright=0.5, damp=0.996):
    """箏：撥弦（Karplus-Strong）。遅延長ごとのブロック処理で一括計算する。"""
    key = (note, round(dur, 3), round(bright, 3), round(damp, 5))
    if key in _KOTO_CACHE:
        return _KOTO_CACHE[key] * vel
    f = midi_hz(note)
    N = int(sr * dur)
    L = max(2, int(round(sr / f)))
    rng = np.random.default_rng(int(note * 977 + dur * 131) & 0xffffffff)
    exc = rng.standard_normal(L)
    k = max(1, int(L * (1.0 - bright)))
    exc = np.convolve(exc, np.ones(k) / k, mode='same')
    exc *= np.linspace(1.0, 0.2, L)
    exc /= (np.abs(exc).max() + 1e-9)
    y = np.zeros(N + L + 2)
    y[L + 2:L + 2 + min(L, N)] = exc[:min(L, N)]
    g = 0.5 * damp ** (1.0 + (note - 55) / 36.0)
    s0 = L + 2
    for i in range(s0, s0 + N, L):
        j = min(i + L, s0 + N)
        y[i:j] += g * (y[i - L:j - L] + y[i - L - 1:j - L - 1])
    out = y[s0:s0 + N].copy()
    atk = int(sr * 0.004)
    if N > atk:
        out[:atk] += rng.standard_normal(atk) * np.linspace(1, 0, atk) ** 2 * 0.25
    rel = int(sr * 0.05)
    if N > rel:
        out[-rel:] *= np.linspace(1, 0, rel)
    out = (out * 0.5).astype(np.float32)
    if len(_KOTO_CACHE) < 400:
        _KOTO_CACHE[key] = out
    return out * vel


def sho(notes, dur, vel=1.0, sr=SR, breath=0.02):
    """笙：奇数倍音の強い持続音。わずかなうなりと息のノイズ。"""
    N = int(sr * dur)
    if N < 64:
        return np.zeros(max(N, 0), dtype=np.float32)
    t = np.arange(N) / sr
    out = np.zeros(N)
    rng = np.random.default_rng((sum(notes) * 31 + N) & 0xffffffff)
    for n in notes:
        f = midi_hz(n)
        for h, a in ((1, 1.0), (2, 0.15), (3, 0.55), (4, 0.08), (5, 0.30), (7, 0.14), (9, 0.07)):
            if f * h > sr / 2.2:
                break
            out += a * np.sin(2 * np.pi * (f * h + rng.uniform(-0.35, 0.35)) * t
                              + rng.uniform(0, 6.283))
    out /= max(1, len(notes)) * 2.4
    out += rng.standard_normal(N) * breath * 0.3
    a = max(1, int(sr * min(2.5, dur * 0.35)))
    r = max(1, int(sr * min(3.0, dur * 0.40)))
    env = np.ones(N)
    env[:a] = np.linspace(0, 1, a) ** 1.6
    env[N - r:] = np.linspace(1, 0, r) ** 1.4
    return (out * env * vel).astype(np.float32)


def shakuhachi(note, dur, vel=1.0, sr=SR, air=0.55, muraiki=0.0):
    """尺八：細い笛の倍音＋息のノイズ。muraiki を上げると頭の息が音より前に出る。"""
    from scipy.signal import lfilter, butter
    f = midi_hz(note)
    N = int(sr * dur)
    if N < 64:
        return np.zeros(max(N, 0), dtype=np.float32)
    t = np.arange(N) / sr
    rng = np.random.default_rng(int(note * 613 + dur * 271) & 0xffffffff)
    drift = -0.35 * np.exp(-t / max(0.05, dur * 0.12))
    vib_on = np.clip((t - dur * 0.45) / max(0.2, dur * 0.35), 0, 1)
    vib = 0.22 * vib_on * np.sin(2 * np.pi * 4.6 * t + rng.uniform(0, 6.283))
    ph = np.cumsum(2 * np.pi * f * 2 ** ((drift + vib) / 12.0) / sr)
    tone = np.zeros(N)
    for h, a in ((1, 1.0), (2, 0.26), (3, 0.42), (4, 0.10), (5, 0.16), (6, 0.05), (7, 0.07)):
        if f * h > sr / 2.2:
            break
        tone += a * np.sin(h * ph)
    tone /= 2.1
    lo = min(0.90, f * 1.6 / (sr / 2))
    hi = min(0.98, max(lo + 0.02, f * 7.0 / (sr / 2)))
    b2, a2 = butter(2, [lo, hi], btype='band')
    breath = lfilter(b2, a2, rng.standard_normal(N))
    breath /= (np.abs(breath).max() + 1e-9)
    atk = max(1, int(sr * (0.10 + 0.10 * muraiki)))
    env = np.ones(N)
    env[:atk] = np.linspace(0, 1, atk) ** (1.4 - 0.7 * muraiki)
    rel = max(1, int(min(N * 0.4, sr * 0.5)))
    env[N - rel:] *= np.linspace(1, 0, rel) ** 1.3
    benv = env.copy()
    hd = min(N, int(sr * 0.22))
    benv[:hd] += np.linspace(1.0, 0.0, hd) ** 1.5 * (0.6 + 2.2 * muraiki)
    return ((tone * env + breath * air * benv * 0.55) * vel * 0.42).astype(np.float32)


def _comb(x, d, g):
    y = np.zeros(len(x) + d)
    y[d:] = x
    for i in range(d, len(y), d):
        j = min(i + d, len(y))
        y[i:j] += g * y[i - d:j - d]
    return y[d:]


def _allpass(x, d, g):
    """y[n] = -g x[n] + x[n-d] + g y[n-d]"""
    xp = np.concatenate([np.zeros(d), x])
    base = -g * xp + np.concatenate([np.zeros(d), xp[:-d]])
    y = np.zeros(len(xp))
    y[:d] = base[:d]
    for i in range(d, len(y), d):
        j = min(i + d, len(y))
        y[i:j] = base[i:j] + g * y[i - d:j - d]
    return y[d:]


def reverb(x, sr=SR, rt=3.4, mix=0.30):
    """シュレーダー残響（櫛型4＋オールパス2）。遅延長ごとのブロック処理。"""
    x = x.astype(np.float64)
    wet = np.zeros_like(x)
    for dl in (0.0297, 0.0371, 0.0411, 0.0437):
        wet += _comb(x, int(sr * dl), 10 ** (-3 * dl / rt))
    wet /= 4.0
    for dl, g in ((0.0050, 0.7), (0.0017, 0.7)):
        wet = _allpass(wet, int(sr * dl), g)
    return ((1 - mix) * x + mix * wet).astype(np.float32)
