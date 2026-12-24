import cv2,numpy as np,onnxruntime as ort,subprocess
s=ort.InferenceSession('u2net_human_seg.onnx',providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
v=cv2.VideoCapture('av/a.mp4');M=[]
while True:
  ok,f=v.read()
  if not ok:break
  x=cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2RGB),(320,320),interpolation=cv2.INTER_LANCZOS4).astype(np.float32);x/=x.max()
  x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
  m=s.run(None,{n:x})[0][0,0];m=(m-m.min())/(m.max()-m.min());m=cv2.resize(m,(720,540),interpolation=cv2.INTER_CUBIC);M.append(np.clip((m-.35)/.45,0,1))
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 720x540 -r 25 -i - -c:v libx264 -crf 8 -pix_fmt yuv420p av/a_alpha.mp4'.split(),stdin=subprocess.PIPE)
for i in range(len(M)):
  m=np.mean(M[max(0,i-1):i+2],0);p.stdin.write((255*m).astype(np.uint8).tobytes())
p.stdin.close();p.wait();print(len(M))
