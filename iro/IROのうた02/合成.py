# 24：犬の先に続いていた足あとを消す（「まっさらな雪に」と合わせる）→ Q24
i=読(m,'24');p=np.float32([[838,532],[960,560],[1125,640],[1125,700],[1040,770],[860,830],[832,810],[840,765],[1000,720],[1040,680],[940,610],[845,575]])/2.5+np.float32([800,180])
k=np.zeros(i.shape[:2],np.uint8);cv2.fillPoly(k,[p.astype(np.int32)],1)
g=i.astype(np.float32).mean(2);d=(cv2.GaussianBlur(g,(0,0),12)-g>1.5).astype(np.uint8)&k;k=cv2.dilate(d,np.ones((9,9)))&cv2.dilate(k,np.ones((5,5)))
o=cv2.inpaint(i,k,7,cv2.INPAINT_TELEA);b=cv2.GaussianBlur(o,(0,0),3);w=cv2.GaussianBlur(k.astype(np.float32),(0,0),2)[...,None];出('Q24',(o*(1-w)+b*w).astype(np.uint8))
