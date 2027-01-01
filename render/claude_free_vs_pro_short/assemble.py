# Props and clips for the Short "claude-free-vs-pro" (Dec 31, 2026, nothing sold, no affiliate text).
# Run in the folder with up/ (captures), v/dry.wav, v/captions.json, p1..p3.png, a.webm. The opening is drawn here, full frame.
import json,re,subprocess,cv2,difflib,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
END=33.08
for d in "pca":os.makedirs(f"public/{d}",exist_ok=True)
for i in (1,2,3):
  im=cv2.imread(f"p{i}.png");cv2.imwrite(f"public/p/p{i}.png",im);cv2.imwrite(f"public/p/p{i}b.png",cv2.GaussianBlur(im,(0,0),16))
SAY=open("narration.txt").read().replace("Clawed","Claude").split()
def captions(path,say):  # script words, Whisper times; a misheard stretch shares its time evenly
  W=json.load(open(path));W=W if isinstance(W,list) else W["words"]
  if W[-1]["word"].strip()=="pinned":W=W+[dict(word="comment.",startMs=32430,endMs=32880)]  # Whisper dropped the last word
  n=lambda s:re.sub(r"[^a-z0-9$]","",s.lower());C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
C=captions("v/captions.json",SAY)
SHOWN={"twenty-dollar":"$20"}
for w in C:w["word"]=SHOWN.get(w["word"],w["word"])
def enc(frames,f):
  h,w=frames[0].shape[:2];p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","25","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f],stdin=subprocess.PIPE)
  for x in frames:p.stdin.write(x.tobytes())
  p.stdin.close();assert p.wait()==0
