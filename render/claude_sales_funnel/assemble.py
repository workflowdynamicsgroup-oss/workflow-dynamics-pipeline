"""Claude sales funnel tutorial (first build under the 2026-12-31 long-form rules): voice timing, captions, every shot, props. Usage: assemble.py [cut [shot ids]]"""
import json,re,difflib,subprocess,sys,os
W='/home/claude/work';V=W+'/voice';K='/home/claude/rv/pkg/out/claude-sales-funnel-perspective-2027'
S=json.load(open(K+'-source.json'))['scenes'];ids=[s['id'] for s in S]
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],stdin=subprocess.DEVNULL))
dur=P(V+'/dry.wav');F=lambda x:round(round(x*25)/25,3)
nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
toks=[];own=[]
for i,s in enumerate(S):
    for w in re.split(r'[\s-]+',s['voice']):
        if nm(w):toks.append(nm(w));own.append(i)
c2=[]
for c in json.load(open(V+'/captions.json')):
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
        if tag=='delete':print('MISSING',toks[a:b],ids[own[a]])
T={};first={}
for i,o in enumerate(own):first.setdefault(o,i)
for i,s in enumerate(S):T[s['id']]=0 if i==0 else F(max(0,t0[first[i]]/1000-.10))
DUR=F(max(dur+1.2,T['S64']+6.0));end=lambda i:T[ids[ids.index(i)+1]] if i!=ids[-1] else DUR
disp=[]
for i,s in enumerate(S):
    idx=[k for k,o in enumerate(own) if o==i];nt=[toks[k] for k in idx];dw=s['line'].split();dn=[nm(x) for x in dw];st=[None]*len(dw);en=[None]*len(dw)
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
    c=[d for d in disp if d['sc']==sc and nm(word)==nm(d['word'])];assert len(c)>=n,(sc,word);return F(c[n-1]['startMs']/1000)

MSG=json.load(open(K+'-source.json'))['video']['copy_message']
# --- one entry per picture: scene, recording, first second, seconds used, box x,y,w in the recording's own pixels, focus box (same pixels) or None, start on a spoken word
R=[('S02','R18a',0,3.5,(0,0,1920),None),('S03','R18a',4.6,3.2,(0,0,1920),None),('S03','R18b',.2,3,(0,0,1920),(0,60,1150),'job'),
('S11','R16',0,6,(0,0,1920),None),('S12','R16',5,3,(0,0,1920),(560,290,800)),('S13','R16',6,5,(560,440,800),None),('S14','R16',2,5,(560,440,800),None),
('S18','R12-c1',5,7,(330,62,1260),(640,150,680)),
('S19','R08-c1',.2,6,(440,60,1060),None),('S20','R08-c1',5,2.4,(440,60,1060),None),('S21','R08-c2',0,8,(440,60,1060),(560,80,760)),
('S22','R18a',0,3.6,(0,0,1920),(180,20,1000)),('S23','R08b-c1',1,11,(560,190,1260),None),('S23b','R08b-c1',0,4,(560,190,1260),(820,436,820)),
('S25','R08-c3',2,8,(440,340,1060),None),('S25','R08-c4',16.6,.6,(560,385,800),None,'fixed'),('S26','R08-c4',10,3,(440,60,1060),None),('S27','R08-c4',14,3,(560,470,800),None,'list'),('S28','R08b-c2',1,13,(560,130,1330),None),
('S29','R17a',0,3,(0,0,1920),None),('S30','S30',0,0,(0,0,1920),(560,560,800)),('S31','R17a',3.2,12.4,(0,0,1920),(560,540,960)),('S32','R17a',15.4,2.2,(560,540,960),None),
('S33','R18a',0,4,(0,0,1920),(860,0,1000)),('S34','R17b',0,7.4,(0,0,1920),(360,90,1200)),
('S35','R18a',0,4,(0,0,1920),None),('S36','R18a',4,8.4,(0,0,1920),None),('S37','R18a',12.4,9.4,(0,0,1920),None),('S38','R18b',.3,4,(0,0,1920),(0,60,1150)),
('S41','R09-c1',.2,6,(440,60,1060),None,'different'),('S42','R09-c1',2,5.4,(560,60,800),None),('S43','R09-c3',10,2.4,(560,480,760),None),('S44','R09-c3',12,2.5,(560,480,760),None),('S45','R09-c3',14.5,2.3,(560,480,760),None),
('S46','R09-c4',4,4.8,(560,180,900),(560,257,760)),('S47','R09-c3',13,3.8,(560,420,760),None),('S48','R18a',0,4,(0,0,1920),(180,20,1000)),('S49','R09-c3',13,3.8,(560,480,760),None),
('S50','R06-c1',1,9,(300,62,1320),(640,230,700)),('S51','R06-c2',3,14.5,(10,62,1450),(10,190,880)),('S52','R06-c4',12,9,(560,62,1300),(880,330,640)),
('S53','R12-c4',.5,7,(300,40,1360),None),('S54','R12-c4',7.4,3.2,(110,95,900),None),('S55','R12-c4',7.6,3.2,(110,95,900),None),('S56','R12-c3',6,3.6,(110,430,900),None),('S57','R12-c2',5,5.8,(560,390,860),None),
('S61','R18a',4.4,17,(0,0,1920),None)]
STAT={'S04':'S10','S15':'S17','S24':'S24','S39':'S39','S40':'S40','S58':'S60','S62':'S62'} # chart: first scene, last scene
FN={f[3:].split('_')[0]:f for f in os.listdir(W+'/rec')}
O,Y,G,C,B='#FF7A59','#FFC23D','#35D07F','#1FC8B4','#8FB4FF'
BG='assets/bg.jpg'
def req(tags,a,lits,size):
    parts=[];p=0;txt=MSG.replace('\n\n',' ').replace('\n',' ')
    for tg,ph in tags:
        i=txt.index(ph,p)
        if i>p:parts.append((txt[p:i],None))
        parts.append((ph,tg));p=i+len(ph)
    if p<len(txt):parts.append((txt[p:],None))
    out=[];t=.1
    for q,tg in parts:
        d=dict(t=q,at=-20);t+=.18
        if tg:d['tag']=tg
        out.append(d)
    return dict(type='request',bg=BG,title='Copy this message',words=out,lit=lits,size=size)
