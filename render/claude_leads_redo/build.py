"""captions + shot list + clips + props for the redo. Usage: build.py [cut]"""
import json,re,difflib,subprocess,sys,os
sys.path.insert(0,'/home/claude/work/new')
from lines import S
W='/home/claude/work';V=W+'/voice'
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',V+'/dry.wav']))
F=lambda x:round(round(x*25)/25,3); DUR=F(dur) if F(dur)<=dur else F(dur)-.04
DUR=F(DUR+1.6)
caps=json.load(open(V+'/captions.json'))
nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
paras=[p for p in open(W+'/new/narration.txt').read().strip().split('\n\n')]
toks=[];own=[]
for i,p in enumerate(paras):
    for w in re.split(r'[\s-]+',p):
        if nm(w): toks.append(nm(w));own.append(i)
c2=[]
for c in caps:
    parts=[x for x in re.split(r'[\s-]+',c['word']) if nm(x)]
    for k,x in enumerate(parts):
        d=(c['endMs']-c['startMs'])/len(parts);c2.append((nm(x),c['startMs']+d*k,c['startMs']+d*(k+1)))
sm=difflib.SequenceMatcher(None,toks,[c[0] for c in c2],autojunk=False);print('match',round(sm.ratio(),3))
t0=[None]*len(toks);t1=[None]*len(toks)
for tag,a,b,x,y in sm.get_opcodes():
    if tag=='equal':
        for k in range(b-a): t0[a+k],t1[a+k]=c2[x+k][1],c2[x+k][2]
    else:
        if tag!='insert': 
            s=c2[x][1] if y>x else (t1[a-1] if a else 0); e=c2[y-1][2] if y>x else (c2[y][1] if y<len(c2) else dur*1000)
            for k in range(b-a): t0[a+k]=s+(e-s)*k/(b-a);t1[a+k]=s+(e-s)*(k+1)/(b-a)
        if tag=='replace': print('DIFF',toks[max(0,a-2):b+1],'|',[c[0] for c in c2[x:y]])
        elif tag=='insert': print('EXTRA',[c[0] for c in c2[x:y]],round(c2[x][1]/1000,1))
        else: print('MISSING',toks[a:b],own[a]+1)
T={};E_={}
first={}
for i,o in enumerate(own): first.setdefault(o,i)
for i,s in enumerate(S): T[s['id']]=0 if i==0 else F(max(0,t0[first[i]]/1000-.10))
ids=[s['id'] for s in S]
def end(i): j=ids.index(i)+1; return T[ids[j]] if j<len(ids) else DUR
# display captions
disp=[]
for i,s in enumerate(S):
    idx=[k for k,o in enumerate(own) if o==i];nt=[toks[k] for k in idx]
    dw=s['line'].strip('"').split() if i not in(7,8) else s['line'].split()
    dn=[nm(x) for x in dw]
    m=difflib.SequenceMatcher(None,dn,nt,autojunk=False)
    st=[None]*len(dw);en=[None]*len(dw)
    for tag,a,b,x,y in m.get_opcodes():
        if tag=='equal':
            for k in range(b-a): st[a+k],en[a+k]=t0[idx[x+k]],t1[idx[x+k]]
        elif b>a:
            s0=t0[idx[x]] if y>x else (en[a-1] if a else t0[idx[0]]); e0=t1[idx[y-1]] if y>x else s0+120
            for k in range(b-a): st[a+k]=s0+(e0-s0)*k/(b-a);en[a+k]=s0+(e0-s0)*(k+1)/(b-a)
    for k,w in enumerate(dw): disp.append(dict(word=w,startMs=round(st[k]),endMs=round(en[k]),sc=s['id']))
for a,b in zip(disp,disp[1:]):
    if b['startMs']<a['startMs']: b['startMs']=a['startMs']+20
def at(sc,word,n=1):
    c=[d for d in disp if d['sc']==sc and nm(d['word'])==nm(word)]
    assert len(c)>=n,(sc,word); return F(c[n-1]['startMs']/1000)
