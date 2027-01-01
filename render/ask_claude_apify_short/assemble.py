# Props and clips for the Short "ask-claude-apify-data" (Dec 31, 2026). Run in the folder with the recordings (part1.mp4, part2.mp4), pictures (b1.png, b2.png), dry2.wav and cap2.json.
# dry2.wav is the voice with "I said" (voiced as "I set") trimmed out: 12.56 to 12.88 s removed, word times after it moved back 0.32 s.
import json,re,subprocess,cv2,difflib,os
D="Some links here are affiliate links. I may earn a commission.";V="";OFF,END=0,31.16
for d in "pca":os.makedirs("public/"+d,exist_ok=True)
for i in (1,2):cv2.imwrite(f"public/p/p{i}.png",cv2.imread(f"b{i}.png"))
cv2.imwrite("public/p/p1b.png",cv2.GaussianBlur(cv2.imread("b1.png"),(0,0),16))
SAY="Claude is built into Apify now. It got me almost 100 local companies for 60 cents. Ask like this: the trade, the city, then what you want back, like name, phone, website and email. Add a limit, too. Up to 50 per search and under 2 dollars. Claude filled in the settings and the estimate, then waited for me to press run. Apify's free plan gives you 5 dollars of usage a month. No card needed. Ask for a category filter too, so the wrong kind of business stays off your list. Save this. The full cost test is linked under my name.".split()
def captions(say):
  W=json.load(open("cap2.json"));W=W if isinstance(W,list) else W["words"]
  W=[dict(w,startMs=w["startMs"]-OFF*1000,endMs=w["endMs"]-OFF*1000) for w in W if OFF*1000<=w["startMs"]<(OFF+END)*1000]
  n=lambda s:{"two":"2","five":"5","fifty":"50","clawed":"claude"}.get(re.sub(r"[^a-z0-9$]","",s.lower()),re.sub(r"[^a-z0-9$]","",s.lower()));C=[]
  for op,a,b,c,d in difflib.SequenceMatcher(None,[n(w["word"]) for w in W],[n(x) for x in say],autojunk=False).get_opcodes():
    if op=="equal":C+=[dict(word=say[c+k],startMs=int(W[a+k]["startMs"]),endMs=int(W[a+k]["endMs"])) for k in range(b-a)]
    elif d>c:
      assert b>a,(say[c:d],"no time");s,e=W[a]["startMs"],W[b-1]["endMs"];q=(e-s)/(d-c);print("fixed",[w["word"] for w in W[a:b]],"->",say[c:d])
      C+=[dict(word=say[c+k],startMs=int(s+q*k),endMs=int(s+q*(k+1))) for k in range(d-c)]
    else:raise SystemExit(("extra",W[a:b]))
  assert [x["word"] for x in C]==say;return C
def clip(id,a,b,c,t0,span,box,bg,o=None,ring=None,width=1000,top=850,hook=None):
  f=f"public/c/{id}.mp4";d=b-a+.2;src=int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width","-of","csv=p=0",f"{c}.mp4"]).decode().strip().strip(","))
  subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",f"{c}.mp4","-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f],check=True)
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
RUN="My Apify run, Dec 14, 2026";PR="apify.com/pricing, Dec 31, 2026"
H=dict(top="CLAUDE IS IN APIFY",big="60 CENTS");AV=(23.72,27.80)
S=[clip("A1",0,2.2,"part1",24,2,(1365,1004,96,28),2,hook=H,width=900),
 clip("A2",2.2,5.0,"part2",6,2.5,(698,392,350,56),1,hook=H),
 clip("B1",5.0,7.4,"part1",21,2,(698,157,441,24),1,"THE TRADE + THE CITY",top=880),
 clip("B2",7.4,11.36,"part1",21,3,(698,178,181,22),2,"WHAT YOU WANT BACK",top=880),
 clip("C1",11.36,13.44,"part1",21,2,(1097,178,340,23),1,"ADD A LIMIT",top=880),
 stat("C2",13.44,15.52,2,RUN,value="$0.60",label="One Google Maps search",bars=[B("My limit",2,"$2.00"),B("Claude's estimate",.7,"$0.70"),B("What I paid",.6,"$0.60",True)]),
 clip("C3",15.52,17.28,"part1",30,1.7,(703,350,735,194),1,"CLAUDE FILLS IT IN"),
 clip("C4",17.28,18.68,"part1",29,1.4,(1204,776,252,58),2,"YOU PRESS RUN"),
 stat("D1",18.68,22.36,1,PR,drop=140,value="$5 free",label="usage every month"),
 stat("D2",22.36,23.72,2,PR,drop=140,value="$0",label="no card needed"),
 still("E",*AV,"p1b"),still("F",AV[1],END,"p2")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"],(a["id"],b["id"])
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(OFF),"-t",str(END),"-i","dry2.wav","-c:a","pcm_s16le","public/a/n.wav"],check=True)
json.dump(dict(format="9x16",fps=25,durationSec=END,shots=S,captions=captions(SAY),disclosure=D,disclosureWindowsSec=[[0,5],[AV[1],END]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=AV[0],endSec=AV[1],offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="Watch the full video",startSec=AV[1],endSec=END)]),open("props.json","w"))
print("ASSEMBLE_OK")