# --- drawn opening, full frame
GOLD,NAVY,WHITE=(255,214,10),(10,20,48),(255,255,255)
F=lambda s:ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf",s)
def bgf(i,t,n):  # dimmed picture, slow zoom
  im=Image.open(f"p{i}.png").convert("RGB");z=1.03+.1*t/n;w,h=int(1080*z),int(1920*z);im=im.resize((w,h),1).crop(((w-1080)//2,(h-1920)//2,(w-1080)//2+1080,(h-1920)//2+1920))
  return Image.blend(im,Image.new("RGB",im.size,(8,22,48)),.58)
def put(im,layer,cx,cy,s):
  if s<=0:return
  l=layer.resize((max(1,int(layer.width*s)),max(1,int(layer.height*s))),3);im.paste(l,(int(cx-l.width/2),int(cy-l.height/2)),l)
pop=lambda f,at:0 if f<at else [.55,.85,1.1,1.05,1][min(4,f-at)]
def text(t,size,fill):
  f=F(size);b=f.getbbox(t);l=Image.new("RGBA",(b[2]-b[0]+60,b[3]-b[1]+60),(0,0,0,0));d=ImageDraw.Draw(l);d.text((36-b[0],38-b[1]),t,font=f,fill=(0,0,0,150));d.text((30-b[0],30-b[1]),t,font=f,fill=fill+(255,));return l
def tile(t,small,fill,ink,line):
  l=Image.new("RGBA",(300,300),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle((6,6,294,294),44,fill=fill+(255,),outline=line+(255,),width=9)
  d.text((150,62),small,font=F(50),fill=ink+(255,),anchor="mm");d.text((150,180),t,font=F(150 if len(t)==1 else 124),fill=ink+(255,),anchor="mm");return l
def frames(n,fn,bg):
  o=[]
  for f in range(n):im=bgf(bg,f,n);fn(im,f);o.append(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR))
  return o
X=(205,540,875);Q=lambda i:tile("?",str(i+1),(18,40,92),WHITE,WHITE);N=lambda i:tile("NO",str(i+1),GOLD,NAVY,GOLD)
big,mon=text("$20",330,GOLD),text("A MONTH",72,WHITE)
def a1(im,f):put(im,big,540,975,[1.25,1.12,.97,1][min(3,f)]*(1+.0012*f));put(im,mon,540,1165,1)
def a2(im,f):
  for i,at in enumerate((1,8,15)):put(im,Q(i),X[i],1010,pop(f,at))
zero,stay=text("$0",330,GOLD),text("STAY ON THE FREE PLAN",64,WHITE)
def b1(im,f):
  for i,at in enumerate((7,12,17)):
    put(im,Q(i) if f<at else N(i),X[i],1010,1 if f<at else [.7,1.12,1.05,1][min(3,f-at)])
def b2(im,f):put(im,zero,540,975,[1.3,1.12,.97,1][min(3,f)]*(1+.0012*f));put(im,stay,540,1165,1)
# --- shots
def raw(id,a,b,fn,bg,hook=None):
  enc(frames(int((b-a+.2)*25+1),fn,bg),f"public/c/{id}.mp4");s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4")
  if hook:s["hook"]=hook
  return s
def pic(id,a,b,im,bg,box=None,ring=None,width=1000,top=850,o=None):  # im: BGR array or path, box and ring in its own px
  im=cv2.imread(im) if isinstance(im,str) else im;H,W=im.shape[:2];box=box or (0,0,W,H);K=4
  im=cv2.resize(im,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.5,cv2.GaussianBlur(im,(0,0),3),-.5,0);h,w=im.shape[:2];im=im[:h-h%2,:w-w%2].copy()
  enc([im]*int((b-a+.2)*25+1),f"public/c/{id}.mp4");x,y,bw,bh=[K*v for v in box]
  p=dict(x=x,y=y,w=bw,h=bh,srcW=w-w%2,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",[K*v for v in ring[:4]]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  return s
SC,CH=cv2.imread("up/table-schedule.png"),cv2.imread("up/table-chrome.png");dark=SC[95,300].tolist()
def cols(im,y0,y1,label=True):  # the real label, Free cell and Pro cell of one row, moved closer together so they read on a phone
  r=np.zeros((y1-y0,330,3),np.uint8);r[:]=dark
  if label:r[:,8:168]=im[y0:y1,8:168]
  r[:,180:250]=im[y0:y1,276:346];r[:,254:324]=im[y0:y1,445:515];return r
def pad(n):r=np.zeros((n,330,3),np.uint8);r[:]=dark;return r
head=cols(SC,8,32,False);row_s,row_c=cols(SC,238,304),cols(CH,262,311)
T1=np.vstack([pad(10),head,pad(4),row_s,pad(4)]);T2=np.vstack([pad(14),head,pad(6),row_c,pad(10)]);T3=np.vstack([pad(6),head,row_s[6:60],row_c[4:45],pad(2)])
blk=lambda c:(lambda l:(ImageDraw.Draw(l).rounded_rectangle((4,4,136,106),22,fill=c+(255,)),l)[1])(Image.new("RGBA",(140,110),(0,0,0,0)))
fr,pr,five,src=text("FREE",60,WHITE),text("PRO",60,GOLD),text("AT LEAST 5X MORE",84,GOLD),text("Usage per 5-hour session. claude.com/pricing, Dec 31, 2026",27,WHITE)
def g1(im,f):
  put(im,fr,145,905,1);put(im,blk((150,170,205)),330,905,pop(f,0));put(im,pr,145,1035,1)
  for i in range(5):put(im,blk(GOLD),330+i*148,1035,pop(f,4+i*6))
  if f>=34:put(im,five,540,1150,pop(f,34))
  put(im,src,540,1222,1)
H=dict(top="CLAUDE FREE VS PRO",big="3 QUESTIONS")
FL,PL,PP="up/free-list.png","up/pro-list.png","up/pro-price.png"
S=[raw("A1",0,1.72,a1,3,H),raw("A2",1.72,3.6,a2,2,H),raw("B1",3.6,4.52,b1,2),raw("B2",4.52,5.56,b2,1),
 pic("C",5.56,6.76,PP,3,box=(8,78,290,96),ring=(146,146,122,22,.3),o="SKIP PRO"),
 pic("D",6.76,8.72,FL,1,box=(14,0,300,116),ring=(18,32,272,50,.9),top=850,width=880,o="ALREADY FREE"),
 pic("E",8.72,10.52,FL,2,box=(14,82,300,74),ring=(18,88,256,62,.3),o="ALREADY FREE"),
 pic("F",10.52,12.16,PL,3,box=(10,2,290,96),ring=(18,40,264,50,.3),o="1. HITTING LIMITS?"),
 raw("G",12.16,15.88,g1,1),
 pic("I",15.88,17.96,T1,2,ring=(4,36,322,68,.5),o="2. JOBS ON A SCHEDULE?"),
 pic("J",17.96,19.84,T1,1,box=(170,0,160,108),ring=(194,50,42,42,.35),width=480,o="FREE: NO.  PRO: YES."),
 pic("K",19.84,21.84,T2,3,ring=(4,44,322,48,.5),o="3. WORKING IN CHROME?"),
 pic("L",21.84,23.16,T3,2,ring=(192,32,46,92,.15),o="NOT ON FREE"),
 dict(id="O1",startSec=23.16,endSec=25.76,kind="still",src="p/p1b.png"),dict(id="O2",startSec=25.76,endSec=28.44,kind="still",src="p/p3b.png"),
 dict(id="Q1",startSec=28.44,endSec=30.64,kind="still",src="p/p2.png"),dict(id="Q2",startSec=30.64,endSec=END,kind="still",src="p/p3.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"]
subprocess.run("cp v/dry.wav public/a/n.wav; cp a.webm public/a/a.webm",shell=True,check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=C,disclosure="",disclosureWindowsSec=[[0,END]],cornerTag="",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=23.16,endSec=28.44,offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="Send to a Claude user",startSec=28.44,endSec=30.64),dict(text="In the pinned comment",startSec=30.64,endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