G,Y,N='#35D07F','#FFD23F','#A9B6CC'
R3,R3b,R4,R8,R9,R10=[f for f in('BD-R03_run-search-and-download.mp4','BD-R03b_lawn-care-spreadsheet.mp4','BD-R04_credit-counter.mp4','BD-R08_claude-runs-new-search.mp4','BD-R09_call-list.mp4','BD-R10_pricing-page.mp4')]
shots=[];txt=[];av=[];cuts=[]
def add(kind,a,b,**k): shots.append(dict(id=f"{len(shots)+1:03d}",startSec=F(a),endSec=F(b),kind=kind,src=k.pop('src',''),**k)); return shots[-1]
def rec(a,b,f,ss,fx=None,hold=False,xb=None):
    s=add('clip',a,b);s['src']=f"assets/r{s['id']}.mp4"
    if fx: s['focus']=dict(x=fx[0],y=fx[1],w=fx[2],**({'hold':True} if hold else {}))
    cuts.append((s['id'],f,ss,b-a,xb or []))
def still(a,b,p): add('still',a,b,src=f'stills/{p}.png')
def bro(a,b,pid,ss):
    s=add('broll',a,b);s['src']=f"broll/b{s['id']}.mp4";cuts.append((s['id'],'pixabay_'+pid+'.mp4',ss,b-a,None))
def chart(a,b,**c): c['bg']='stills/'+c['bg']+'.png';add('chart',a,b,chart=c)
def text(a,b,t,top=120): txt.append(dict(text=t,startSec=F(a),endSec=F(b),top=top))
r=lambda t,a:round(t-a,2)
# ---- hook
rec(0,T['S02'],R9,33,(0,130,1600),True); shots[-1].update(overlay=['29 WORDS. 12 COMPANIES.'],headline=True,overlayTop=24)
m=at('S02','website')
rec(T['S02'],at('S02','so'),R9,37,(0,250,1240),True); rec(at('S02','so'),T['S03'],R9,42,(820,270,800),True)
still(T['S03'],T['S04'],'f1'); text(T['S03']+.2,T['S04']-.1,'Coming up: the 29 words')
b=at('S04','You'); rec(T['S04'],b,R8,36,(230,560,800)); rec(b,T['S05'],R8,97,(230,300,1100),True)
still(T['S05'],T['S06'],'f11'); still(T['S06'],T['S07'],'n1'); 
# ---- request
a=T['S07'];q=T['S08'];q2=T['S09']
P=lambda sc,w,n=1:r(at(sc,w,n),a)
words=[dict(t='Find ',at=P('S08','Find')),dict(t='25',at=P('S08','25'),tag='n'),dict(t=' ',at=P('S08','25')),dict(t='pressure washing companies',at=P('S08','pressure'),tag='trade'),dict(t=' in ',at=P('S08','in')),dict(t='Spokane, WA',at=P('S08','Spokane'),tag='place'),dict(t=' using Bright Data. ',at=P('S08','using')),
 dict(t='Get the ',at=P('S09','Get')),dict(t='name, phone, website, rating and review count',at=P('S09','name'),tag='det'),dict(t='. ',at=P('S09','count')),dict(t='Then show me who has fewer than 100 reviews.',at=P('S09','Then'),tag='q')]
