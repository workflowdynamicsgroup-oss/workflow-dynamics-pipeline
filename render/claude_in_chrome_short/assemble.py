# Props and clips for the Short "claude-in-chrome-browser" (Dec 31, 2026). Run in the folder with the recording (R8.mp4), voice (w_dry.wav, w_captions.json) and pictures (b1..b3.png).
import json,re,subprocess,cv2,difflib
D="Some links here are affiliate links. I may earn a commission.";R="R8.mp4";END=26.68
for i in (1,2,3):cv2.imwrite(f"public/p/p{i}.png",cv2.imread(f"b{i}.png"))
cv2.imwrite("public/p/p1b.png",cv2.GaussianBlur(cv2.imread("b1.png"),(0,0),16))
SAY="Claude took over my browser and came back with 12 leads. That's Claude in Chrome. It opened Bright Data, picked the Google Maps search, typed in my trade and city, then pressed run. The search took 1 minute and 53 seconds. All 12 came with a phone number. Claude in Chrome needs the Pro plan at $20 a month, and Bright Data starts free. Watch your first run, though. You can hit cancel any time, because it's still your browser. Follow along. The full run is linked under my name.".split()
def captions(path,say):  # script words, Whisper times; a misheard stretch shares its time evenly
  W=json.load(open(path));W=W if isinstance(W,list) else W["words"];n=lambda s:{"one":"1"}.get(re.sub(r"[^a-z0-9$]","",s.lower()),re.sub(r"[^a-z0-9$]","",s.lower()));C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
def clip(id,a,b,t0,span,box,bg,o=None,ring=None,width=1000,top=850,hook=None):
  f=f"public/c/{id}.mp4";d=b-a+.2
  subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",R,"-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",f],check=True)
  x,y,w,h=box;p=dict(x=x,y=y,w=w,h=h,srcW=1920,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",ring[:4]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  if hook:s["hook"]=hook
  return s
def stat(id,a,b,bg,src,drop=0,**k):
  st=dict(source=src,bg=f"p/p{bg}.png",**k)
  if drop:st["drop"]=drop
  return dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=st)
B=lambda l,v,d,w=False:dict(label=l,value=v,display=d,win=w)
H=dict(top="CLAUDE IN CHROME",big="12 LEADS");RUN="My run, Dec 22, 2026";PR="Official pricing pages, Dec 31, 2026"
S=[clip("A1",0,1.62,238,1.5,(1105,612,375,102),3,hook=H,top=790),
 clip("A2",1.62,4.02,238,2,(1185,612,200,96),3,ring=(1232,667,52,38,.35),width=660,top=846,hook=H),
 clip("B",4.02,6.3,19,2,(280,400,440,128),2,"INSIDE BRIGHT DATA"),
 clip("C",6.3,7.7,27.5,1.5,(285,482,400,122),2,"PICKS THE SEARCH",ring=(290,546,386,56,.3)),
 clip("D",7.7,9.02,95.7,1.2,(590,405,330,104),3,"CLAUDE IS TYPING"),
 clip("E",9.02,10.06,98.5,1.5,(1190,683,310,78),3,"CLAUDE PRESSED RUN"),
 stat("F",10.06,12.5,2,RUN,drop=140,value="1 min 53 s",label="for 12 companies"),
 stat("G",12.5,14.4,3,RUN,value="12",label="What came back",bars=[B("Companies",12,"12",True),B("With a phone number",12,"12"),B("With a website",12,"12")]),
 stat("H",14.4,17.2,2,PR,value="$20 and $0",label="Cost to start, per month",bars=[B("Claude Pro",20,"$20"),B("Bright Data free plan",0,"$0",True)]),
 stat("I",17.2,19.12,1,PR,drop=140,value="$0",label="5,000 free records"),
 dict(id="J",startSec=19.12,endSec=23.52,kind="still",src="p/p1b.png"),
 dict(id="K",startSec=23.52,endSec=END,kind="still",src="p/p2.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"]
subprocess.run(["cp","w_dry.wav","public/a/n.wav"],check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=captions("w_captions.json",SAY),disclosure=D,disclosureWindowsSec=[[0,5],[23.52,END]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=19.12,endSec=23.52,offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="Watch the full video",startSec=23.52,endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
