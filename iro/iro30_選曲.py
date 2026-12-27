"""IRO30 の選曲と曲順（16曲・約1時間・通し）。IRO08 の選曲.py と同じ考え方。結果は bgm/volumes/iro30.yaml の picked / order_tracks。
除外：人声の反応 0.05超（E-01a・C-02b・F-03a）／暗すぎる（D-02a・D-03b＝重心1,800Hz未満）／末尾に音が残る（B-01a・B-03a・B-03b・C-01a・D-03b・F-03a）
規則：A3 B2 C2 D3 E3 F3／同じ種類は隣・ひとつ飛びに置かない／隣の一致度を小さく／弦どうし(B・E)と鍵盤・鐘(A・D)も隣に置かない／1曲目はピアノ"""
import json, math, random, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / 'bgm'))
from bgmkit import config
J = json.load(open('/Volumes/ESD-02/IRO/IRO30_素材_朝の音楽1時間/_work/analysis.json')); T = J['tracks']
SIM = {}
for k, s in J['sim'].items(): a, b = k.split('\t'); SIM[a, b] = SIM[b, a] = s
BAD = {f'iro30_{x}.wav' for x in 'E-01a C-02b F-03a D-02a D-03b B-01a B-03a B-03b C-01a'.split()}
Q = dict(A=3, B=2, C=2, D=3, E=3, F=3); K = lambda f: f[6]; NEAR = {frozenset('BE'), frozenset('AD')}
pool = {k: [f for f in T if K(f) == k and f not in BAD] for k in Q}
def cost(s):
    k = [K(f) for f in s]; n = len(s)
    pen = sum(k[i] == k[i-1] or frozenset((k[i], k[i-1])) in NEAR for i in range(1, n)) + sum(k[i] == k[i-2] for i in range(2, n)) + (k[0] != 'A')
    adj = [SIM.get(p, 0) for p in zip(s, s[1:])]; allp = [SIM.get((a, b), 0) for i, a in enumerate(s) for b in s[i+1:]]
    return pen*10 + 3*max(adj) + sum(adj)/len(adj) + 2*max(allp), (pen, max(adj), sum(adj)/len(adj), max(allp))
best = None
for seed in range(6):
    r = random.Random(seed); s = [f for k in Q for f in r.sample(pool[k], Q[k])]; r.shuffle(s); c = cost(s)[0]
    for t in range(20000):
        u = s[:]; i = r.randrange(16)
        if r.random() < .3:
            o = [f for f in pool[K(u[i])] if f not in u]
            if o: u[i] = r.choice(o)
        else: j = r.randrange(16); u[i], u[j] = u[j], u[i]
        d = cost(u)[0]
        if d < c or r.random() < math.exp((c-d)/(2*(1-t/20000)+1e-3)): s, c = u, d
        if best is None or c < best[0]: best = (c, s[:])
s = best[1]; print('（違反, 隣の最大, 隣の平均, 全組の最大）', cost(s)[1]); print(' → '.join(f[6:-4] for f in s))
print('合計 %.1f 分' % ((sum(T[f]['dur'] for f in s) - 4*15)/60))
if cost(s)[1][0]: sys.exit('違反あり')
cfg = config.load(R/'bgm/volumes/iro30.yaml'); config.save_volume(cfg, 'exclude', sorted(BAD)); config.save_volume(cfg, 'picked', sorted(s)); config.save_volume(cfg, 'order_tracks', s)
