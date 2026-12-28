# スマホの白い画面へ文を入れる。送る相手の名は出さない。スマホ画面＝会話の下書きだけの簡単な形
def 画面(文,左=0,大=62,カーソル=True,w=600,h=1175,押=False,親=False,送信済=False,寄=False):
    p=Image.new('RGB',(w,h),(250,248,244));d=ImageDraw.Draw(p);fo=ImageFont.truetype(G,大)
    d.rectangle((0,0,w,92),fill=(238,233,226));d.ellipse((36,24,80,68),fill=(226,170,58));d.text((100,46),'ミナ',font=ImageFont.truetype(G,42),fill=(90,84,80),anchor='lm')
    行=[文[a:a+8] for a in range(0,len(文),9)] if '\n' not in 文 else 文.split('\n')
    if 送信済:
        bw=max(fo.getlength(l) for l in 行)+56;d.rounded_rectangle((w-36-bw,250,w-36,250+84*len(行)+40),30,fill=(190,226,214))
        for j,l in enumerate(行):d.text((w-36-bw+28,272+j*84),l,font=fo,fill=(52,50,54))
    y0=h//2-130 if not 寄 else 180
    if not 送信済:
        d.rounded_rectangle((26+左,y0,w-26,y0+(206 if 親 else 400)),26,fill=(255,255,255),outline=(206,198,190),width=4)
        for j,l in enumerate(行):d.text((54+左,y0+30+j*84),l,font=fo,fill=(52,50,54))
        if カーソル:
            q=54+左+(fo.getlength(行[-1]) if 文 else 0)+6;yy=y0+30+max(0,len(行)-1)*84;d.rectangle((q,yy,q+4,yy+66),fill=(60,130,140))
    if 親:d.rounded_rectangle((26+左,y0+230,w-26,y0+345),46,fill=(16,78,80) if 押 else (36,132,128),outline=(150,214,206) if 押 else None,width=8);d.text((w-150,y0+288),'送信',font=ImageFont.truetype(G,48),fill=(255,255,255),anchor='mm');return np.asarray(p)[...,::-1].copy()
    c=(36,132,128) if (文 or 押) and not 送信済 else (190,196,196);d.rounded_rectangle((w-190,y0+420,w-30,y0+500),40,fill=c);d.text((w-110,y0+460),'送信',font=ImageFont.truetype(G,38),fill=(255,255,255),anchor='mm')
    return np.asarray(p)[...,::-1].copy()
i4,i7=読(m,'04'),読(m,'07')
for k,i,t,kw in(('Q1',i4,'',{}),('Q2',i4,'ごめんね。\nずっと',{}),('Q3',i4,'ごめんね。\n忙しくて、\n返事もできず',{}),('Q4',i4,'忙しくて',{}),('Q5',i4,'土曜日、\nここで\nお茶しない？',{}),('Q6',i4,'土曜日、\nここで\nお茶しない？',dict(送信済=True))):
    出(k,入れる(i,画面(t,**kw),種04,**開04))
for k,t in(('Q7','ごめんね。\nずっと忙しくて'),('Q8','忙しくて'),('Q9','土曜日、ここで\nお茶しない？'),('Q10','土曜日、ここで\nお茶しない？')):出(k,入れる(i7,画面(t,左=70,大=56,親=True,押=k=='Q10'),種07,**開07))
