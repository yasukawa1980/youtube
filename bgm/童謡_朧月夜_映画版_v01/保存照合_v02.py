"""v02本編・素材・制作記録をMacとESD-02で照合。v01への参照も検査する。"""
import csv, hashlib, json, sys
from pathlib import Path

base = Path(__file__).resolve().parent
tail = Path('BGM/1_Whispers of Japan/童謡単曲/12_朧月夜/映画版_v02_20270101')
mac = Path('/Users/ryo/Desktop') / tail
ssd = Path('/Volumes/ESD-02') / tail
v1 = json.loads((base/'保存照合.json').read_text())
qa = json.loads((base/'検査結果_v02.json').read_text())

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()

files = {'動画素材/'+key: data['sha256'] for key, data in qa['DomoAI'].items()}
files.update({key: data['sha256'] for key, data in qa.items()
              if key.endswith('.mp4') and key != '朧月夜_映画版_v01.mp4'})
for name in ['場面表_v02.csv','採用区間_v02.csv','検査結果_v02.json','DomoAI_v02.json','保存照合_v02.py']:
    files[name] = sha(base/name)
files['DOYO14_映画版_v02.py'] = sha(base.parent/'DOYO14_映画版_v02.py')
files['全28場面_v02.jpg'] = qa['全28場面_v02.jpg']
assert len(files)==25
missing=[]
for root, old in [(mac, Path(v1['Mac'])),(ssd, Path(v1['ESD_02']))]:
    for name,digest in files.items():
        if (root==mac and name=='朧月夜_映画版_v02.mp4' and '--mac-preview' in sys.argv
                and not (root/name).exists()):
            missing.append(name)
            continue
        assert sha(root/name)==digest, root/name
    for name,digest in v1['SHA256'].items():
        assert sha(old/name)==digest, old/name
    for name,keys in [('場面表_v02.csv',['元絵','動画']),('採用区間_v02.csv',['素材'])]:
        with (root/name).open(encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                for key in keys:
                    if row[key]:assert (root/row[key]).is_file(),row[key]
    size = sum((root/f).stat().st_size for f in files if (root/f).is_file())
    print(root,len(files)-(len(missing) if root==mac else 0),size,'v01',len(v1['SHA256']))
(base/'保存照合_v02.json').write_text(json.dumps(
    dict(Mac=str(mac),ESD_02=str(ssd),SSD件数=len(files),Mac件数=len(files)-len(missing),
         Mac未同期=missing,SSDbytes=size,SHA256=files,
         v01確認点数=len(v1['SHA256'])),ensure_ascii=False,indent=2)+'\n')