chart(a,T['S11'],type='request',bg='f8',title='The request',words=words,badge=[dict(text='COPY IT FROM THE DESCRIPTION',**{'from':P('S10','description')-.2,'to':r(T['S11'],a)})])
still(T['S11'],T['S12'],'f2')
full=[dict(w,at=-3) for w in words]
a=T['S12'];chart(a,T['S13'],type='request',bg='f8',title='The request',words=full,lit=[{'tag':'det','from':.5,'to':r(T['S13'],a)}])
still(T['S13'],T['S14'],'f3')
a=T['S14'];chart(a,T['S15'],type='request',bg='f8',title='The request',words=full,lit=[{'tag':'q','from':.3,'to':r(T['S15'],a)}])
text(T['S11']+.3,T['S11']+3.5,'What it is: a trade and a place'); text(T['S13']+.3,T['S13']+3.5,'End on your question')
# ---- setup
a=T['S15'];chart(a,T['S16'],type='checklist',bg='f7',title='What you need',items=[dict(t='Claude Pro, for Claude in Chrome',at=.5),dict(t='Google Chrome on a computer',at=.8),dict(t='A free Bright Data account',at=1.1)])
a=T['S16'];chart(a,T['S17'],type='big',bg='f5',value='$20 a month',label='Claude Pro includes Claude in Chrome',titleAt=r(at('S16','$20'),a)-.3,source='claude.com/pricing, paid monthly, read December 23, 2026')
b=at('S17','It',2);rec(T['S17'],b,R8,24,(560,70,900));rec(b,T['S18'],R8,64,(230,380,900))
bro(T['S18'],T['S19'],'197',4); still(T['S19'],T['S20'],'f7')
rec(T['S20'],T['S21'],R4,21,(800,110,760)); rec(T['S21'],T['S22'],R4,34,(800,100,1000),True)
text(T['S20']+.4,T['S21']-.1,'5,000 free records a month. No card.',690)
text(T['S21']+.2,T['S22']-.1,'1 company = 1 record',30)
a=T['S22'];chart(a,T['S23'],type='credits',bg='f6',title='One full day of testing',bars=[dict(label='Used',value=67,display='67',color='#FF7A59',at=max(.4,r(at('S22','67'),a)-.9)),dict(label='Free every month',value=5000,display='5,000',color='#1FC8B4',at=.5)],source="My Bright Data account, December 22, 2026")
still(T['S23'],T['S24'],'f6'); still(T['S24'],T['S25'],'f11')
text(T['S24']+.3,T['S25']-.3,'Same columns = easy to sort')
# ---- run
b=at('S25','looks');rec(T['S25'],b,R8,6.5,(240,300,1200));rec(b,T['S26'],R8,14,(240,320,1000),True)
rec(T['S26'],T['S27'],R8,22,(230,310,950));
b=at('S27','and',2);rec(T['S27'],b,R8,30.4,(230,300,800));rec(b,T['S28'],R8,31.8,None)
rec(T['S28'],T['S29'],R8,35.2,(230,560,800),True); text(at('S28','limit')-.1,T['S29']-.1,'Limit: 25',40)
b=at('S29','like');rec(T['S29'],b,R8,40.5,(230,560,800),True);rec(b,T['S30'],R8,47,(230,560,800),True)
b=at('S30','Claude');c=at('S30','picked');d=at('S30','and');rec(T['S30'],b,R8,64,(230,380,900),True);rec(b,c,R8,67.5,(230,380,900),True);rec(c,d,R8,85,(230,380,900),True);rec(d,T['S31'],R8,92.5,(230,380,900),True)
rec(T['S31'],T['S32'],R8,98.5,(900,560,880))
b=at('S32','and');rec(T['S32'],b,R8,113,(640,60,880));rec(b,T['S33'],R8,118,None)
text(T['S32']+.5,b,'Cancel is right here',330)
rec(T['S33'],T['S34'],R8,130,(900,380,880)); text(at('S33','Press'),T['S34']-.1,'Press run again',40)
# ---- results
rec(T['S34'],T['S35'],R8,220.5,(900,470,880)); text(at('S34','53')-.9,T['S35']-.1,'1 min 53 sec',40)
rec(T['S35'],T['S36'],R8,228,(900,470,880),True); text(T['S35']+.3,T['S36']-.1,'Asked for 25. Got 12.',40)
b=at('S37','What');still(T['S36'],b,'n2');bro(b,T['S38'],'1992',2)
shots[-1]['kind']='broll'
text(b+.4,T['S38']-.4,'Try a nearby town, or new wording')
rec(T['S38'],T['S39'],R8,238,(900,600,700)); 
b=at('S39','Pick');rec(T['S39'],b,R9,3,(0,250,1240));rec(b,T['S40'],R9,6,(0,250,1240),True); text(T['S39']+.3,T['S40']-.1,'Who gets the first call?',690)
# ---- lawn care
b=at('S40','so');rec(T['S40'],b,R3,24,(230,380,900));rec(b,T['S41'],R3,33.5,(900,560,880),True)
a=T['S41'];chart(a,T['S42'],type='race',bg='f9',title='Two trades, one city',bars=[dict(label='Pressure washing',value=12,display='12 in 1 min 53 sec',color='#1FC8B4',at=.4),dict(label='Lawn care',value=25,display='25 in 34 sec',color='#FFC23D',at=max(.8,r(at('S41','25'),a)-.2))],source='Companies found. Real runs, December 22, 2026')
rec(T['S42'],T['S43'],R3b,57.6,(0,250,1180)); 
still(T['S43'],T['S44'],'f4');still(T['S44'],T['S46'],'n3'); text(T['S45']+.3,T['S46']-.3,'Ideas to try. Not tested yet.')
# ---- cost
still(T['S46'],T['S47'],'f5')
rec(T['S47'],T['S48'],R10,47.5,(330,220,800));rec(T['S48'],T['S49'],R10,53,(600,220,800),True);rec(T['S49'],T['S50'],R10,53.5,(860,220,800),True)

