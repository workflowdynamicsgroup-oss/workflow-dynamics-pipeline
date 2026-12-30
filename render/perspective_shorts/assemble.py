# Builds the props and cuts the recordings for the three Perspective Shorts (Dec 29, 2026).
# Run in a folder holding st/ (recordings), v/ (final voice and word times), n/ (scripts). Writes public/ and p1..p3.json
import json,re,subprocess,os
D="Some links here are affiliate links. I may earn a commission."
N={1:"discovery-call-questions",2:"ai-funnel-builder",3:"sales-funnel-for-beginners"}
Q="PF-R04b-c2_new-question-in-quiz";E="PF-R04b-c3_second-ending";T="PF-R02-c1_type-the-request"
def caps(i):
  W=json.load(open(f"v/{N[i]}.json")); S=open(f"n/{N[i]}-narration.txt").read().replace("thirty-one","31").split()
  assert len(S)==len(W),(i,len(S),len(W))
  for w,s in zip(W,S):
    if re.sub(r"\W","",w["word"].lower())!=re.sub(r"\W","",s.lower()): print("caption",w["word"],"->",s)
    w["word"]=s
  return W
def still(n,id,a,b,o=None,top=440,**k):
  s=dict(id=id,startSec=a,endSec=b,kind="still",src=f"p/p{n}.png",**k)
  if o: s.update(overlay=[o],overlayTop=top)
  return s
def stat(id,a,b,v,l,s,bg,drop=85): return dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=dict(value=v,label=l,source=s,bg=f"p/p{bg}.png",drop=drop))
def clip(i,id,a,b,src,t0,box,bg,o=None,span=None,ring=None,top=None,width=None,**k):
  f=f"public/c/{i}{id}.mp4"; d=b-a+0.2; span=span or d
  if not os.path.exists(f):
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t",str(span),"-i",f"st/{src}.mp4","-vf",f"setpts=PTS*{d/span},fps=25,tpad=stop_mode=clone:stop_duration=3","-t",str(d),"-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",f],check=True)
  x,y,w,h=box; p=dict(x=x,y=y,w=w,h=h,srcW=1920,bg=f"p/p{bg}.png")
  if ring: p["ring"]=dict(zip("xywh",ring[:4]),atSec=ring[4])
  if top: p["top"]=top
  if width: p["width"]=width
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"c/{i}{id}.mp4",panel=p,**k)
  if o: s.update(overlay=[o],overlayTop=440)
  return s
def base(i,dur,shots,av,cta,text):
  for a,b in zip(shots,shots[1:]): assert abs(a["endSec"]-b["startSec"])<1e-6,(a["id"],b["id"])
  last=shots[-1]["startSec"]
  return dict(format="9x16",fps=25,durationSec=dur,shots=shots,captions=caps(i),disclosure=D,disclosureWindowsSec=[[0,5],[last,dur]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src=f"a/a{i}.webm",startSec=av[0],endSec=av[1],offsetSec=0)],narrationSrc=f"a/n{i}.wav",screenText=[dict(text=text,startSec=av[0]+.3,endSec=av[1],top=545)],ctaButtons=[dict(text="Watch the full video",startSec=cta,endSec=dur)])
os.makedirs("public/c",exist_ok=True)
H=(985,385,385,125); PH=(972,98,400,712)
h1=dict(top="DISCOVERY CALL QUESTIONS",big="ASK THESE 4")
s1=[clip(1,"A",0,2.2,Q,4.5,H,3,hook=h1,top=845),
 clip(1,"B",2.2,4.92,Q,12,PH,1,hook=h1,width=520,top=850),
 still(2,"C",4.92,6.16,"ASK THESE 4"),
 clip(1,"D",6.16,7.2,Q,5,H,2,"1. WHAT DO YOU WANT?"),
 clip(1,"E",7.2,9.48,Q,10.4,H,2,"2. HOW MANY DAYS?"),
 clip(1,"F",9.48,10.8,Q,16.6,H,2,"3. HOW LONG EACH DAY?"),
 clip(1,"G",10.8,12.68,Q,22.2,H,2,"4. WHAT GETS IN THE WAY?"),
 still(3,"H",12.68,14.6,"1 SHORT QUIZ FUNNEL"),
 clip(1,"I",14.6,17.12,"PF-R05-c4_lead-arrives",13,(1440,592,460,190),4,"EVERY ANSWER, 1 CARD",ring=(1498,652,154,42,.9)),
 clip(1,"J",17.12,18.44,"PF-R05-c4_lead-arrives",13,(1440,112,460,120),3,"OUR DEMO LEAD"),
 stat("K",18.44,21.6,"More daily energy","Dana's main goal","Demo lead, my test quiz, Dec 28, 2026",4,drop=135),
 still(1,"L",21.6,24.64),still(5,"M",24.64,29.032,"WHAT WOULD YOU ASK FIRST?")]
