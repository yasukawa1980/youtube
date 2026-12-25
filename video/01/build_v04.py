"""第1話 v04。v03の前後と音を保持し、2区間だけ再描画する。
/usr/bin/python3 build_v04.py [--notext] [--out=別名.mp4] [--table]
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json, math, subprocess as sp, tempfile
import build_v03 as v3

B, T, fps = v3.B, v3.T, v3.FPS
suffix = "" if T["text"] else "_字幕なし"
src = B / f"二番線の約束_編集版_v03{suffix}.mp4"
shots = v3.shots
rows = [
    ("S26b",256.10,"back",1.30,1.36,.47,.01),
    ("S27a",259.75,"A",1.00,1.05,.54,.36),
    ("S27b",263.25,"away",1.38,1.29,.52,.01),
    ("S28a",268.50,"down",1.00,1.075,.62,.38),
]
start = next(i for i,s in enumerate(shots) if s["id"]=="S26b")
end = next(i for i,s in enumerate(shots) if s["id"]=="S28b")
bounds = [r[1] for r in rows]+[shots[end]["start"]]
def replacement(i,row):
    sid,t,key,a,b,x,y = row
    source = f"絵_差し替え/v04/{key}.png" if key in ("away","down") else v3.source(key)
    stop = bounds[i+1]
    return dict(id=sid,start=t,end=stop,img=key,source=source,look="reiwa",fx=None,
                zoom=[a,b],anchor=[x,y],first=math.ceil(t*fps),stop=math.ceil(stop*fps),
                dissolve_start=math.floor(round((stop-.6)*fps,6))+1)
shots[start:end] = [replacement(i,r) for i,r in enumerate(rows)]
assert len(shots)==41 and all(s["stop"]==n["first"] for s,n in zip(shots,shots[1:]))
assert not any(s["img"]=="stranger" for s in shots)
def check(path,frames):
    result=sp.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
                            "stream=nb_frames,r_frame_rate,start_time","-of","json",str(path)])
    stream=json.loads(result)["streams"][0]
    assert int(stream["nb_frames"])==frames and stream["r_frame_rate"]=="24/1" and float(stream["start_time"])==0,stream

def main():
    for s in shots:
        if not (v3.ROOT/s["source"]).is_file(): raise FileNotFoundError(s["source"])
    if "--table" in v3.old.OPT:
        assert not suffix
        table=dict(T,audio_copy=str(src.relative_to(v3.ROOT)),dissolve_seconds=.6,
                   passthrough_v03_frames=[[0,5370],[7518,8592]])
        (v3.ROOT/"timeline_v04.json").write_text(json.dumps(table,ensure_ascii=False,indent=1)+"\n")
        return
    name=next((v[6:] for v in v3.old.OPT if v.startswith("--out=")),f"二番線の約束_編集版_v04{suffix}.mp4")
    if Path(name).name!=name or not name.endswith(".mp4"): raise ValueError(name)
    out=B/name
    if out.exists(): raise FileExistsError(out)
    check(src,8592)
    work=Path(tempfile.mkdtemp(prefix="v04_",dir=B))
    ff=["ffmpeg","-v","error","-n"]
    sp.run(ff+["-i",str(src),"-map","0:v:0","-c","copy","-f","segment","-segment_frames",
               "5370,7518","-reset_timestamps","1","-avoid_negative_ts","disabled",str(work/"e%d.mp4")],check=True)
    check(work/"e0.mp4",5370)
    check(work/"e2.mp4",1074)
    jobs=[(5370,6444,str(work/"a.mp4")),(6444,7518,str(work/"b.mp4"))]
    with ProcessPoolExecutor(2) as pool:
        mid=list(pool.map(v3.old.part,jobs))
    for f in mid: check(f,1074)
    listing=work/"list.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in [work/"e0.mp4",*mid,work/"e2.mp4"]))
    sp.run(ff+["-f","concat","-safe","0","-i",str(listing),"-i",str(src),"-map","0:v:0",
               "-map","1:a:0","-c","copy","-movflags","+faststart",str(out)],check=True)
    check(out,8592)
    print(out,flush=True)
if __name__=="__main__": main()