a=T['S50'];z=r(T['S51'],a);chart(a,T['S52'],type='prices',bg='f6',title='What you pay each month',bars=[dict(label='Bright Data free plan',value=0,display='$0',color='#1FC8B4',at=.2),dict(label='Claude Pro',value=20,display='$20',color='#FFC23D',at=.5),dict(label='Bright Data Scale plan',value=499,display='$499',color='#A9B6CC',at=.8)],marks=[{'i':[1,0],'from':z,'to':99}],source='claude.com/pricing and brightdata.com/pricing, read December 23, 2026')
b=at('S52','but');bro(T['S52'],b,'2340',5);bro(b,T['S53'],'2340',24)
# ---- allowed?
b=at('S53','so');bro(T['S53'],b,'380334',.5);bro(b,T['S54'],'286689',1)
a=T['S54'];chart(a,T['S55'],type='note',bg='f5',title="Read Google's Maps terms",items=[dict(t='They don\'t allow bulk downloading',at=r(at('S54','They'),a)),dict(t='Decide what you\'re comfortable with',at=r(at('S54','decide'),a))],source='Google Maps Additional Terms of Service, google.com/help/terms_maps')
a=T['S55'];chart(a,T['S56'],type='note',bg='f8',title='Keep it small',items=[dict(t='Both of my runs asked for 25',at=.6),dict(t='Not legal advice. If it matters, ask a lawyer.',at=r(at('S55',"I'm"),a))])
# ---- list
b=at('S56','I');rec(T['S56'],b,R9,2.6,None);rec(b,T['S57'],R9,5,(0,250,1240)); text(b,T['S57']-.2,'I didn\'t film the move into Sheets',690)
rec(T['S57'],T['S58'],R9,8,(560,270,800)); rec(T['S58'],T['S59'],R9,10,(700,270,600),True)
b=at('S59','then');c=at('S59','another');rec(T['S59'],b,R9,11.5,(440,270,800));rec(b,c,R9,19.2,(820,270,800),True);rec(c,T['S60'],R9,23.6,(820,270,800),True)
b=at('S60','and');rec(T['S60'],b,R9,27.8,(0,200,1560),True);rec(b,T['S61'],R9,38,(820,300,800),True)
rec(T['S61'],T['S62'],R9,40,(860,270,720))
# ---- reveal
a=T['S62'];rv=[3,7,9,17,23,35,68,77,80,97,219,382];st=['5.0','5.0','5.0','4.8','5.0','4.8','4.9','4.9','5.0','5.0','5.0','4.9']
chart(a,T['S65'],type='reviews',bg='f11',title='Google reviews, all 12 companies',bars=[dict(label=st[i]+' ★',value=x,display=str(x),color=G if i<5 else Y if i<10 else N,at=.15+.09*i) for i,x in enumerate(rv)],
 marks=[{'i':[0],'from':r(at('S62','because'),a),'to':r(T['S63'],a)},{'i':[11],'from':r(T['S63'],a),'to':r(T['S64'],a)},{'i':[0,1,2,3,4],'from':r(at('S64','Look'),a),'to':99}],source='Real list, December 22, 2026. Stars are each company\'s Google rating')