def chart(sc,a,b):
    r=lambda t:round(max(.1,t-a),2)
    L=lambda tg,x,y:{'tag':tg,'from':r(x),'to':r(y)}
    TG=[('use','Use my Perspective connector to build a quote funnel. Use my saved brand "Larkfen Yard and Gutter" and name it "Larkfen Quote Funnel".'),('goal',"Goal: get homeowners to ask for a written quote."),('worry','Their main worry is surprise costs, so say they get a clear written quote before any work starts.'),('ask','Ask one question per page: 1. What do you need? Lawn care, gutter cleaning, or small repairs 2. How soon? This week, this month, or just planning 3. How big is your home? Small, medium, or large'),('form',"Then ask for first name, last name and email. On the thank you page, say we'll send the quote by email within one business day."),('dont',"Don't add dates, times, reviews, ratings, customer counts, phone numbers, prices or guarantees. Save it as a draft and don't publish it. Tell me when it's ready.")]
    if sc=='S04':return req(TG,a,[L('use',T['S05'],T['S06']),L('goal,worry',T['S06'],T['S07']),L('ask',T['S07'],T['S08']),L('form',T['S08'],T['S09']),L('dont',T['S09'],T['S10'])],37)
    if sc in('S24','S40'):return dict(req(TG,a,[{'tag':'dont' if sc=='S24' else 'form','from':.9,'to':999}],34),title='The same message')
    if sc=='S15':return dict(type='checklist',bg=BG,title='Free to start',items=[dict(t="Claude's free plan can use it",at=.5,done=r(at('S15','connector'))),dict(t='1 live page',at=r(T['S16']),done=r(at('S16','page'))),dict(t='Up to 5 leads',at=r(T['S16']+.2),done=r(at('S16','leads'))),dict(t='10 AI credits a month',at=r(T['S16']+.4),done=r(at('S16','credits'))),dict(t='Badge on the page, their web address',at=r(T['S17']),done=r(at('S17','address')))],source='perspective.co/ai-info, read Dec 31, 2026',srcLeft=330)
    if sc=='S39':return dict(type='checklist',bg=BG,title="Dana's card",items=[dict(t='What: gutter cleaning',at=.3,done=r(at('S39','needs'))),dict(t='When: this week',at=.6,done=r(at('S39','soon'))),dict(t='Home: medium',at=.9,done=r(at('S39','house')))],source='Made-up test lead')
    if sc=='S58':return dict(type='race',bg=BG,max=5,title='Review scores, out of 5',bars=[dict(label='G2, 164 reviews',value=4.7,display='4.7',color=C,at=.5),dict(label='Trustpilot, 148 reviews',value=3.3,display='3.3',color=O,at=r(T['S59']+.4))],source='G2 and Trustpilot, read Dec 31, 2026',srcLeft=330)
    if sc=='S62':return dict(type='checklist',bg=BG,title='Free plan or trial?',items=[dict(t='Trial: 14 days, any plan, no charge',at=.3,done=r(at('S62','charge'))),dict(t='Free plan: 1 page and a few leads',at=r(at('S62','If')),done=r(at('S62','free')))],source='perspective.co/ai-info, read Dec 31, 2026',srcLeft=330)
