import json,re,difflib,subprocess,sys
sys.path.insert(0,'/home/claude/bd/w')
from content import D
from build import say
W='/home/claude/bd';V=W+'/voice'
S=[dict(id=f"S{i+1:02d}",line=d['line'],say=say(d['line']),chapter=d.get('chapter'),av=d['av']) for i,d in enumerate(D)]
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
dur=P(V+'/final.wav');F=lambda x:round(round(x*25)/25,3)
nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
toks=[];own=[]
for i,s in enumerate(S):
    for w in re.split(r'[\s-]+',s['say']):
        if nm(w):toks.append(nm(w));own.append(i)
c2=[]
for c in json.load(open(V+'/final-captions.json')):
    ps=[x for x in re.split(r'[\s-]+',c['word']) if nm(x)]
    for k,x in enumerate(ps):
        d=(c['endMs']-c['startMs'])/len(ps);c2.append((nm(x),c['startMs']+d*k,c['startMs']+d*(k+1)))
sm=difflib.SequenceMatcher(None,toks,[c[0] for c in c2],autojunk=False);print('match',round(sm.ratio(),3))
t0=[None]*len(toks);t1=[None]*len(toks)
for tag,a,b,x,y in sm.get_opcodes():
    if tag=='equal':
        for k in range(b-a):t0[a+k],t1[a+k]=c2[x+k][1],c2[x+k][2]
    elif tag!='insert':
        s=c2[x][1] if y>x else (t1[a-1] if a else 0);e=c2[y-1][2] if y>x else (c2[y][1] if y<len(c2) else dur*1000)
        for k in range(b-a):t0[a+k]=s+(e-s)*k/(b-a);t1[a+k]=s+(e-s)*(k+1)/(b-a)
        if tag=='delete':print('MISSING',toks[a:b],own[a]+1)
