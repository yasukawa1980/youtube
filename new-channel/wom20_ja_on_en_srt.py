"""第20話：日本語字幕を英語版（本編は英語の動画）の時間割に載せ替える。
英日のSRTの各字幕を台本JSONの区間（P01〜P12）に割り当て、区間ごとに日本語の範囲を英語の範囲へ線形に写す。
使い方: python3 -I wom20_ja_on_en_srt.py <en.srt> <ja.srt> <content_en.json> <content.json> <出力SRT>
"""
import json, re, sys
EN_SRT, JA_SRT, EN_JS, JA_JS, OUT = sys.argv[1:6]
MIN = 1.4

def parse(p):
    out = []
    for b in open(p, encoding="utf-8").read().strip().split("\n\n"):
        L = b.split("\n")
        a, z = L[1].split(" --> ")
        t = lambda s: (lambda h, m, r: int(h) * 3600 + int(m) * 60 + float(r.replace(",", ".")))(*s.split(":"))
        out.append([t(a), t(z), "\n".join(L[2:])])
    return out

def assign(cues, js):
    norm = lambda s: re.sub(r"\s+", "", s)
    segs = [(s["id"], norm(s["text"])) for s in json.load(open(js, encoding="utf-8"))["segments"]]
    i, pos, ids = 0, 0, []
    for c in cues:
        t = norm(c[2])
        while segs[i][1][pos:pos + len(t)] != t:
            assert pos == len(segs[i][1]), f"台本と一致しない字幕: {c[2]}"
            i, pos = i + 1, 0
        ids.append(segs[i][0]); pos += len(t)
    return ids

en, ja = parse(EN_SRT), parse(JA_SRT)
eid, jid = assign(en, EN_JS), assign(ja, JA_JS)
rng = lambda cues, ids: {s: (min(c[0] for c, i in zip(cues, ids) if i == s), max(c[1] for c, i in zip(cues, ids) if i == s)) for s in dict.fromkeys(ids)}
er, jr = rng(en, eid), rng(ja, jid)
assert list(er) == list(jr), "区間IDが英日で違う"
en_end = en[-1][1]

out = []
for c, s in zip(ja, jid):
    (js, je), (es, ee) = jr[s], er[s]
    f = lambda t: es + (t - js) * (ee - es) / (je - js)
    out.append([f(c[0]), f(c[1]), c[2]])
for i, o in enumerate(out):
    if o[1] - o[0] < MIN:
        nxt = out[i + 1][0] if i + 1 < len(out) else en_end + 2
        o[1] = min(o[0] + MIN, nxt - 0.05)
    if o[1] - o[0] < MIN:
        prv = out[i - 1][1] if i else 0.0
        o[0] = max(o[1] - MIN, prv + 0.05)

def ts(t):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

with open(OUT, "w", encoding="utf-8") as fh:
    for i, (s, e, t) in enumerate(out, 1):
        fh.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")
d = [e - s for s, e, _ in out]
print(json.dumps({"count": len(out), "min_dur": round(min(d), 3), "overlaps": sum(b[0] < a[1] for a, b in zip(out, out[1:])),
                  "last_end": round(out[-1][1], 3), "en_last_end": round(en_end, 3)}, ensure_ascii=False))