AVM={s['id']:s['avatar'] for s in S}
ev=[(0,'plain','S01',None),(T['S63'],'plain','S63',None),(T['S64'],'plain','S64',None),(T['S41'],'plain','S41',None)]
for q in R:ev.append((at(q[0],q[6]) if len(q)>6 else T[q[0]],'rec',q[0],q))
for a in STAT:ev.append((T[a],'chart',a,None))
ev.sort(key=lambda e:e[0]);shots=[];cuts=[];n={}
for i,(a,k,sc,q) in enumerate(ev):
    b=ev[i+1][0] if i+1<len(ev) else DUR
    n[sc]=n.get(sc,0)+1;sid=sc[1:].lstrip('0')+'abc'[n[sc]-1];o=dict(id=sid,startSec=a,endSec=b,src='',kind=k)
    if k=='chart':o['chart']=chart(sc,a,b)
    if k=='rec':
        o.update(kind='clip',src=f'assets/r{sid}.mp4');x,y,w=q[4];z=1920/w
        if q[5]:
            X,Y_,WW=q[5];assert X>=x and Y_>=y and X+WW<=x+w and Y_+WW*9/16<=y+w*9/16+1,(sc,q[4],q[5])
            o['focus']=dict(x=round((X-x)*z),y=round((Y_-y)*z),w=round(WW*z))
        cuts.append((sid,FN[q[1]],q[2],q[3],b-a,q[4]))
    shots.append(o)
shots[0].update(overlay=['ONE MESSAGE.','LIVE PAGE.'],headline=True)
for x,y in zip(shots,shots[1:]):assert abs(x['endSec']-y['startSec'])<.001,(x['id'],y['id'])
kd=lambda t:next(s for s in shots if s['startSec']-.001<=t<s['endSec']-.001)
SHOW={'S02':'ABOUT 3 MINUTES','S11':'STEP 1: CONNECT','S13':'PICK THIS ONE','S19':'STEP 2: SEND THE MESSAGE','S22':"YOUR CUSTOMER'S BIGGEST WORRY",'S23b':'PUT IN YOUR OWN 3 JOBS','S26':'DRAFT READY: ABOUT 3 MINUTES','S27':'5 PAGES','S29':'STEP 3: FIX AND PUBLISH','S30':'EMPTY LINK: #','S31':'PASTE YOUR PRIVACY PAGE','S34':'OFFLINE → LIVE','S35':'STEP 4: TEST IT','S38':'NEW LEAD: DANA','S50':'STEP 5: FOLLOW-UP EMAIL (OPTIONAL)','S53':'PRICES IN EUROS, BEFORE TAX','S54':'BASE: €59, 100 LEADS','S55':'GROW: €184, ADDS AI EMAILS','S56':'YEARLY: €47 AND €147 A MONTH','S57':'12-MONTH MINIMUM? ASK FIRST'}
txt=[dict(text=w,startSec=F(T[k]+.08),endSec=F(min(end(k),T[k]+6)-.04),top=TOP.get(k,30)) for TOP in[{}] for k,w in SHOW.items()]
av=[]
for s in S:
    m=AVM[s['id']];a,b=T[s['id']],end(s['id'])
    if s['id']=='S41':mid=kd(at('S41','different'))['startSec'];av+= [[a,mid,'full'],[mid,b,'corner']];continue
    if m=='off':continue
    m='fullRight' if m=='full' else m
    if av and abs(av[-1][1]-a)<.01 and av[-1][2]==m and b-av[-1][0]<150:av[-1][1]=b
    else:av.append([a,b,m])
