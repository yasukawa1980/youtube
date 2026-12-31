"""完成後にMacとESD-02の同名ファイルを再検査。納品先への書き込みは行わない。"""
import csv,hashlib,json,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
tail=Path('BGM/1_Whispers of Japan/童謡単曲/12_朧月夜/映画版_v01_20270101')
mac=Path('/Users/ryo/Desktop')/tail
ssd=Path('/Volumes/ESD-02')/tail
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
    return h.hexdigest()
expected=json.loads(Path('検査結果.json').read_text())
files=expected['materials'].copy()
for name,data in expected.items():
    if name.endswith('.mp4'):files[name]=data['sha256']
for name in ['映画.py','音声.py','検品.py','画面照合.py','保存照合.py','場面表.csv','旋律時刻.csv','画像プロンプト.json','検査結果.json','画面照合.json']:
    files['制作記録/'+name]=sha(Path(name))
files['制作記録/和楽器.py']=sha(Path('../童謡_どこかで春が_映画版_v01/和楽器.py'))
for row in csv.DictReader(open('場面表.csv',encoding='utf-8-sig')):
    assert row['元絵'] in files
for root in (mac,ssd):
    assert root.is_dir(),root
    for name,digest in files.items():
        assert sha(root/name)==digest,root/name
    print(root,len(files),sum((root/f).stat().st_size for f in files))
Path('保存照合.json').write_text(json.dumps(dict(Mac=str(mac),ESD_02=str(ssd),件数=len(files),SHA256=files),ensure_ascii=False,indent=2)+'\n')