p1=base(1,29.032,s1,(21.6,24.64),25.94,"BUILD IT STEP BY STEP")
h2=dict(top="AI FUNNEL BUILDER",big="1 TYPED REQUEST")
TB=(650,295,620,205)
s2=[clip(2,"A",0,1.96,"PF-R02-c7_phone-view-and-pages",6,(972,165,400,652),6,hook=h2,width=520,span=1.0),
 clip(2,"B",1.96,3.6,"PF-R02-c7_phone-view-and-pages",2,(570,150,1180,370),6,hook=h2,top=845),
 still(6,"C",3.6,5.84,"AI FUNNEL BUILDER"),
 clip(2,"D",5.84,9.96,T,1.5,TB,7,"1 TYPED REQUEST",span=11.8),
 clip(2,"E",9.96,11.2,T,13.4,TB,8,"WHO YOU HELP",ring=(822,318,392,27,.1)),
 clip(2,"F",11.2,12.08,T,13.4,TB,8,"WHAT TO ASK",ring=(674,341,580,47,.05)),
 clip(2,"G",12.08,13.56,T,13.4,TB,8,"WHAT TO LEAVE OUT",ring=(762,384,425,27,.2)),
 clip(2,"H",13.56,15.96,"PF-R02-c3_ai-asks-questions",10.4,(15,450,390,150),10,"4 QUICK QUESTIONS"),
 stat("I",15.96,18.92,"31 seconds","on the builder's own counter","My recording, Dec 28, 2026",8),
 clip(2,"J",18.92,20.16,"PF-R05-c1_publish",14,(740,292,480,115),7,"PRESS PUBLISH"),
 still(9,"K",20.16,21.6,"TAKE IT YOURSELF"),
 clip(2,"L",21.6,23.28,"PF-R05-c4_lead-arrives",3,(85,190,620,235),9,"YOUR LEAD SHOWS UP",ring=(100,324,280,104,.5)),
 still(7,"M",23.28,26.12),still(10,"N",26.12,29.666667,"SAVE THIS FOR LATER")]
p2=base(2,29.666667,s2,(23.28,26.12),27.3,"THE EXACT REQUEST TO COPY")
h3=dict(top="SALES FUNNEL FOR BEGINNERS",big="4 PARTS")
s3=[clip(3,"A",0,1.52,"PF-R05-c2_customer-starts",0.1,(372,112,1160,370),11,hook=h3,top=845),
 still(11,"B",1.52,3.44,hook=h3),
 clip(3,"C",3.44,5.16,Q,0.2,(985,391,385,132),12,"PART 1: FRONT PAGE",top=830),
 clip(3,"D",5.16,7.0,Q,5,H,13,"PART 2: QUESTIONS"),
 clip(3,"E",7.0,9.2,E,2.6,(995,385,370,165),15,"PART 3: FORM"),
 clip(3,"F",9.2,11.72,"PF-R05-c3_customer-finishes",7.4,(690,190,540,205),12,"PART 4: THANK YOU PAGE"),
 stat("G",11.72,13.92,"2 endings","Each visitor gets the page that fits","My test quiz, Dec 28, 2026",13),
 still(14,"H",13.92,15.32,"2 DAYS A WEEK"),
 clip(3,"I",15.32,18.52,E,13,(985,362,385,112),14,"THEIR OWN ENDING",ring=(1003,374,252,84,1.4)),
 still(15,"J",18.52,21.52),still(11,"K",21.52,24.917417,"SEND THIS TO A BEGINNER")]
p3=base(3,24.917417,s3,(18.52,21.52),22.98,"TYPE IT, AI BUILDS IT")
for i,p in ((1,p1),(2,p2),(3,p3)): json.dump(p,open(f"p{i}.json","w"))
print("ASSEMBLE_OK")
