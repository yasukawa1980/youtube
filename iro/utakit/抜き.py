"""完成動画からコマを抜いて並べる。抜き.py 出力.jpg 動画 秒 秒 ..."""
import sys,subprocess,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
def g(t):
    b=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',sys.argv[2],'-frames:v','1','-vf','scale=960:-2' if '本編' in sys.argv[2] or '字幕' in sys.argv[2] else 'scale=400:-2','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;return cv2.imdecode(np.frombuffer(b,np.uint8),1)
with ThreadPoolExecutor(4) as x:P=list(x.map(g,sys.argv[3:]))
c=2 if P[0].shape[1]>500 else 5
while len(P)%c:P.append(np.zeros_like(P[0]))
cv2.imencode('.jpg',np.vstack([np.hstack(P[i:i+c]) for i in range(0,len(P),c)]))[1].tofile(sys.argv[1])
