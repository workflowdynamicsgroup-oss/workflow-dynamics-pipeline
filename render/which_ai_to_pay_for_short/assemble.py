# Props and clips for the Short "which-ai-to-pay-for" (Jan 1, 2027, nothing sold, no affiliate text).
# Run in the folder with v2.wav and c2.json (voice trimmed and 5% faster, caption times shifted to match), narration.txt, the page captures,
# p1.png (sunroom, logo painted out), p2.png (chip), p3.png (cables), a.webm.
import json,re,subprocess,cv2,difflib,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
for d in "pca":os.makedirs(f"public/{d}",exist_ok=True)
for i in (1,2,3):
  im=cv2.imread(f"p{i}.png");cv2.imwrite(f"public/p/p{i}.png",im);cv2.imwrite(f"public/p/p{i}b.png",cv2.GaussianBlur(im,(0,0),16))
T=open("narration.txt").read()
for a,b in (("Chat G P T","ChatGPT"),("Clawed","Claude"),("twenty-dollar","$20"),("twenty dollars","$20"),("five terabytes","5 terabytes")):
  assert a in T,a;T=T.replace(a,b)
SAY=T.split()
def captions(path,say):  # script words, Whisper times; a misheard stretch shares its time evenly
  W=json.load(open(path));W=W if isinstance(W,list) else W["words"]
  n=lambda s:re.sub(r"[^a-z0-9$]","",s.lower());C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
C=captions("c2.json",SAY)
END=34.12
def enc(frames,f):
  h,w=frames[0].shape[:2];p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","25","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f],stdin=subprocess.PIPE)
  for x in frames:p.stdin.write(x.tobytes())
  p.stdin.close();assert p.wait()==0
