# Props and clips for the Short "best-ai-video-tools-4-jobs" (Jan 1, 2027, affiliate: HeyGen, Synthesia, Klap, MakeUGC).
# Run in the folder with up/ (4 page captures), v/dry.wav, v/captions.json, narration.txt, p1.png (studio), p2.png (circuit board), a.webm.
import json,re,subprocess,cv2,difflib,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
DISC="Some links here are affiliate links. I may earn a commission."
for d in "pca":os.makedirs(f"public/{d}",exist_ok=True)
for i in (1,2):
  im=cv2.imread(f"p{i}.png");cv2.imwrite(f"public/p/p{i}.png",im);cv2.imwrite(f"public/p/p{i}b.png",cv2.GaussianBlur(im,(0,0),16))
T=open("narration.txt").read()
for a,b in (("Hey Gen","HeyGen"),("Make U G C","MakeUGC"),("twenty-nine dollars","$29"),("one dollar","$1"),("fifty-nine dollars","$59")):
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
C=captions("v/captions.json",SAY)
END=round(float(subprocess.check_output("ffprobe -v error -show_entries format=duration -of csv=p=0 v/dry.wav",shell=True)),2)
def at(word,k=0,lead=.12):  # start of the k-th use of a word, a little early, on a whole frame
  t=[w["startMs"] for w in C if w["word"].strip(".,").lower()==word.lower()][k]/1000-lead;return round(round(t*25)/25,2)
tHEY,tSYN,tKLAP,tONE,tFOR,tTRIAL,tEVERY,tSAVE=at("HeyGen"),at("and"),at("Klap"),at("One",2),at("For"),at("The",0),at("Every"),at("Save",0,.0)
tAVA,tCTA=26.08,30.0  # the avatar clip was cut from the voice track at these two times
assert abs(tEVERY-tAVA)<.3 and abs(tSAVE-tCTA)<.3,(tEVERY,tSAVE)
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
def pill(num,t,fill,ink):
  l=Image.new("RGBA",(480,132),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle((5,5,475,127),38,fill=fill+(255,),outline=GOLD+(255,),width=7)
  d.ellipse((22,22,110,110),fill=GOLD+(255,));d.text((66,66),num,font=F(62),fill=NAVY+(255,),anchor="mm");d.text((128,66),t,font=F(46),fill=ink+(255,),anchor="lm");return l
def frames(n,fn,bg):
  o=[]
  for f in range(n):im=bgf(bg,f,n);fn(im,f);o.append(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR))
  return o
four,tools=text("4",300,GOLD),text("AI VIDEO TOOLS",74,WHITE)
def a1(im,f):put(im,four,540,925,[1.3,1.12,.97,1][min(3,f)]*(1+.0012*f));put(im,tools,540,1105,1)
JOBS=[pill(str(i+1),t,(18,40,92),WHITE) for i,t in enumerate(("ON CAMERA","TRAINING","CLIPS","ADS"))]
XY=((290,925),(790,925),(290,1085),(790,1085))
def a2(im,f):
  for i,a in enumerate((0,8,16,24)):put(im,JOBS[i],XY[i][0],XY[i][1],pop(f,a))
p29,m29,s29=text("$29",320,GOLD),text("A MONTH AFTER 1 FREE TEST VIDEO",46,WHITE),text("Klap Basic, month to month. klap.app, Jan 1, 2027",24,WHITE)
def k1(im,f):put(im,p29,540,965,[1.3,1.12,.97,1][min(3,f)]*(1+.001*f));put(im,m29,540,1150,pop(f,6));put(im,s29,540,1242,1)
p1,tr,p59,s59=text("$1",300,GOLD),text("TRIAL",120,WHITE),text("THEN STARTER: $59 A MONTH",58,WHITE),text("MakeUGC, billed monthly. makeugc.ai/pricing, Jan 1, 2027",24,WHITE)
def m1(im,f,g=int(1.35*25)):
  put(im,p1,360,950,[1.3,1.12,.97,1][min(3,f)]);put(im,tr,730,965,pop(f,5))
  if f>=g:put(im,p59,540,1140,pop(f,g))
  put(im,s59,540,1242,1)
def raw(id,a,b,fn,bg,hook=None,o=None):
  enc(frames(int((b-a+.2)*25+1),fn,bg),f"public/c/{id}.mp4");s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4")
  if hook:s["hook"]=hook
  if o:s.update(overlay=[o],overlayTop=440)
  return s
def pic(id,a,b,im,bg,box=None,ring=None,width=1000,top=850,o=None):  # box and ring in the capture's own px
  im=cv2.imread(im);H,W=im.shape[:2];box=box or (0,0,W,H);K=2
  im=cv2.resize(im,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4);im=cv2.addWeighted(im,1.4,cv2.GaussianBlur(im,(0,0),3),-.4,0)
  enc([im]*int((b-a+.2)*25+1),f"public/c/{id}.mp4");x,y,bw,bh=[K*v for v in box]
  p=dict(x=x,y=y,w=bw,h=bh,srcW=W*K,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",[K*v for v in ring[:4]]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  return s
H=dict(top="BEST AI VIDEO TOOLS",big="4 JOBS");U=lambda n:f"up/{n}-2027-01-01.png"
tA2=at("four",1)
S=[raw("A1",0,tA2,a1,2,H),raw("A2",tA2,tHEY,a2,1,H),
 pic("B",tHEY,tSYN,U("heygen-pricing"),2,box=(20,690,300,190),ring=(26,776,90,40,.8),width=520,o="1. ON CAMERA: HEYGEN"),
 pic("C",tSYN,tKLAP,U("synthesia-pricing"),1,box=(50,590,300,170),ring=(56,690,122,42,1.6),width=580,o="2. TRAINING: SYNTHESIA"),
 pic("D",tKLAP,tONE,U("klap-home"),1,box=(300,140,680,215),o="3. CLIPS: KLAP"),
 raw("E",tONE,tFOR,k1,2,o="3. CLIPS: KLAP"),
 pic("G",tFOR,tTRIAL,U("makeugc-home"),1,box=(280,225,720,185),o="4. ADS: MAKEUGC"),
 raw("I",tTRIAL,tAVA,m1,2,o="4. ADS: MAKEUGC"),
 dict(id="O",startSec=tAVA,endSec=tCTA,kind="still",src="p/p1b.png"),
 dict(id="Q",startSec=tCTA,endSec=END,kind="still",src="p/p2.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"] and a["endSec"]>a["startSec"],(a["id"],a["startSec"],a["endSec"])
print([(s["id"],s["startSec"],s["endSec"]) for s in S])
subprocess.run("cp v/dry.wav public/a/n.wav; cp a.webm public/a/a.webm",shell=True,check=True)
tB=at("All",0,.05)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=C,disclosure=DISC,disclosureWindowsSec=[[0,5],[tCTA,END]],cornerTag="Affiliate links",grade=False,
 avatarBlocks=[dict(src="a/a.webm",startSec=tAVA,endSec=tCTA,offsetSec=0,mode="full")],narrationSrc="a/n.wav",
 ctaButtons=[dict(text="Save this",startSec=tCTA,endSec=tB),dict(text="All 4 tools: link in my bio",startSec=tB,endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