b=at('S65','You',3);m=T['S65']+3.2;bro(T['S65'],m,'46283',2.7);bro(m,b,'232538',2);bro(b,T['S66'],'42305',3)
rec(T['S66'],T['S67'],R9,46,(820,410,760))
a=T['S67'];chart(a,T['S69'],type='tally',bg='f3',title='Your call list',groups=[dict(label='Call first',n=5,color=G,at=.2),dict(label='Call next',n=5,color=Y,at=r(T['S68'],a)),dict(label='Skip for now',n=2,color=N,at=r(at('S68','2'),a)-.1)],source='Real list, December 22, 2026')
still(T['S69'],T['S70'],'f10'); text(T['S69']+.3,T['S69']+3.5,"Nobody's been called yet")
rec(T['S70'],T['S71'],R9,49,(430,270,800))
still(T['S71'],T['S73'],'f12')
text(at('S71','ratings')-.4,at('S71','mention'),'"Your rating\'s great."');text(at('S71','mention'),at('S71','ask'),'"I didn\'t see many reviews yet."');text(at('S71','ask'),T['S72']-.1,'"Is anybody helping you with that?"')
a=T['S73'];chart(a,T['S75'],type='note',bg='f7',title="Check your state's rules",items=[dict(t='Say who you are and why you\'re calling',at=r(T['S74'],a)),dict(t='Stop if they ask',at=r(at('S74','stop'),a))],source='FTC, Telemarketing Sales Rule guidance, ftc.gov')
still(T['S75'],T['S77'],'n4'); text(T['S76']+.3,T['S77']-.3,'Your rule goes in the last sentence')
# ---- recap
a=T['S77'];k=lambda s,w:r(at(s,w),a)
chart(a,T['S79'],type='checklist',bg='f2',title='The whole thing',items=[dict(t=t,at=.3+.15*i,done=d) for i,(t,d) in enumerate([('Add Claude to Chrome',k('S77','Add')+.3),('Open a free Bright Data account',k('S77','open')+.3),('Paste your request',k('S77','paste')+.3),('Watch the first run',k('S78','Watch')+.3),('Sort by reviews',k('S78','sort')+.2),('Call from the top',k('S78','calling')+.1)])])
nameblur=[[8,541,296,17],[440,541,330,17]]
b=at('S79','and');rec(T['S79'],b,R9,54,(0,330,1240),False,nameblur);rec(b,T['S80'],R9,57,(820,410,760),True); text(at('S79','window')-.3,T['S80']-.2,'1 window cleaner got mixed in',620)
b=at('S80','Your');rec(T['S80'],b,R9,58,(0,200,1560));still(b,T['S81'],'f9')
b=at('S81','but');still(T['S81'],T['S82'],'n1');still(T['S82'],T['S83'],'f1'); text(T['S82']+.3,T['S83']-.3,'What trade? What city?')
b=at('S83','You');rec(T['S83'],b,R10,47.5,(330,190,900));rec(b,T['S84'],R10,49,(330,220,800),True)
add('wan',T['S84'],DUR,src='clips/w3.mp4'); 
# avatar windows
i=0
AV=['S05','S06','S11','S13','S19','S23','S24','S36','S37','S43','S44','S45','S46','S53','S65','S69','S71','S72','S75','S76','S81','S82']
for s in AV:
    a,b=T[s],end(s)
    if av and abs(av[-1][1]-a)<.01: av[-1][1]=b
    else: av.append([a,b])