GOLD,NAVY,WHITE=(255,214,10),(10,20,48),(255,255,255)
F=lambda s:ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf",s)
def bgf(i,t,n):  # dimmed picture, slow zoom
  im=Image.open(f"p{i}.png").convert("RGB");z=1.03+.1*t/n;w,h=int(1080*z),int(1920*z);im=im.resize((w,h),1).crop(((w-1080)//2,(h-1920)//2,(w-1080)//2+1080,(h-1920)//2+1920))
  return Image.blend(im,Image.new("RGB",im.size,(8,22,48)),.6)
def put(im,layer,cx,cy,s):
  if s<=0:return
  l=layer.resize((max(1,int(layer.width*s)),max(1,int(layer.height*s))),3);im.paste(l,(int(cx-l.width/2),int(cy-l.height/2)),l)
pop=lambda f,a:0 if f<a else [.55,.85,1.1,1.05,1][min(4,f-a)]
def text(t,size,fill):
  f=F(size);b=f.getbbox(t);l=Image.new("RGBA",(b[2]-b[0]+60,b[3]-b[1]+60),(0,0,0,0));d=ImageDraw.Draw(l);d.text((36-b[0],38-b[1]),t,font=f,fill=(0,0,0,150));d.text((30-b[0],30-b[1]),t,font=f,fill=fill+(255,));return l
def frames(n,fn,bg):
  o=[]
  for f in range(n):im=bgf(bg,f,n);fn(im,f);o.append(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR))
  return o
def tile(name,price,w=320,hi=False):
  l=Image.new("RGBA",(w,300),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle((6,6,w-6,294),44,fill=(GOLD if hi else (18,40,92))+(255,),outline=(WHITE if hi else GOLD)+(255,),width=8)
  ink=NAVY if hi else WHITE;d.text((w/2,80),name,font=F(52),fill=ink+(255,),anchor="mm");d.text((w/2,190),price,font=F(112 if len(price)<4 else 104),fill=(NAVY if hi else GOLD)+(255,),anchor="mm");return l
X=(213,523,833);PL=[tile(n,"$20",296) for n in ("CHATGPT","CLAUDE","GEMINI")]
def a1(im,f):
  for i,t in enumerate((0,7,14)):put(im,PL[i],X[i],1010,[1.35,1.12,.96,1][min(3,f-t)] if f>=t else 0)
play=Image.new("RGBA",(330,240),(0,0,0,0));_d=ImageDraw.Draw(play);_d.rounded_rectangle((6,6,324,234),60,fill=GOLD+(255,));_d.polygon([(130,68),(130,172),(222,120)],fill=NAVY+(255,))
one,few=text("1 PLAN ADDS THIS",92,WHITE),text("FEWER ADS",110,GOLD)
def a2(im,f):put(im,one,540,870,pop(f,0));put(im,play,540,1030,pop(f,5)*(.82+.02*np.sin(f/4)));put(im,few,540,1205,pop(f,22))
gem,gp=tile("GEMINI","$19.99",560,True),text("GOOGLE AI PRO, A MONTH",58,WHITE)
def b1(im,f):put(im,gem,540,985,[1.4,1.15,.96,1][min(3,f)]*(1+.001*f));put(im,gp,540,1190,pop(f,5))
tb,gd,src=text("5 TB",230,GOLD),text("BEST FIT: GMAIL + DRIVE",66,WHITE),text("gemini.google/subscriptions, Jan 1, 2027",26,WHITE)
def e1(im,f):
  put(im,tb,540,930,[1.3,1.12,.97,1][min(3,f)]);d=ImageDraw.Draw(im);d.rounded_rectangle((120,1050,960,1100),25,fill=(40,60,110));d.rounded_rectangle((120,1050,170+int(790*min(1,f/22)),1100),25,fill=GOLD)
  put(im,gd,540,1168,pop(f,20));put(im,src,540,1240,1)
cl,cb=tile("CLAUDE PRO","$20",560,True),text("A MONTH, BILLED MONTHLY",58,WHITE)
def i1(im,f):put(im,cl,540,985,[1.4,1.15,.96,1][min(3,f)]*(1+.001*f));put(im,cb,540,1190,pop(f,5))
def row(n,p,j):
  l=Image.new("RGBA",(960,132),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle((4,4,956,128),34,fill=(18,40,92,255),outline=GOLD+(255,),width=6)
  d.text((36,44),n,font=F(48),fill=WHITE+(255,),anchor="lm");d.text((36,96),j,font=F(36),fill=(190,210,255,255),anchor="lm");d.text((924,66),p,font=F(70),fill=GOLD+(255,),anchor="rm");return l
RW=[row("GEMINI","$19.99","Gmail, Drive, fewer YouTube ads"),row("CHATGPT","$20","Pictures, live video voice"),row("CLAUDE","$20","Scheduled jobs, Chrome")]
def q1(im,f):
  for i,t in enumerate((0,5,10)):put(im,RW[i],540+(0 if f>=t+4 else (t+4-f)*120 if f>=t else 3000),905+i*146,1)
def raw(id,a,b,fn,bg,hook=None,o=None):
  enc(frames(int((b-a+.2)*25+1),fn,bg),f"public/c/{id}.mp4");s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4")
  if hook:s["hook"]=hook
  if o:s.update(overlay=[o],overlayTop=440)
  return s
def pic(id,a,b,im,bg,box=None,ring=None,width=1000,top=850,o=None):  # box and ring in the capture's own px
  im=cv2.imread(im);H,W=im.shape[:2];box=box or (0,0,W,H);K=4
  x0,y0,w0,h0=box;im=im[y0:y0+h0,x0:x0+w0];W=w0;box=(0,0,w0,h0)  # only the close-up is scaled, the full page is too tall to encode
  ring=ring and (ring[0]-x0,ring[1]-y0,*ring[2:])
  im=cv2.resize(im,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.4,cv2.GaussianBlur(im,(0,0),3),-.4,0)
  enc([im]*int((b-a+.2)*25+1),f"public/c/{id}.mp4");x,y,bw,bh=[K*v for v in box]
  p=dict(x=x,y=y,w=bw,h=bh,srcW=W*K,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",[K*v for v in ring[:4]]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  return s
H=dict(top="WHICH AI TO PAY FOR",big="$20")
GE,CG,CL="gemini-full.png","chatgpt-full.png","claude-full.png"
S=[raw("A1",0,1.76,a1,2,H),raw("A2",1.76,3.72,a2,3,H),raw("B",3.72,4.96,b1,2),
 pic("C",4.96,7.28,GE,3,box=(664,1236,260,96),ring=(670,1240,228,50,.5),o="YOUTUBE PREMIUM LITE"),
 pic("D",7.28,8.80,GE,2,box=(664,1236,260,96),ring=(670,1297,206,30,.15),o="PLUS 5 TB OF STORAGE"),
 raw("E",8.80,11.76,e1,3),
 pic("F",11.76,14.40,CG,2,box=(655,525,290,190),ring=(662,652,148,62,.8),width=600,o="CHATGPT PLUS: $20"),
 pic("G",14.40,15.64,CG,3,box=(660,937,285,106),ring=(664,980,262,56,.2),o="MAKING PICTURES"),
 pic("I",15.64,18.04,CG,2,box=(660,1222,285,98),ring=(664,1281,200,34,.4),o="LIVE VIDEO VOICE CHATS"),
 raw("J",18.04,19.64,i1,3),
 pic("K",19.64,23.28,CL,2,box=(384,1030,222,88),ring=(390,1034,200,54,.9),o="HANDING OFF WORK"),
 pic("L",23.28,24.40,CL,3,box=(384,1252,222,86),ring=(390,1286,200,50,.15),o="WORKS IN CHROME"),
 dict(id="O1",startSec=24.40,endSec=26.76,kind="still",src="p/p1b.png"),dict(id="O2",startSec=26.76,endSec=30.60,kind="still",src="p/p3b.png"),
 raw("Q1",30.60,32.92,q1,2,o="FOLLOW FOR MORE"),dict(id="Q2",startSec=32.92,endSec=END,kind="still",src="p/p2.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"]
subprocess.run("cp v2.wav public/a/n.wav; cp a.webm public/a/a.webm",shell=True,check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=C,disclosure="",disclosureWindowsSec=[[0,END]],cornerTag="",grade=False,
 avatarBlocks=[dict(src="a/a.webm",startSec=24.40,endSec=30.60,offsetSec=0,mode="full")],narrationSrc="a/n.wav",
 ctaButtons=[dict(text="In the pinned comment",startSec=32.92,endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
