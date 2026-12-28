"""ショート2本の縦サムネ（1080×1920）。"""
import importlib.util,os
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__));s=importlib.util.spec_from_file_location('st',R+'/../../bgm/IRO/irokit/short_thumb.py');st=importlib.util.module_from_spec(s);s.loader.exec_module(st)
B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/')
i=Image.open(B+'絵/_合成/E06_線.png').convert('RGB');z=i.width/1664
st.make(i.resize((1080,1920),Image.LANCZOS,box=[v*z for v in(960,0,960+526.5,936)]),'まちがえた。',['犬のあごが、','のったから。'],'bottom',B+'投稿用/一行目にきみがいた_ショート_A_サムネ.jpg')
# B：答えを言わず、線と横顔（目と耳）を見比べさせる
import sys;sys.path.insert(0,R);sys.argv=sys.argv[:1]
from ショート import 札,G,読,C,cv2,np,ImageDraw,ImageFont
o=np.full((1920,1080,3),(227,238,243),np.uint8)
l=読(C+'紙_線')[10:640,810:1300].astype(np.float32);l=np.clip(l/cv2.GaussianBlur(cv2.dilate(l,np.ones((41,41))),(0,0),20)*1.03,0,1);l=1-np.clip((1-l)*1.0-.03,0,1)
l=cv2.erode(cv2.resize(l,(218,280),interpolation=cv2.INTER_AREA),np.ones((2,2)));o[210:490,842:1060]=(o[210:490,842:1060]*l).astype(np.uint8)
o=Image.fromarray(o[...,::-1]);k=Image.open(B+'確認用の絵/K2_E12_犬の耳.png').convert('RGB');z=k.width/1664
o.paste(k.resize((1080,1330),Image.LANCZOS,box=[v*z for v in(560,0,560+760,936)]),(0,590))
d=ImageDraw.Draw(o);d.text((48,120),'IROのうた',font=ImageFont.truetype(G,44),fill=(128,118,112))
for j,s in enumerate(('まちがえた線に、','見覚えがある。')):d.text((44,220+j*130),s,font=ImageFont.truetype(st.BOLD,104),fill=(52,46,46))
o.save(B+'投稿用/一行目にきみがいた_ショート_B_サムネ.jpg',quality=90)