for x,y in zip(shots,shots[1:]): assert abs(x['endSec']-y['startSec'])<.001,(x['id'],y['id'],x['endSec'],y['startSec'])
bad=[(s['id'],round(s['endSec']-s['startSec'],1),s['kind']) for s in shots if s['endSec']-s['startSec']<.7]; print('short',bad)
print('long',[(s['id'],round(s['endSec']-s['startSec'],1),s['kind']) for s in shots if s['endSec']-s['startSec']>(16 if s['kind'] in('still','chart') else 7.5)])
sh=lambda k:sum(s['endSec']-s['startSec'] for s in shots if s['kind']==k)
print('dur',DUR,'shots',len(shots),{k:round(sh(k)) for k in('clip','still','chart','broll','wan')},'avatar',round(sum(b-a for a,b in av),1),len(av))
off=0;blocks=[]
for n,(a,b) in enumerate(av): blocks.append(dict(src=f'avatar/av{n+1}.webm',startSec=F(a),endSec=F(b)))
lead=max(0,DUR-F(DUR)) 
cta=[dict(text='Start free: link below',startSec=F(at('S83','link')-.2),endSec=T['S84'])]
if cta[0]['endSec']-cta[0]['startSec']<5: cta[0]['startSec']=F(max(T['S83'],T['S84']-5))
props=dict(format='16x9',fps=25,durationSec=DUR,shots=shots,captions=[{k:v for k,v in d.items() if k!='sc'} for d in disp],disclosure='Some links here are affiliate links. I may earn a commission.',disclosureWindowsSec=[[0,5],[cta[0]['startSec'],DUR]],cornerTag='Affiliate links',grade=False,avatarBlocks=blocks,narrationSrc='narration/narration.wav',screenText=txt,ctaButtons=cta)
json.dump(props,open(W+'/new/props.json','w'),indent=1,ensure_ascii=False)
json.dump(dict(T=T,av=av,DUR=DUR),open(W+'/new/time.json','w'))
print('CHAPTERS');t=0
for s in S:
    if s.get('chapter'): print(f"{int(T[s['id']]//60)}:{int(T[s['id']]%60):02d} {s['chapter']}")
if 'cut' in sys.argv:
    BL={R9:[[305,232,135,345]],R3b:[[445,232,130,560]],R8:[[1066,66,106,42]],R3:[[1066,68,108,44]],R4:[[1060,10,112,42]],R10:[[1405,66,105,44]]}
    def one(c):
        sid,f,ss,d,xb=c
        if xb is None:
            o=f'{W}/pub/broll/b{sid}.mp4';src=f'{W}/broll/{f}';vf='scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=25'
        else:
            o=f'{W}/pub/assets/r{sid}.mp4';src=f'{W}/rec/{f}';pre=''
            for k,(x,y,w,h) in enumerate(BL.get(f,[])+xb): pre+=f"split[a{k}][b{k}];[b{k}]crop={w}:{h}:{x}:{y},boxblur={min(12,h//2-1,w//2-1)}:8:{min(5,h//4-1)}:8[c{k}];[a{k}][c{k}]overlay={x}:{y},"
            vf=pre+'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x2A2D34,fps=25'
        L=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]));
        if ss+d>L: print('HOLD',sid,f,round(ss+d-L,1))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',f'{d+.2:.2f}','-i',src,'-an','-vf',vf+f',tpad=stop_mode=clone:stop_duration={max(.4,ss+d-L+.4):.2f},format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-g','25',o],check=True)
    for c in cuts: one(c)
    print('CUT',len(cuts))
