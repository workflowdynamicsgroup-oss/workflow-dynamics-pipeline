# Props and clips for the Short "which-lead-first-claude" (Dec 31, 2026). Run in the work folder that holds the recording, voice and pictures.
import json,re,subprocess,cv2,numpy as np
D="Some links here are affiliate links. I may earn a commission."; R9="BD-R09_call-list.mp4"
# pictures: paint out the laptop logo and the made-up chip lettering
im=cv2.imread("p1.png");h,w=im.shape[:2];s=w/400
m=np.zeros((h,w),np.uint8);cv2.ellipse(m,(int(285*s),int(461*s)),(int(11*s),int(13*s)),0,0,360,255,-1)
cv2.imwrite("public/p/p1.png",cv2.inpaint(im,m,9,cv2.INPAINT_TELEA))
b=cv2.GaussianBlur(cv2.imread("public/p/p1.png"),(0,0),16);cv2.imwrite("public/p/p1b.png",b)  # soft room behind the big avatar, so nothing shows through the faded chest
im=cv2.imread("p2.png")
x0,x1,y0,y1=[int(v*s) for v in (120,286,272,430)]
blk=cv2.GaussianBlur(im[y0:y1,x0:x1],(0,0),28);n=np.random.default_rng(1).normal(0,5,blk.shape[:2])[...,None]
face=np.clip(blk+n,0,255).astype(np.uint8);a=np.zeros(blk.shape[:2],np.float32);a[12:-12,12:-12]=1;a=cv2.GaussianBlur(a,(0,0),6)[...,None]
im[y0:y1,x0:x1]=(face*a+im[y0:y1,x0:x1]*(1-a)).astype(np.uint8);cv2.imwrite("public/p/p2.png",im)
cv2.imwrite("public/p/p3.png",cv2.imread("p3.png"))
# captions: the script's own words and spelling, Whisper's times
W=json.load(open("v_captions.json"));W=W if isinstance(W,list) else W["words"];C=[];i=0
while i<len(W):
  w=dict(W[i]);t=w["word"].strip()
  if t=="4" and W[i+1]["word"].strip()==".8": t="4.8";w["endMs"]=W[i+1]["endMs"];i+=1
  if t=="Everyone":
    mid=(w["startMs"]+w["endMs"])//2;C.append(dict(word="Every",startMs=w["startMs"],endMs=mid));C.append(dict(word="one",startMs=mid,endMs=w["endMs"]));i+=1;continue
  t={"buy":"by","data":"Data","beats,":"beats","list,":"list"}.get(t,t);C.append(dict(word=t,startMs=w["startMs"],endMs=w["endMs"]));i+=1
want=open("/home/claude/s1/which-lead-first-claude-narration.txt").read().replace("Clawed","Claude").replace("Three reviews","3 reviews").replace("three hundred eighty-two","382").replace("four point eight","4.8").replace("five to","5 to").split()
assert [c["word"] for c in C]==want,[(a,b) for a,b in zip([c["word"] for c in C],want) if a!=b]
def clip(id,a,b,t0,span,box,bg,o=None,ring=None,width=1000,top=850,hook=None):
  f=f"public/c/{id}.mp4";d=b-a+.2
  subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",R9,"-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",f],check=True)
  x,y,w,h=box;p=dict(x=x,y=y,w=w,h=h,srcW=1920,bg=f"p/p{bg}.png",width=width,top=top)
  if ring:p["ring"]=dict(zip("xywh",ring[:4]),atSec=ring[4])
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{id}.mp4",panel=p)
  if o:s.update(overlay=[o],overlayTop=440)
  if hook:s["hook"]=hook
  return s
def stat(id,a,b,bg,drop=0,**k):
  st=dict(source="My run, Dec 22, 2026",bg=f"p/p{bg}.png",**k)
  if drop:st["drop"]=drop
  return dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=st)
H=dict(top="CLAUDE LEAD GENERATION",big="3 BEATS 382");L=(842,382,185,158)
B=lambda l,v,d,w=False:dict(label=l,value=v,display=d,win=w)
S=[clip("A1",0,1.2,10.5,1,L,3,ring=(935,512,92,27,.1),width=468,top=762,hook=H),
 clip("A2",1.2,2.3,10.5,1,L,3,ring=(935,382,92,27,.05),width=468,top=762,hook=H),
 clip("B",2.3,3.9,31,1.5,(932,252,212,79),3,ring=(1019,253,124,26,.3),width=880,hook=H),
 clip("C",3.9,5.7,13.2,3.6,(842,222,300,98),2,"BRIGHT DATA: 12 COMPANIES",width=960),
 clip("D",5.7,7.42,17.2,4,(842,222,330,104),2,"CLAUDE SORTED THE LIST"),
 clip("E",7.42,8.5,28.3,2.2,(932,222,212,160),2,"5 CALL FIRST",width=540),
 stat("F",8.5,10.5,2,value="12 companies",label="Claude's call order",bars=[B("Call first",5,"5",True),B("Call next",5,"5"),B("Skip for now",2,"2")]),
 stat("G",10.5,13.7,1,drop=140,value="4.8 to 5.0",label="Google rating, all 12"),
 clip("H",13.7,15.4,21,1.5,(842,222,330,104),3,"GO BY REVIEWS",ring=(932,251,90,74,.2)),
 stat("I",15.4,18.0,3,value="3 vs 382",label="Google reviews",bars=[B("Call first",3,"3 reviews",True),B("Skip for now",382,"382 reviews")]),
 clip("J",18.0,20.8,27,1.5,(1136,222,260,81),1,"LITTLE PROOF ONLINE",ring=(1139,252,226,26,.5)),
 dict(id="K",startSec=20.8,endSec=25.4,kind="still",src="p/p1b.png"),
 dict(id="L",startSec=25.4,endSec=28.08,kind="still",src="p/p2.png")]
for a,b in zip(S,S[1:]):assert a["endSec"]==b["startSec"]
subprocess.run(["cp","v_dry.wav","public/a/n.wav"],check=True)
json.dump(dict(format="9x16",fps=25,durationSec=28.08,shots=S,captions=C,disclosure=D,disclosureWindowsSec=[[0,5],[25.4,28.08]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src="a/a.webm",startSec=20.8,endSec=25.4,offsetSec=0,mode="full")],narrationSrc="a/n.wav",ctaButtons=[dict(text="Watch the full video",startSec=25.4,endSec=28.08)]),open("props.json","w"))
print("ASSEMBLE_OK",len(C))
