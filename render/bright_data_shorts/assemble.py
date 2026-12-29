import json,re
D="Some links here are affiliate links. I may earn a commission."
def caps(i,narr):
  W=json.load(open(f"W{i}/captions-fixed.json"))
  num={"five thousand":"5,000","sixty-seven":"67","twenty-five":"25"}
  t=open(narr).read()
  for a,b in num.items(): t=t.replace(a,b)
  S=t.split()
  assert len(S)==len(W),(len(S),len(W))
  for w,s in zip(W,S):
    a=re.sub(r"\W","",w["word"].lower()); b=re.sub(r"\W","",s.lower())
    if a!=b: print("caption",w["word"],"->",s)
    w["word"]=s
  return W
def base(i,narr,dur,shots,av,last,text):
  return dict(format="9x16",fps=25,durationSec=dur,shots=shots,captions=caps(i,narr),disclosure=D,disclosureWindowsSec=[[0,5],[last,dur]],cornerTag="Affiliate links",grade=False,avatarBlocks=[dict(src=f"s{i}/a.webm",startSec=av[0],endSec=av[1],offsetSec=0)],narrationSrc=f"s{i}/n.wav",screenText=text,ctaButtons=[dict(text="Watch the full video",startSec=last+.4,endSec=dur)])
def still(p,id,a,b,o=None): 
  s=dict(id=id,startSec=a,endSec=b,kind="still",src=f"{p}/{id}.png")
  if o: s.update(overlay=[o],overlayTop=440)
  return s
def stat(id,a,b,v,l,s,bg,bars=None):
  st=dict(value=v,label=l,source=s,bg=bg)
  if bars: st["bars"]=bars
  return dict(id=id,startSec=a,endSec=b,kind="stat",src="",stat=st)
def clip(p,id,a,b,pan,o=None,**k):
  s=dict(id=id,startSec=a,endSec=b,kind="clip",src=f"{p}/{id}.mp4",panel=dict(srcW=1920,**pan),**k)
  if o: s.update(overlay=[o],overlayTop=440)
  return s
R=lambda x,y,w,h,t:dict(x=x,y=y,w=w,h=h,atSec=t)
s1=[clip("s1","S1a",0,4.075,dict(x=960,y=58,w=440,h=127,bg="s1/S2b.png",ring=R(978,157,205,30,2.1)),hook=dict(top="BRIGHT DATA FREE TRIAL",big="5,000 ROWS")),
 stat("S2a",4.075,6.88,"5,000","free credits every month","Bright Data free plan page, Dec 29, 2026","s1/S3a.png"),
 still("s1","S2b",6.88,8.375,"REFILLS ON THE 1ST"),
 still("s1","S3a",8.375,12.0,"1 CREDIT = 1 ROW"),
 still("s1","S3b",12.0,15.295,"5,000 PRODUCTS"),
 stat("S4a",15.295,18.329,"67","One full day of testing","My account, Dec 22, 2026","s1/S6a.png",[dict(label="Used in a day",value=67,display="67",win=True),dict(label="Free each month",value=5000,display="5,000",win=False)]),
 clip("s1","S5a",18.329,21.386,dict(x=540,y=130,w=890,h=284,bg="s1/S3a.png")),
 still("s1","S6a",21.386,23.34,"SET A LIMIT FIRST"),
 clip("s1","S6b",23.34,26.674,dict(x=960,y=58,w=440,h=127,bg="s1/S6a.png",ring=R(976,121,402,37,0.3)),"LIMIT: 25 ROWS"),
 still("s1","S7a",26.674,30.473917)]
p1=base(1,"bright-data-free-trial-narration.txt",30.473917,s1,(18.32,21.40),26.674,[dict(text="NO CARD NEEDED",startSec=19.9,endSec=21.386,top=545)])
s2=[clip("s2","S1a",0,4.087,dict(x=0,y=162,w=890,h=175,top=890,bg="s2/S6b.png",ring=R(444,162,136,175,1.1)),hook=dict(top="COMPETITOR PRICE MONITORING",big="5 PAGES")),
 still("s2","S2b",4.087,5.94,"PRACTICE BOOKSTORE"),
 stat("S2a",5.94,9.438,"5 rows","from 5 product pages","My account, Dec 22, 2026","s2/S2b.png"),
 still("s2","S3a",9.438,11.387,"NO CODE"),
 clip("s2","S3b",11.387,14.275,dict(x=640,y=270,w=720,h=235,bg="s2/S3a.png",ring=R(684,402,632,80,1.7)),"PLAIN ENGLISH"),
 clip("s2","S4a",14.275,18.348,dict(x=1325,y=150,w=565,h=182,bg="s2/S6b.png",ring=R(1344,264,552,46,1.9)),"PRICE COLUMN: TEXT"),
 stat("S5a",18.348,21.941,"2.5 min","for all 5 pages","My account, Dec 22, 2026","s2/S6b.png"),
 still("s2","S6a",21.941,24.3),still("s2","S6b",24.3,26.22),
 still("s2","S7a",26.22,30.556417)]
p2=base(2,"competitor-price-sheet-narration.txt",30.556417,s2,(21.92,26.20),26.22,[dict(text="READ THEIR RULES FIRST",startSec=22.6,endSec=24.9,top=545),dict(text="THEN RUN IT",startSec=25.1,endSec=26.22,top=545)])
for s in s2:
  if s["kind"]=="stat": s["stat"]["drop"]=85
json.dump(p1,open("p1.json","w"));json.dump(p2,open("p2.json","w"))
