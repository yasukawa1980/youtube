"""ショート2本の縦サムネ（1080×1920）。"""
import importlib.util,os
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__));s=importlib.util.spec_from_file_location('st',R+'/../../bgm/IRO/irokit/short_thumb.py');st=importlib.util.module_from_spec(s);s.loader.exec_module(st)
B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/')
for k,p,x,大,小 in(('A','絵/_合成/E06_線.png',960,'まちがえた。',['犬のあごが、','のったから。']),('B','確認用の絵/K2_E12_犬の耳.png',780,'似てる。',['まちがえた線と、','きみの耳。'])):
    i=Image.open(B+p).convert('RGB');z=i.width/1664
    st.make(i.resize((1080,1920),Image.LANCZOS,box=[v*z for v in(x,0,x+526.5,936)]),大,小,'bottom',B+f'投稿用/一行目にきみがいた_ショート_{k}_サムネ.jpg')
