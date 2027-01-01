# Props and clips for the two GoHighLevel + Claude Shorts (Dec 31, 2026): python3 assemble.py 3|4, run in that Short's work folder.
# Needs clips c1..c5.mp4, pictures b1.png b2.png, and the shared voice run dry.wav + cap.json in /tmp/s4 (one voice pass, split at 30.80 s).
import json,re,subprocess,cv2,difflib,sys,os
N=sys.argv[1];D="Some links here are affiliate links. I may earn a commission.";V="/tmp/s4/"
OFF,END,SRC=(0,30.8,1340) if N=="3" else (30.8,31.0,1620)
for d in "pca":os.makedirs("public/"+d,exist_ok=True)
for i in (1,2):cv2.imwrite(f"public/p/p{i}.png",cv2.imread(f"b{i}.png"))
cv2.imwrite("public/p/p1b.png",cv2.GaussianBlur(cv2.imread("b1.png"),(0,0),16))
SAY={"3":"Claude ran my GoHighLevel. One message connected my quote form to my job board. I'm a GoHighLevel affiliate. I typed it in plain words: when somebody fills out the form, put a card on the board. Claude built it. It went live, then a test customer filled out the form, and the request landed on the board by itself. The trial's free, and the Starter plan is $97 a month after that. Test yours first. Put your own name in, so you know it works before a customer sees it. Send this to a contractor. The full build's linked under my name.",
"4":"Claude built a new follow-up in my GoHighLevel, and my old one never changed. I'm a GoHighLevel affiliate. I ended my request with one sentence: don't change anything that already exists. Claude looked first. It found my old pipeline and reminder, said it would leave both alone, and built new ones next to them. The new reminder waits 3 days, then makes a task to follow up, and it's saved as a draft. Nothing goes live yet. Read it, test it, then switch it on when you're happy with it. Save this. The whole request is linked under my name."}[N].split()
def captions(say):
  W=json.load(open(V+"cap.json"));W=W if isinstance(W,list) else W["words"]
  W=[dict(w,startMs=w["startMs"]-OFF*1000,endMs=w["endMs"]-OFF*1000) for w in W if OFF*1000<=w["startMs"]<(OFF+END)*1000]
  n=lambda s:{"three":"3"}.get(re.sub(r"[^a-z0-9$]","",s.lower()),re.sub(r"[^a-z0-9$]","",s.lower()));C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
def clip(id,a,b,c,t0,span,box,bg,o=None,ring=None,width=1000,top=850,hook=None):
  f=f"public/c/{id}.mp4";d=b-a+.2;src=int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width","-of","csv=p=0",f"c{c}.mp4"]).decode().strip().strip(","))
  subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",f"c{c}.mp4","-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f],check=True)
  x,y,w,h=box;p=dict(x=x,y=y,w=w,h=h,srcW=src,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",ring[:4]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  if hook:s["hook"]=hook
  return s
def stat(id,a,b,bg,src,drop=0,**k):
  st=dict(source=src,bg=f"p/p{bg}.png",**k)
  if drop:st["drop"]=drop
  return dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=st)
still=lambda id,a,b,p:dict(id=id,startSec=a,endSec=b,kind="still",src=f"p/{p}.png")
B=lambda l,v,d,w=False:dict(label=l,value=v,display=d,win=w)
COM=dict(value="I earn a commission if you buy through my links.",label="GoHighLevel affiliate")
RUN="My test account, Dec 21, 2026"
if N=="3":
  H=dict(top="GOHIGHLEVEL + CLAUDE",big="1 MESSAGE");AV=(22.28,27.12)
  S=[clip("A1",0,2.44,5,3,2.4,(335,280,330,92),2,hook=H),
   clip("A2",2.44,5.6,1,1.5,3,(565,25,620,120),1,hook=H),
   stat("B1",5.6,8.68,2,"",drop=140,**COM),
   clip("B2",8.68,11.44,1,2,2.5,(677,65,490,21),1,"IN PLAIN WORDS",top=900),
   clip("C1",11.44,13.36,2,5,1.9,(690,252,450,30),2,"BUILT AND LIVE",top=900),
   clip("C2",13.36,15.28,3,1,1.9,(240,4,820,196),1,"TEST CUSTOMER"),
   clip("C3",15.28,17.6,5,3,2.3,(335,212,320,110),2,"CARD LANDED",width=930),
   stat("D",17.6,22.28,1,"gohighlevel.com/pricing, Dec 31, 2026",value="$0 then $97",label="GoHighLevel, per month",bars=[B("Free trial",0,"$0",True),B("Starter plan",97,"$97")]),
   still("E",*AV,"p1b"),still("F",AV[1],END,"p2")]
else:
  H=dict(top="GOHIGHLEVEL + CLAUDE",big="0 CHANGED");AV=(23.24,27.88)
  S=[clip("A1",0,3.52,5,1,3.5,(435,178,360,44),2,hook=H),
   clip("A2",3.52,5.56,5,5,2,(435,345,360,38),1,hook=H),
   stat("B1",5.56,8.48,2,"",drop=140,**COM),
   clip("B2",8.48,11.6,1,2,3,(566,144,200,23),1,"DON'T CHANGE",top=880),
   clip("C1",11.6,15.0,3,2,3,(606,350,315,26),2,"CLAUDE LOOKS FIRST",top=890),
   clip("C2",15.0,16.28,3,8,1.3,(565,372,193,25),1,"LEFT BOTH ALONE",top=870),
   stat("C3",16.28,18.28,2,RUN,value="0 changed",label="After Claude finished",bars=[B("Already there",2,"2"),B("New from Claude",2,"2"),B("Old ones changed",0,"0",True)]),
   stat("D1",18.28,20.16,1,RUN,drop=140,value="3 days",label="then a follow-up task"),
   clip("D2",20.16,21.76,5,8,1.6,(452,286,372,48),2,"MAKES THE TASK",top=870),
   clip("D3",21.76,23.24,5,10,1.5,(843,143,222,26),1,"SAVED AS A DRAFT",top=870),
   still("E",*AV,"p1b"),still("F",AV[1],END,"p2")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"],(a["id"],b["id"])
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(OFF),"-t",str(END),"-i",V+"dry.wav","-c:a","pcm_s16le","public/a/n.wav"],check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=captions(SAY),disclosure=D,disclosureWindowsSec=[[0,5],[AV[1],END]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=AV[0],endSec=AV[1],offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="Watch the full video",startSec=AV[1],endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK",N)
