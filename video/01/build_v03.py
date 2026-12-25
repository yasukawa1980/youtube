"""第1話・日本語版 v03。build.py と timeline.json は v02 のまま利用する。
/usr/bin/python3 build_v03.py [--notext] [--out=別名.mp4] [--table]
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import mkdtemp
import json, math, subprocess
import build as old

ROOT = Path(__file__).resolve().parent
B = ROOT / "build"
SOURCE = B / "二番線の約束_編集版_v02.mp4"
T = old.T
FPS = T["fps"]
assert FPS == 24 and T["length"] == 358 and len(T["shots"]) == 35
original = T["shots"]
refs = {"A":"A", "cafe":"A_喫茶みずいろ_クリームソーダの回想_v01"}
def source(key):
    if key in refs:
        return "絵_画風候補/令和の澄子/" + refs[key] + ".png"
    return "絵_差し替え/" + ("" if key == "knit" else "v03/") + key + ".png"

# 各行は元場面ID、開始、素材、開始倍率、終了倍率、ズームの固定点。
# 二人の記憶は暖色、現在は駅の藍色。字幕と音声の時刻は変えない。
cuts = [
    ("S01",0,"platform",1.00,1.055,.63,.3),
    ("S21",204.60,"platform",1.14,1.015,.70,.44),
    ("S22",214.87,"knit",1.04,1.16,.30,.30),
    ("S23",220.90,"empty",1.74,1.85,.015,.015),
    ("S23a",224.05,"petal",1.00,1.044,.40,.30),
    ("S23b",229.10,"walk",1.068,1.00,.55,.5),
    ("S24",233.59,"cafe",1.00,1.045,.43,.25),
    ("S25",240.85,"window",1.03,1.105,.60,.40),
    ("S26a",250.21,"heart",1.00,1.07,.60,.32),
    ("S26b",256.10,"A",1.00,1.045,.54,.36),
    ("S27",259.75,"back",1.30,1.39,.47,.01),
    ("S28a",270.97,"stranger",1.29,1.33,.46,.01),
    ("S28b",275.45,"empty",1.08,1.00,.60,.50),
    ("S29",280.45,"knit",1.55,1.75,.97,.55),
    ("S30",289.75,"tear",1.21,1.28,.58,.035),
    ("S31",299.05,"rail",1.00,1.10,.50,.45),
    ("S32",308.25,"farewell",1.32,1.29,.25,.01),
    ("S33",317.25,"wipe",1.02,1.075,.48,.30),
    ("S34a",325.25,"share",1.00,1.06,.53,.43),
    ("S34b",331.60,"place",1.06,1.00,.67,.46),
]
def make(i):
    sid,start,key,a,b,x,y = cuts[i]
    end = (7.40 if i == 0 else cuts[i+1][1] if i+1 < len(cuts) else 339.60)
    return dict(id=sid,start=start,end=end,img=key,source=source(key),
                look="reiwa",fx=None,zoom=[a,b],anchor=[x,y])

def keep(i):
    s = original[i-1].copy()
    s["id"] = f"S{i:02d}"
    options = [f"絵_差し替え/S{i:02d}.png",f"絵_差し替え/{s['img']}.png",f"build/{s['img']}.png"]
    s["source"] = next(f for f in options if (ROOT/f).is_file())
    return s

shots = ([make(0)] + [keep(i) for i in range(2,21)] +
         [make(i) for i in range(1,len(cuts))] + [keep(35)])
T["shots"] = shots
assert shots[0]["start"] == 0 and shots[-1]["end"] == T["length"]
for i, s in enumerate(shots):
    assert s["start"] < s["end"] and (not i or s["start"] == shots[i-1]["end"])
    s["first"] = math.ceil(s["start"]*FPS)
    s["stop"] = math.ceil(s["end"]*FPS)
    if i+1 < len(shots):
        s["dissolve_start"] = math.floor(round((s["end"]-.6)*FPS,6))+1

base02, frame02 = old.base, old.frame
def load_frame(i, img, look):
    s = shots[i]
    if "zoom" not in s:
        return base02(int(s["id"][1:])-1,img,look)
    f = ROOT/s["source"]
    im = old.cv2.imread(str(f))
    if im is None:
        raise FileNotFoundError(f)
    return im

def compose(s,im,t,look,k):
    if "zoom" not in s:
        return frame02(s,im,t,look,k)
    h,w = im.shape[:2]
    u = max(0,min(1,(t-s["start"])/(s["end"]-s["start"])))
    u = u*u*(3-2*u)
    a,b = s["zoom"]
    z = max(old.W/w,old.H/h)*(a+(b-a)*u)
    x,y = s["anchor"]
    M = old.np.float32([[z,0,(old.W-w*z)*x],[0,z,(old.H-h*z)*y]])
    return old.cv2.warpAffine(im,M,(old.W,old.H),flags=old.cv2.INTER_LINEAR,
                              borderMode=old.cv2.BORDER_REPLICATE)

old.base, old.frame = load_frame, compose

def main():
    for s in shots:
        if not (ROOT/s["source"]).is_file():
            raise FileNotFoundError(s["source"])
    if "--table" in old.OPT:
        if not T["text"]: raise ValueError("字幕ありで場面表を作る")
        table = dict(T, audio_copy=str(SOURCE.relative_to(ROOT)), dissolve_seconds=.6)
        (ROOT/"timeline_v03.json").write_text(json.dumps(table,ensure_ascii=False,indent=1)+"\n")
        print(len(shots), "場面",len(T["text"]),"文字レイヤー")
        return
    suffix = "" if T["text"] else "_字幕なし"
    name = next((v[6:] for v in old.OPT if v.startswith("--out=")),
                f"二番線の約束_編集版_v03{suffix}.mp4")
    if Path(name).name != name or not name.endswith(".mp4"):
        raise ValueError(name)
    out = B/name
    if out.exists(): raise FileExistsError(out)
    assert SOURCE.is_file()
    for i in range(len(T["text"])):
        assert (B/f"t{i}.png").is_file()
    work = Path(mkdtemp(prefix="v03_",dir=B))
    n = 8
    bounds = [i*int(FPS*T["length"])//n for i in range(n+1)]
    jobs = [(bounds[i],bounds[i+1],str(work/f"part{i}.mp4")) for i in range(n)]
    with ProcessPoolExecutor(4) as x:
        parts = list(x.map(old.part,jobs))
    listing = work/"list.txt"
    listing.write_text("".join(f"file '{f}'\n" for f in parts))
    subprocess.run(["ffmpeg","-n","-v","error","-f","concat","-safe","0","-i",str(listing),
                    "-i",str(SOURCE),"-map","0:v:0","-map","1:a:0","-c","copy",
                    "-movflags","+faststart",str(out)],check=True)
    print(out)
if __name__ == "__main__":
    main()
