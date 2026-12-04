"""Collect byte-identical v01 companion files and the v02 review evidence."""
from pathlib import Path
import shutil
import sys
import zipfile
from wom18_voice import read,save,sha
from wom18_v02_layout import OUT,ROOT,V1,RECORD,HERE,WORK

def archive(name,entries):
    target=OUT/f'EP018_{name}_v02.zip'
    temp=target.with_suffix('.part.zip')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for file,entry in sorted(entries):
            z.write(file,str(entry))
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(target)

def companions():
    src=V1/'deliverables'
    same={}
    for pattern in ('*.srt','*.m4a','*.wav','*.txt','*.md'):
        for file in src.glob(pattern):
            dest=OUT/file.name.replace('_v01_','_v02_')
            shutil.copyfile(file,dest)
            assert sha(file)==sha(dest)
            same[dest.name]=sha(dest)
    save(RECORD/'identical_companions.json',same)
    for name,suffixes in [('audio_and_subtitles',{'.wav','.m4a','.srt','.txt'}),
                          ('thumbnails_and_metadata',{'.jpg','.md'})]:
        archive(name,[(f,f.name) for f in OUT.iterdir() if f.suffix in suffixes])

def evidence():
    files_and_names=[]
    files=[*ROOT.glob('review/**/*.*'),*RECORD.glob('*_qc.json'),*RECORD.glob('*_splice.json'),
           *RECORD.glob('*_D_*.json'),*RECORD.glob('*_subtitle_band.json'),
           RECORD/'v01_source_manifest_verified.json',RECORD/'avc_profiles.json',RECORD/'thumbnail.json',RECORD/'identical_companions.json',
           RECORD/'technical_review.md']
    for lang in ('en','ja'):
        for name in ('shot_plan.json','phrase_events.json','subtitle_layout_validation.json'):
            f=V1/lang/'records'/name
            files_and_names.append((f,str(Path('v01_timing')/lang/name)))
    for suffix in ('*.framehash','*.packets'):
        for file in WORK.glob(suffix):
            files_and_names.append((file,Path('checksums')/file.name))
    for file in (HERE/'サムネ確認用/wom18').glob('wom18_サムネA_v02*.jpg'):
        files_and_names.append((file,Path('records')/file.relative_to(HERE)))
    archive('QA_records',[(f,f.relative_to(ROOT)) for f in files]+files_and_names)

if __name__=='__main__':
    if 'evidence' in sys.argv:
        evidence()
    else:companions()
