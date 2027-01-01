# Props and clips for the Short "claude-connectors-first-three" (Dec 31, 2026, no product, no affiliate text). Run in the folder with up/ (captures), v_dry.wav, v_captions.json, p1..p3.png, a.webm.
# Still captures become short clips so they can use the close-up panel.
import json,re,subprocess,cv2,difflib,numpy as np
R="up/CC-R01_claude-handles-quote-request.mp4";END=31.84
for i in (1,2,3):cv2.imwrite(f"public/p/p{i}.png",cv2.imread(f"p{i}.png"))
cv2.imwrite("public/p/p1b.png",cv2.GaussianBlur(cv2.imread("p1.png"),(0,0),16))
SAY="Don't open Claude again until you connect these three apps. Watch three Claude connectors handle one quote request. Claude reads the email, checks my price list and puts Thursday's visit on the calendar. Add Gmail first, so it can read what came in and write your reply. Google Calendar goes second, because it has to know when you're free. Google Drive is third, since that's where the price list sits. They all connect on the free plan. Claude saved that reply as a draft, so nothing goes out until you've read it and pressed send. Save this. The message to copy is in the pinned comment.".split()
def captions(path,say):  # script words, Whisper times; a misheard stretch shares its time evenly
  W=json.load(open(path));W=W if isinstance(W,list) else W["words"];n=lambda s:re.sub(r"[^a-z0-9$]","",s.lower());C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
C=captions("v_captions.json",SAY)
for w in C:
  if w["word"]=="Save":w["startMs"]=28740  # Whisper stretched this word over the pause before it
def enc(frames,f):
  h,w=frames[0].shape[:2];p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","25","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f],stdin=subprocess.PIPE)
  for x in frames:p.stdin.write(x.tobytes())
  p.stdin.close();assert p.wait()==0
def shot(id,a,b,p,bg,o=None,ring=None,width=1000,top=850,hook=None):
  p.update(bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",ring[:4]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  if hook:s["hook"]=hook
  return s
def clip(id,a,b,t0,span,box,bg,**k):
  d=b-a+.2
  subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",R,"-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f"public/c/{id}.mp4"],check=True)
  x,y,w,h=box;return shot(id,a,b,dict(x=x,y=y,w=w,h=h,srcW=1920),bg,**k)
def pic(id,a,b,im,box,bg,**k):  # box and ring in the picture's own px
  s=im;im=cv2.imread(im)
  if s in (GM,DR):im[246:282,378:404]=im[5,5]  # the mouse pointer
  im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);h,w=im.shape[:2];im=im[:h-h%2,:w-w%2].copy()
  enc([im]*int((b-a+.2)*25+1),f"public/c/{id}.mp4");x,y,bw,bh=[2*v for v in box]
  if k.get("ring"):r=k["ring"];k["ring"]=tuple(2*v for v in r[:4])+(r[4],)
  return shot(id,a,b,dict(x=x,y=y,w=bw,h=bh,srcW=w-w%2),bg,**k)
GM,CA,DR="up/CC-S06_gmail-plugin.png","up/CC-S05_google-calendar-plugin.png","up/CC-S07_google-drive-plugin.png"
# opening picture: the real logo and name from each app's page, one row each, lighting up in turn
K=2;bgc=cv2.imread(GM)[5,5].tolist();rows=[]
for f in (GM,CA,DR):
  im=cv2.imread(f);r=np.zeros((118,620,3),np.uint8);r[:]=bgc
  ic=cv2.resize(im[17:103,22:108],(92,92),interpolation=cv2.INTER_AREA);r[13:105,24:116]=ic;t=im[136:200,20:445];r[27:91,142:567]=t;rows.append(cv2.resize(r,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4))
base=np.vstack(rows)
def row_frames(n,times):
  out=[]
  for i in range(n):
    f=base.copy()
    for j,t in enumerate(times):
      if i/25>=t:cv2.rectangle(f,(10,j*118*K+8),(620*K-10,(j+1)*118*K-8),(10,214,255),9,cv2.LINE_AA)
    out.append(f)
  return out
H=dict(top="CLAUDE CONNECTORS",big="ADD THESE 3");P=dict(x=0,y=0,w=620*K,h=354*K,srcW=620*K)
enc(row_frames(50,[]),"public/c/A1.mp4");enc(row_frames(50,[.25,.6,.95]),"public/c/A2.mp4")
B=lambda l,v,d,w=False:dict(label=l,value=v,display=d,win=w)
stat=lambda id,a,b,bg,src,drop=0,**k:dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=dict(source=src,bg=f"p/p{bg}.png",**({"drop":drop} if drop else {}),**k))
S=[shot("A1",0,1.52,dict(P),3,hook=H,width=640,top=850),
 shot("A2",1.52,3.28,dict(P),2,hook=H,width=690,top=846),
 stat("B",3.28,5.08,3,"Recorded demo, Dec 31, 2026",drop=140,value="3 apps",label="1 message to Claude"),
 clip("C",5.08,6.8,1,1.5,(826,136,512,96),2,o="1 MESSAGE"),
 clip("D",6.8,8.12,7.2,1.6,(582,262,610,120),3,o="READS THE EMAIL",ring=(590,302,560,34,.3)),
 pic("E",8.12,9.24,"up/CC-S01_price-list.png",(46,24,784,182),2,o="CHECKS THE PRICE",ring=(668,86,160,58,.15),width=900),
 pic("F",9.24,11.28,"up/CC-S02_calendar-visit.png",(22,52,440,68),3,o="BOOKS THE VISIT",ring=(28,56,360,58,.5)),
 pic("G",11.28,12.48,GM,(0,0,620,330),2,o="1. GMAIL",width=720),
 clip("H1",12.48,13.52,34,1.2,(604,662,690,118),3,o="WRITES YOUR REPLY"),
 clip("H2",13.52,14.72,35.5,1.4,(812,690,389,28),2,o="WITH THE PRICE IN IT"),
 pic("I",14.72,16.28,CA,(0,0,690,330),2,o="2. GOOGLE CALENDAR",width=800),
 clip("J",16.28,18.2,34,2.2,(625,561,344,28),3,o="SEES WHEN YOU'RE FREE"),
 pic("K",18.2,19.5,DR,(0,0,620,330),2,o="3. GOOGLE DRIVE",width=720),
 pic("L",19.5,21.28,"up/CC-S01_price-list.png",(46,24,784,246),3,o="YOUR PRICE LIST",width=900),
 stat("M",21.28,23.28,2,"claude.com/pricing, Dec 31, 2026",value="$0 to start",label="Claude, paid monthly",bars=[B("Free plan",0,"$0",True),B("Pro plan",20,"$20")]),
 clip("N",23.28,25.4,34,2.4,(592,440,298,28),3,o="SAVED AS A DRAFT"),
 dict(id="O",startSec=25.4,endSec=28.4,kind="still",src="p/p1b.png"),
 dict(id="Q",startSec=28.4,endSec=END,kind="still",src="p/p2.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"]
subprocess.run("cp v_dry.wav public/a/n.wav; cp a.webm public/a/a.webm",shell=True,check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=C,disclosure="",disclosureWindowsSec=[[0,END]],cornerTag="",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=25.4,endSec=28.4,offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="In the pinned comment",startSec=28.4,endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