T={};first={}
for i,o in enumerate(own):first.setdefault(o,i)
for i,s in enumerate(S):T[s['id']]=0 if i==0 else F(max(0,t0[first[i]]/1000-.10))
DUR=F(max(dur+1.2,T['S88']+6.0));ids=[s['id'] for s in S]
end=lambda i:T[ids[ids.index(i)+1]] if i!=ids[-1] else DUR
disp=[]
for i,s in enumerate(S):
    idx=[k for k,o in enumerate(own) if o==i];nt=[toks[k] for k in idx];dw=s['line'].split();dn=[nm(x) for x in dw]
    st=[None]*len(dw);en=[None]*len(dw)
    for tag,a,b,x,y in difflib.SequenceMatcher(None,dn,nt,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(b-a):st[a+k],en[a+k]=t0[idx[x+k]],t1[idx[x+k]]
        elif b>a:
            s0=t0[idx[x]] if y>x else (en[a-1] if a else t0[idx[0]]);e0=t1[idx[y-1]] if y>x else s0+120
            for k in range(b-a):st[a+k]=s0+(e0-s0)*k/(b-a);en[a+k]=s0+(e0-s0)*(k+1)/(b-a)
    for k,w in enumerate(dw):disp.append(dict(word=w,startMs=round(st[k]),endMs=round(en[k]),sc=s['id']))
for a,b in zip(disp,disp[1:]):
    if b['startMs']<a['startMs']:b['startMs']=a['startMs']+20
def at(sc,word,n=1):
    c=[d for d in disp if d['sc']==sc and nm(word) in (nm(d['word']),nm(d['word'].replace('’',"'").split("'")[0]))];assert len(c)>=n,(sc,word);return F(c[n-1]['startMs']/1000)
G,Y,N,O='#35D07F','#FFC23D','#A9B6CC','#FF7A59'
R={k:v for k,v in {'01':'BD-R01_tour','04':'BD-R04_credit-counter','05':'BD-R05_ai-builder','06':'BD-R06_run-five-pages','06b':'BD-R06b_download-and-price-list','07':'BD-R07_schedule-and-self-healing','10':'BD-R10_pricing-page','19':'BD-R19_scrapers-library-tour'}.items()}
shots=[];txt=[];cuts=[]
def add(kind,a,b,**k):shots.append(dict(id=f"{len(shots)+1:03d}",startSec=F(a),endSec=F(b),kind=kind,src=k.pop('src',''),**k));return shots[-1]
def rec(a,b,f,ss,fx=None,hold=False):
    s=add('clip',a,b);s['src']=f"assets/r{s['id']}.mp4"
    if fx:s['focus']=dict(x=fx[0],y=fx[1],w=fx[2],**({'hold':True} if hold else {}))
    cuts.append((s['id'],'rec',f,ss,b-a))
def still(a,b,p):add('still',a,b,src=f'stills/{p}.png')
def bro(a,b,pid,ss):
    s=add('broll',a,b);s['src']=f"broll/b{s['id']}.mp4";cuts.append((s['id'],'broll',str(pid),ss,b-a))
def chart(a,b,**c):c['bg']='stills/'+c['bg']+'.png';add('chart',a,b,chart=c)
def text(a,b,t,top=120):txt.append(dict(text=t,startSec=F(a),endSec=F(b),top=top))
r=lambda t,a:round(t-a,2)
t=T;SRC='brightdata.com/pricing/web-scraper, read December 28, 2026'
# hook
rec(0,t['S02'],'10',48,(330,110,1260),True);shots[-1].update(overlay=['YOUR FIRST MONTH: $?'],headline=True,overlayTop=40)
bro(t['S02'],t['S03'],380334,.5)
m=at('S03','what');rec(t['S03'],m,'10',66,(340,383,1240));rec(m,t['S04'],'06b',31,(0,220,1240));
still(t['S04'],t['S06'],'f1');bro(t['S06'],t['S07'],273922,1)
# use
still(t['S07'],t['S08'],'f2');rec(t['S08'],t['S09'],'19',.5,None);rec(t['S09'],t['S10'],'19',23,(240,480,1000),True);text(at('S09','1145')-.1,t['S10']-.1,'1,145 store websites',40)
rec(t['S10'],t['S11'],'19',11.8,(240,500,1030));bro(t['S11'],t['S12'],380332,1);text(t['S11']+.3,t['S12']-.2,'Prices. Research. Travel rates. AI.')
rec(t['S12'],t['S13'],'01',2,None);rec(t['S13'],t['S14'],'01',33,(0,250,900))
# legit
a=t['S14'];chart(a,t['S17'],type='race',bg='f3',title='Is Bright Data legit?',bars=[dict(label='G2, 361 reviews',value=4.7,display='4.7 out of 5',color='#1FC8B4',at=r(at('S15','4.7'),a)-.3),dict(label='Trustpilot, 1,056 reviews',value=4.1,display='4.1 out of 5',color=Y,at=r(at('S16','4.1'),a)-.3)],source='G2 and Trustpilot, read December 28, 2026')
m=at('S17',"I'll");bro(t['S17'],m,107425,1);bro(m,t['S18'],137186,1)
text(t['S17']+.3,m-.1,'Praise: the support team')
rec(t['S18'],t['S19'],'10',67.5,(340,383,1240),True);text(t['S18']+.4,t['S19']-.1,'50,000+ customers, by their count',40)
m=at('S19','Those');bro(t['S19'],m,8252,2);bro(m,t['S20'],273922,7.5);text(m+.2,t['S20']-.1,'Their claims. Ask for copies.')
a=t['S20'];chart(a,t['S21'],type='note',bg='f1',title='Meta v. Bright Data',items=[dict(t='Fought over public data',at=.6),dict(t='2024: the judge sided with Bright Data',at=r(at('S20','2024'),a)-.2)],source='TechCrunch, January 24, 2024')
still(t['S21'],t['S23'],'f4');text(at('S21','read')-.2,t['S22']-.1,"Read the site's rules first");text(t['S22']+.3,t['S23']-.3,'Protect your own accounts')
# free
a=t['S23'];chart(a,t['S26'],type='big',bg='f5',value='5,000',label='free credits every month, no card for scrapers',titleAt=.5,source="Bright Data free plan help page, read December 28, 2026")
rec(t['S26'],t['S27'],'04',28,(760,120,960));rec(t['S27'],t['S28'],'04',36,(860,200,760),True);text(t['S26']+.3,t['S27']-.1,'1 credit = 1 record',760);text(t['S27']+.3,t['S28']-.2,'1 record = 1 row in your sheet',760)
a=t['S28'];chart(a,t['S30'],type='credits',bg='f3',title='One full day of testing',bars=[dict(label='Used',value=67,display='67',color=O,at=max(.4,r(at('S28','67'),a)-.8)),dict(label='Free every month',value=5000,display='5,000',color='#1FC8B4',at=.5)],source='My Bright Data account, December 22, 2026')
rec(t['S30'],t['S31'],'04',37,(860,330,640))
# test
rec(t['S31'],t['S32'],'05',9,None);rec(t['S32'],t['S33'],'05',11,(560,60,800));text(at('S32','every')-.1,t['S33']-.1,'You can press every one of these',760)
rec(t['S33'],t['S34'],'05',25,(600,320,820));text(t['S33']+.4,t['S34']-.1,'A store made for practice',60)
rec(t['S34'],t['S35'],'05',37,(600,320,820),True)
rec(t['S35'],t['S36'],'05',82.5,(540,330,920));rec(t['S36'],t['S37'],'05',115,(1120,170,800));text(at('S36','Switch'),t['S37']-.1,'Price: set it to Text',700)
m=at('S37','you');rec(t['S37'],m,'05',128.5,(560,430,900),True);rec(m,t['S38'],'05',149,(540,420,920),True)
rec(t['S38'],t['S39'],'05',171,(640,400,640));rec(t['S39'],t['S40'],'06',53,(240,380,900),True);text(t['S39']+.1,t['S40']-.1,'5 pages',60)
rec(t['S40'],t['S41'],'06',82,(240,330,1100),True);text(at('S40','last')-.2,t['S41']-.1,'4 done, 1 slow',60)
rec(t['S41'],t['S42'],'06b',.5,(240,250,1100),True);text(at('S41','two')-.2,t['S42']-.1,'2 min 29 sec',60)
m=at('S42','You');rec(t['S42'],m,'06b',13.5,(260,300,800),True);rec(m,t['S43'],'06b',31,(0,220,1240));rec(t['S43'],t['S44'],'06b',36,(480,220,1000));rec(t['S44'],t['S45'],'06b',38,(0,220,1240),True)
rec(t['S45'],t['S46'],'07',19,(240,320,900));rec(t['S46'],t['S47'],'07',30,(1100,330,820));text(at('S46','pick')-.1,t['S47']-.2,'Once a week may be plenty',60)
rec(t['S47'],t['S48'],'07',55,(240,310,900));text(at('S47','I')-.1,t['S48']-.1,'Not tested yet',60)
# cons
still(t['S48'],t['S49'],'f6');text(at('S48','you',2)-.1,t['S49']-.2,'What I\'d tell a friend')
bro(t['S49'],t['S50'],8252,8);bro(t['S50'],t['S51'],137186,3.5);text(t['S49']+.3,t['S49']+4,'1. Account checks');text(t['S50']+.3,t['S51']-.2,'Most jobs skip the check')
still(t['S51'],t['S53'],'f7');text(t['S51']+.1,at('S52','it')-.1,'2. Your country');text(at('S52','it'),t['S53']-.1,'December 1: more countries cut off')
a=t['S53'];chart(a,t['S54'],type='note',bg='f7',title='Load small amounts',items=[dict(t='Check the restricted country list',at=r(at('S53','check'),a)-.1),dict(t="Only load what you'll use soon",at=r(at('S53','only'),a)-.1)],source='Bright Data help pages and Trustpilot reviews, read December 28, 2026')
rec(t['S54'],t['S55'],'06',52,(240,400,1160));text(t['S54']+.3,t['S55']-.2,"3. It doesn't stop by itself",60)
m=at('S55','Set');rec(t['S55'],m,'04',30,(760,60,960));rec(m,t['S56'],'10',50,(600,220,800),True);text(m+.1,t['S56']-.1,'Set a limit every time',40)
bro(t['S56'],t['S57'],170068,3.2);text(t['S56']+.3,at('S56','In')-.1,"4. Some sites won't load");text(at('S56','In'),t['S57']-.1,'Target, G2: no luck in testing')
rec(t['S57'],t['S58'],'05',29,(600,320,820),True);text(t['S57']+.3,t['S58']-.1,'Test your site on free credits',60)
bro(t['S58'],t['S59'],232538,1);text(t['S58']+.3,t['S59']-.1,'Free plan: link below')
a=t['S59'];chart(a,t['S60'],type='checklist',bg='f6',title='5. Many prices. Pick one.',items=[dict(t='By the record',at=r(at('S59','record'),a)-.3,done=r(at('S59','pick'),a)),dict(t='By the page',at=r(at('S59','page'),a)-.3),dict(t='By the gigabyte',at=r(at('S59','gigabyte'),a)-.3)],source=SRC)
# price
rec(t['S60'],t['S62'],'10',50.5,(600,220,800));text(at('S61','1.50')-.2,t['S62']-.1,'$1.50 per 1,000 records',40)
rec(t['S62'],t['S63'],'10',60.5,(340,170,1200));rec(t['S63'],t['S65'],'10',54.5,(860,220,800));text(at('S64','384000')-.2,t['S65']-.1,'384,000 records',40)
still(t['S65'],t['S67'],'f8');text(at('S65','follow')-.1,t['S66']-.2,'A few hundred products, once a day')
rec(t['S67'],t['S69'],'10',20.8,(340,450,1220));text(t['S67']+.2,t['S68']-.1,'10,000 records',40);text(t['S68']+.1,t['S69']-.1,'Their slider: $15',40)
rv=F(at('S70','7.50')-.12)
a=t['S69'];chart(a,rv,type='race',bg='f5',title='10,000 records',bars=[dict(label='Free',value=5000,display='5,000',color=G,at=.5),dict(label='You pay for',value=5000,display='5,000',color=Y,at=1.0)],source=SRC)
a=rv;chart(a,t['S72'],type='big',bg='f5',value='$7.50',label='5,000 paid records at $1.50 per 1,000',titleAt=.05,source='My math from '+SRC)
rec(t['S72'],t['S73'],'04',30,(760,120,960));text(t['S72']+.3,t['S73']-.1,'Every other day: $0',760)
bro(t['S73'],t['S74'],42305,1);text(t['S73']+.2,t['S74']-.2,'Fewer rows, smaller bill')
m=at('S74','Prices');bro(t['S74'],m,83875,1);bro(m,t['S75'],107425,8);text(m,t['S75']-.1,'Check the price page first')
a=t['S75'];chart(a,t['S77'],type='race',bg='f3',title='At 340,000 records a month',bars=[dict(label='Pay as you go',value=502.5,display='$502.50',color=O,at=.5),dict(label='$499 plan',value=499,display='$499',color='#1FC8B4',at=1.1)],source='My math from '+SRC+'. Pay as you go counts 5,000 free.')
# who
still(t['S77'],t['S79'],'f2');text(at('S77','start')-.1,t['S78']-.1,'Working alone: start free');text(at('S78','strong')-.2,t['S79']-.2,'Agency: strong fit')
bro(t['S79'],t['S80'],380332,.5);text(at('S79','this')-.2,t['S80']-.2,'Company: built for you')
still(t['S80'],t['S82'],'f4');text(t['S80']+.2,t['S81']-.2,'Skip it for one small list');text(t['S81']+.4,t['S82']-.2,'Restricted country? Banned site? Pass.')
still(t['S82'],t['S84'],'f1');text(at('S82','legit')-.1,t['S83']-.2,'Legit. Free to start. Cheap first month.');text(t['S83']+.2,t['S84']-.1,'Which website would you pick?')
rec(t['S84'],t['S85'],'10',47.5,(330,220,800));text(at('S84','Run'),t['S85']-.1,'One small test. No card.',40)
bro(t['S85'],t['S86'],10822,1)
add('wan',t['S86'],t['S87'],src='clips/w2.mp4');rec(t['S87'],t['S88'],'19',.5,None);add('wan',t['S88'],DUR,src='clips/w3.mp4')
AV=[s['id'] for s in S if s['av']];av=[]
for s in AV:
    a,b=T[s],end(s)
    if av and abs(av[-1][1]-a)<.01:av[-1][1]=b
    else:av.append([a,b])
for x,y in zip(shots,shots[1:]):assert abs(x['endSec']-y['startSec'])<.001,(x,y)
for s in shots:
    d=s['endSec']-s['startSec']
    if d<1 or d>(17 if s['kind'] in('still','chart') else 10):print('LEN',s['id'],s['kind'],round(d,1),s['startSec'])
    if s['kind'] in('clip',):
        for a,b in av:
            if a<s['endSec']-.01 and b>s['startSec']+.01:print('AVATAR OVER RECORDING',s['id'])
ln={}
for s in shots:ln[s['kind']]=round(ln.get(s['kind'],0)+s['endSec']-s['startSec'])
print('dur',DUR,'shots',len(shots),ln,'avatar',round(sum(b-a for a,b in av),1),len(av))
c0=T['S86']
props=dict(format='16x9',fps=25,durationSec=DUR,shots=shots,captions=[{k:v for k,v in d.items() if k!='sc'} for d in disp],disclosure='Some links here are affiliate links. I may earn a commission.',disclosureWindowsSec=[[0,5],[c0,DUR]],cornerTag='Affiliate links',grade=False,avatarBlocks=[dict(src=f'avatar/av{n+1}.webm',startSec=F(a),endSec=F(b)) for n,(a,b) in enumerate(av)],narrationSrc='narration/narration.wav',screenText=txt,ctaButtons=[dict(text='Start free: link below',startSec=c0,endSec=F(max(c0+5,T['S88'])))])
json.dump(props,open(W+'/new/props.json','w'),indent=1,ensure_ascii=False);json.dump(dict(T=T,av=av,DUR=DUR),open(W+'/new/time.json','w'))
ch=[(T[s['id']],s['chapter']) for s in S if s['chapter']];open(W+'/new/chapters.txt','w').write("\n".join(f"{int(a//60)}:{int(a%60):02d} {c}" for a,c in ch));print(open(W+'/new/chapters.txt').read())
print([(round(a,2),round(b,2)) for a,b in av])
if 'cut' in sys.argv:
    BL={'10':[[1405,66,105,44]],'04':[[1060,10,112,42]],'05':[[1040,10,130,44],[1085,64,130,46]],'06':[[1085,64,130,46],[740,444,160,54]],'06b':[[740,332,160,118],[1085,10,130,46]],'07':[[1040,10,130,44],[1085,64,130,46]],'19':[[1040,10,130,42],[1085,64,130,46]],'01':[[1060,0,120,42]]}
    for sid,k,f,ss,d in cuts:
        if k=='broll':o=f'{W}/pub/broll/b{sid}.mp4';src=f'{W}/broll/pixabay_{f}.mp4';vf='scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=25'
        else:
            o=f'{W}/pub/assets/r{sid}.mp4';src=f'{W}/r/{R[f]}.mp4';pre=''
            for q,(x,y,w,h) in enumerate(BL.get(f,[])):pre+=f"split[a{q}][b{q}];[b{q}]crop={w}:{h}:{x}:{y},boxblur={min(12,h//2-1)}:8:{min(5,h//4-1)}:8[c{q}];[a{q}][c{q}]overlay={x}:{y},"
            vf=pre+'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x2A2D34,fps=25'
        L=P(src)
        if ss+d>L:print('HOLD',sid,f,round(ss+d-L,1))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',f'{d+.2:.2f}','-i',src,'-an','-vf',vf+f',tpad=stop_mode=clone:stop_duration={max(.4,ss+d-L+.4):.2f},format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-g','25',o],check=True)
    print('CUT',len(cuts))