print('dur',DUR,int(DUR//60),round(DUR%60,1),'voice',dur,'shots',len(shots),'avatar',round(sum(b-a for a,b,_ in av),1),[(round(a,2),round(b,2),m) for a,b,m in av])
c0=T['S63'];props=dict(format='16x9',fps=25,durationSec=DUR,shots=shots,captions=[{k:v for k,v in d.items() if k!='sc'} for d in disp],disclosure='Some links here are affiliate links. I may earn a commission.',disclosureWindowsSec=[[0,5],[c0,F(c0+5)],[F(DUR-5),DUR]],cornerTag='Affiliate links',grade=False,
 avatarBlocks=[dict(src=f'avatar/av{n+1}.webm',startSec=F(a),endSec=F(b),mode=m) for n,(a,b,m) in enumerate(av)],narrationSrc='narration/narration.wav',screenText=txt,ctaButtons=[dict(text='Use my link first',startSec=c0,endSec=F(c0+5))])
json.dump(props,open(W+'/new/props.json','w'),indent=1,ensure_ascii=False);json.dump(dict(T=T,av=av,DUR=DUR),open(W+'/new/time.json','w'))
ch=[(T[s['id']],s['chapter']) for s in S if s['chapter']];open(W+'/new/chapters.txt','w').write("\n".join(f"{int(a//60)}:{int(a%60):02d} {c}" for a,c in ch));print(open(W+'/new/chapters.txt').read())
if 'cut' in sys.argv:
    only=sys.argv[sys.argv.index('cut')+1:];enc=['-c:v','libx264','-preset','veryfast','-crf','14','-g','25','-pix_fmt','yuv420p']
    for sid,name,ss,use,d,(x,y,w) in cuts:
        if only and sid not in only:continue
        f=f'{W}/rec/{name}';o=f'{W}/pub/assets/r{sid}.mp4';H=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=height','-of','csv=p=0',f],stdin=subprocess.DEVNULL).decode().strip().strip(','))
        h=round(w*9/16);h-=h%2;x-=x%2;y-=y%2;w-=w%2;bot=H-(0 if H==1080 else 12);ch_=min(y+h,bot)-y;ch_-=ch_%2;dn=h-ch_
        fil=f'crop={w}:{ch_}:{x}:{y}'+(f',pad={w}:{h}:0:0,fillborders=top=0:bottom={dn}:mode=smear,split[p][q];[q]crop={w}:{dn}:0:{ch_},gblur=sigma=60:steps=3[r];[p][r]overlay=0:{ch_}' if dn>1 else '')+',scale=1920:1080:flags=lanczos'
        if name.endswith('.png'):inp=['-loop','1','-t',f'{d+.3:.3f}','-i',f]
        else:
            use=min(use,P(f)-ss-.04);rate=min(2.2,max(.85,use/d));fil+=f',setpts=(PTS-STARTPTS)/{rate:.4f}';inp=['-ss',str(ss),'-t',f'{min(use,d*rate+.3):.3f}','-i',f]
            if use/rate<d-.05:print('HOLD',sid,round(d-use/rate,1))
        subprocess.run(['ffmpeg','-v','error','-y',*inp,'-an','-vf',fil+f',fps=25,tpad=stop_mode=clone:stop_duration={d+1:.2f},setsar=1,format=yuv420p','-t',f'{d+.3:.3f}',*enc,o],check=True,stdin=subprocess.DEVNULL)
    print('CUT',len(cuts))
