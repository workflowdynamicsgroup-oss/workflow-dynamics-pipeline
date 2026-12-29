"""Perspective quiz funnel tutorial: voice timing, captions, every shot, props. Usage: assemble.py [cut [shot ids]]"""
import json,re,difflib,subprocess,sys,os
W='/home/claude/work';V=W+'/voice';K='/home/claude/pkg/how-to-build-a-quiz-funnel-perspective-2027'
S=json.load(open(K+'-source.json'))['scenes'];ids=[s['id'] for s in S]
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],stdin=subprocess.DEVNULL))
dur=P(V+'/dry.wav');F=lambda x:round(round(x*25)/25,3)
nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
toks=[];own=[]
for i,s in enumerate(S):
    for w in re.split(r'[\s-]+',s['say']):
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
DUR=F(max(dur+1.2,T['S104']+6.0));end=lambda i:T[ids[ids.index(i)+1]] if i!=ids[-1] else DUR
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
# --- recordings: (first second, seconds of footage to use, tight box x,y,w, hold). Boxes are in the recording's own pixels.
B0=(420,110,1080)
REC={'1a':(20.2,1.75,(623,290,1100),0),'2a':(2,7,(110,150,1240),0),'3a':(10.6,5.8,(1210,540,640),0),'10a':(2,5,(450,110,1010),0),'11a':(0,5,(700,66,1200),1),
'12a':(2,6,(540,120,1250),1),'13a':(2.5,4.4,(250,106,1380),1),'14a':(1,8,(230,106,1450),1),'15a':(9,4.9,(230,106,1450),1),'16a':(1,5,(560,190,800),0),'17a':(6,7.9,(560,190,800),1),
'21a':(0,2,(620,250,680),1),'23a':(4,10,(600,345,800),1),'24a':(16.3,2,(640,230,800),1),'25a':(.6,2.4,(10,330,900),0),'26a':(2,2.5,(10,370,760),1),'26b':(4.5,2.5,(10,385,640),1),
'28a':(9.3,3.6,(10,385,680),1),'29a':(2.8,7,(10,470,680),1),'30a':(12,7,(10,470,680),1),'31a':(5,3,(820,330,700),0),'32a':(0,6,(820,330,700),1),'33a':(7.8,8,(540,120,1250),1),
'34a':(8,9,(10,106,1400),1),'35a':(0,2.9,(780,330,800),0),'36a':(3,5.9,(780,330,800),1),'37a':(.5,17.5,(440,130,1200),1),'39a':(2,14.9,(470,310,1340),1),
'46a':(3.5,4,(640,150,1060),0),'47a':(1,7,(10,370,700),0),'48a':(0,9,(560,330,1240),1),'49a':(15.5,3.4,(693,320,960),0),'50a':(6.5,10,(640,150,1080),1),
'53a':(1,9,B0,1),'54a':(10.5,6.4,B0,1),'55a':(14,2.9,(620,400,760),0),'56a':(0,2.2,(330,106,1250),1),'57a':(4,8,(110,150,1240),1),'58a':(2.5,7.5,(520,180,1200),1),'59a':(8,7.9,(1210,540,640),0),
'61a':(0,6,(600,230,760),0),'62a':(6,5,(640,250,660),1),'62b':(11,4.9,(640,290,640),1),'63a':(9,8.9,(10,200,900),0),'64a':(1,8,(10,330,800),0),'65a':(22,6,(700,150,960),1),
'66a':(0,4,(10,130,1180),1),'67a':(5.2,4,(700,240,1100),0),'67b':(4.6,4.4,(10,130,1100),1),'68a':(1.95,.5,(280,106,1350),1),'69a':(5,4,(320,312,640),1),'71a':(6,3.4,(320,485,900),1),
'76a':(13.7,1.9,(860,330,600),1),'77a':(13.7,3.2,(670,30,1000),1),'78a':(2,5.5,(10,400,700),0),'80a':(1.2,2.4,(280,400,1340),1),'84a':(4,6.9,(280,74,1340),1),'85a':(2.4,4.6,(290,330,1180),1),
'86a':(7,4,(290,470,1010),1),'93a':(3,6,(560,400,800),0),'98a':(3,5,(10,130,900),0),'99a':(13.7,2.3,(670,30,1000),1),'101a':(3.4,4.6,(693,320,960),0),'103a':(2,6,(280,90,1340),1)}
WIDE={'59a':(10,106,1900),'3a':(10,106,1900),'67a':(10,130,1890),'98a':(10,106,1460)}
exec(open(W+'/new/stock.py').read()) if os.path.exists(W+'/new/stock.py') else None
STOCK=globals().get('STOCK',{});BRIGHT=globals().get('BRIGHT',{})  # a small lift for darker stock
def box(name,tight,hold,sid):
    H=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=height','-of','csv=p=0',f'{W}/rec/{name}'],stdin=subprocess.DEVNULL).decode().strip().strip(','))
    top=62 if re.search('R04b|R06|R12',name) else 106;bot=878 if re.search('R11-c3|R01-c1',name) else H-12
    if hold:return top,bot,tight,None
    x,y,w=tight
    if sid in WIDE:X,Y,WW=WIDE[sid]
    else:
        WW=1450;hh=WW*9/16;h=w*9/16
        X=min(max(x+w/2-WW/2,10),1910-WW);Y=min(max(min(max(y+h/2-hh/2,top),max(top,bot-hh)),y+h-hh),y)
    z=1920/WW;return top,bot,(round(X),round(Y),WW),dict(x=round((x-X)*z),y=round((y-Y)*z),w=round(w*z))
# --- shot starts
word={'26b':T['S27'],'62b':at('S62','We'),'67b':at('S67','so'),'104b':F(T['S104']+(DUR-T['S104'])/2)}
sh=[(x,s['id']) for s in S for x in s['shots']];A=[word.get(x['id'],T[sc]) for x,sc in sh]+[DUR]
G,Y,N,O,C='#35D07F','#FFC23D','#A9B6CC','#FF7A59','#1FC8B4'
label={x['id']:x for x,_ in sh}
def req(txt,a,tags,b,src,size):
    """The whole request, word for word, typed fast, then parts light up with the voice."""
    parts=[];p=0
    for tg,phrase in tags:
        i=txt.index(phrase,p);
        if i>p:parts.append((txt[p:i],None))
        parts.append((phrase,tg));p=i+len(phrase)
    if p<len(txt):parts.append((txt[p:],None))
    t=.2;out=[]
    for q,tg in parts:
        d=dict(t=q,at=round(t,2));
        if tg:d['tag']=tg
        out.append(d);t+=max(.12,len(q)*.028)*.4
    assert ''.join(o['t'] for o in out)==txt
    return dict(type='request',words=out,size=size)
def chart(sid,a,b):
    x=label[sid];r=lambda t:round(t-a,2);bg=f"stills/{x['backdrop']}.png"
    if sid=='18a':
        c=req(x['label'],a,[('goal','main goal'),('days','how many days a week they can train'),('back','what has held them back'),('form','name and email')],b,x['source'],54)
        g,d,k,f=at('S18','goal'),at('S18','days'),at('S18','back'),at('S19','name')
        g=max(g,a+3.6);c.update(title='Copy this request',lit=[dict(tag='goal',**{'from':r(g-.3),'to':r(max(d,g+.6)-.2)}),dict(tag='days',**{'from':r(max(d,g+.6)-.2),'to':r(max(k,g+1.6)-.6)}),dict(tag='back',**{'from':r(max(k,g+1.6)-.6),'to':r(T['S19']+.1)}),dict(tag='form',**{'from':r(f-.2),'to':r(T['S20'])})])
    elif sid=='44a':
        c=req(x['label'],a,[('q','Add one question after Training days: How long can you train each day?'),('e','add a second thank you page for people who picked 1 or 2 days')],b,x['source'],64)
        q=max(at('S45','question'),a+3);c.update(title='Copy this request',lit=[dict(tag='q',**{'from':r(q-.2),'to':r(at('S45','then'))}),dict(tag='e',**{'from':r(at('S45','then')),'to':r(min(at('S45','then')+1.5,b-2.6))})])
    elif sid=='72a':
        c=dict(type='race',title='What gets in their way?',bars=[dict(label='Not enough time',value=5,display='5 of 9',color=O,at=r(at('S72','time')-1.0)),*[dict(label=l,value=v,display=str(v),color=k,at=r(at('S72','time')+.5+.35*i)) for i,(l,v,k) in enumerate([('Plans too complicated',2,Y),('Too tired',1,C),('Losing momentum',1,'#8FB4FF')])]],source='Test answers, made up for the demo. '+x['source'])
    elif sid=='81a':
        c=dict(type='prices',title='Euros a month, before tax',bars=[dict(label=l,value=v,display=str(v),color=k,at=q) for l,v,k,q in(('Base',59,G,r(at('S81','59')-.3)),('Grow',184,Y,r(T['S82']-.6)),('Expand',369,'#8FB4FF',r(T['S82']-.3)))],marks=[{'i':[1],'from':r(T['S82']+.4),'to':r(b)}],source=x['source'])
    elif sid=='87a':
        c=dict(type='race',max=5,title='Review scores, out of 5',bars=[dict(label='G2, 164 reviews',value=4.7,display='4.7',color=C,at=r(at('S87','4.7')-.3)),dict(label='Trustpilot, 148 reviews',value=3.3,display='3.3',color=O,at=r(at('S88','3.3')-.4))],source=x['source'])
    elif sid=='95a':
        c=dict(type='checklist',title='The whole job, in order',items=[dict(t='Ask, and say what to leave out',at=.6,done=r(at('S96','out'))),dict(t='Fix the headline and picture',at=1.0,done=r(at('S97','picture'))),dict(t='Test it on a phone and as a customer',at=1.4,done=None),dict(t='Publish',at=1.8),dict(t='Sender, then publish the email',at=2.2)],source=x['source'])
        c['items'][2].pop('done')
    c['bg']=bg;return c
shots=[];cuts=[];txt=[]
for i,(x,sc) in enumerate(sh):
    a,b=A[i],A[i+1];sid=x['id'];t=x['tag'];o=dict(id=sid,startSec=a,endSec=b,src='')
    if t=='ASSET-CLIP':
        name=x['file'].split('/')[-1];ss,use,tight,hold=REC[sid];top,bot,wide,fx=box(name,tight,hold,sid)
        o.update(kind='clip',src=f'assets/r{sid}.mp4');
        if fx:o['focus']=fx
        cuts.append(('rec',sid,name,ss,use,b-a,top,bot,wide))
    elif t=='ASSET-SHOT':o.update(kind='still',src='assets/r51a.png')
    elif t=='GEN-STILL':o.update(kind='still',src=f"stills/{x['prompt_id']}.png")
    elif t=='GEN-VIDEO':
        o.update(kind='wan',src=f'clips/{sid}.mp4');cuts.append(('ltx',sid,x['prompt_id'],0 if sid!='104b' else 2.0,b-a))
    elif t=='B-ROLL':
        o.update(kind='broll',src=f'broll/b{sid}.mp4')
        if sid in STOCK:cuts.append(('broll',sid,*STOCK[sid],b-a))
    elif t=='STAT':
        o.update(kind='chart',chart=chart(sid,a,b))
    shots.append(o)
    if sid=='81a':
        m=F(T['S83']);o['endSec']=m;y=dict(o,id='81y',startSec=m,endSec=b,chart=dict(type='prices',bg=o['chart']['bg'],titleAt=0,title='Paid yearly: euros a month, before tax',bars=[dict(label=l,value=v,display=str(v),color=k,at=q) for l,v,k,q in(('Base',47,G,.1),('Grow',147,Y,.2),('Expand',297,'#8FB4FF',.3))],marks=[{'i':[0],'from':round(at('S83','Base')-m,2),'to':round(b-m,2)}],source=x['source']));shots.append(y)
shots[0].update(overlay=['QUIZ FUNNEL. 3 MINUTES.'],headline=True,overlayTop=30)
FIRST={x['scene'] for x in label.values() if x['tag']=='STAT'}
kind=lambda t:next(s for s in shots if s['startSec']-.001<=t<s['endSec']-.001)
for s in S[1:]:
    w=s['on'].split('|')[0].strip().replace(' > ',' → ').replace(' = ',' = ');k=kind(T[s['id']])['kind']
    if s['id'] in FIRST or s['id'] in('S82','S83','S88','S96','S97'):continue
    a,b=T[s['id']],end(s['id']);txt.append(dict(text=w,startSec=F(a+.08),endSec=F(b-.04),top={'chart':4,'clip':36}.get(k,36 if s['id']=='S51' else 120)))
for q in txt:
    if q['text'].startswith('SEE WHERE'):q['text']='TEST NUMBERS: '+q['text']
AV=[s['id'] for s in S if s['av']];av=[]
for s in AV:
    a,b=T[s],end(s)
    if av and abs(av[-1][1]-a)<.01:av[-1][1]=b
    else:av.append([a,b])
for x,y in zip(shots,shots[1:]):assert abs(x['endSec']-y['startSec'])<.001,(x['id'],y['id'])
for s in shots:
    d=s['endSec']-s['startSec']
    if d<1.2 or d>(17 if s['kind'] in('still','chart') else 10.4):print('LEN',s['id'],s['kind'],round(d,1))
    if s['kind']=='clip' and any(a<s['endSec']-.01 and b>s['startSec']+.01 for a,b in av):print('AVATAR OVER RECORDING',s['id'])
print('dur',DUR,'voice',dur,'shots',len(shots),'avatar',round(sum(b-a for a,b in av),1),len(av),[(round(a,2),round(b,2)) for a,b in av])
c0=T['S102'];props=dict(format='16x9',fps=25,durationSec=DUR,shots=shots,captions=[{k:v for k,v in d.items() if k!='sc'} for d in disp],disclosure='Some links here are affiliate links. I may earn a commission.',disclosureWindowsSec=[[0,5],[c0,F(c0+5)],[F(DUR-5),DUR]],cornerTag='Affiliate links',grade=False,
 avatarBlocks=[dict(src=f'avatar/av{n+1}.webm',startSec=F(a),endSec=F(b)) for n,(a,b) in enumerate(av)],narrationSrc='narration/narration.wav',screenText=txt,ctaButtons=[dict(text='Use my link first',startSec=c0,endSec=F(c0+5))])
json.dump(props,open(W+'/new/props.json','w'),indent=1,ensure_ascii=False);json.dump(dict(T=T,av=av,DUR=DUR),open(W+'/new/time.json','w'))
ch=[(T[s['id']],s['chapter']) for s in S if s['chapter']];open(W+'/new/chapters.txt','w').write("\n".join(f"{int(a//60)}:{int(a%60):02d} {c}" for a,c in ch));print(open(W+'/new/chapters.txt').read())
if 'cut' in sys.argv:
    only=sys.argv[sys.argv.index('cut')+1:]
    for c in cuts:
        if only and c[1] not in only:continue
        pre=[];enc=['-c:v','libx264','-preset','veryfast','-crf','14','-g','25','-pix_fmt','yuv420p']
        if c[0]=='rec':
            _,sid,name,ss,use,d,top,bot,(x,y,w)=c;src=f'{W}/rec/{name}';o=f'{W}/pub/assets/r{sid}.mp4';h=round(w*9/16);h-=h%2;x-=x%2;y-=y%2;w-=w%2;top+=top%2;bot-=bot%2
            use=min(use,P(src)-ss-.04);rate=min(2.6,max(.85,use/d));up=max(0,top-y);dn=max(0,y+h-bot);cy=max(y,top);ch_=min(y+h,bot)-cy
            fil=f'crop={w}:{ch_}:{x}:{cy}'+(f',pad={w}:{h}:0:{up},fillborders=top={up}:bottom={dn}:mode=smear' if up or dn else '')+(f',split[p][q];[q]crop={w}:{dn}:0:{h-dn},gblur=sigma=60:steps=3[r];[p][r]overlay=0:{h-dn}' if dn>8 else '')+f',scale=1920:1080:flags=lanczos,setpts=(PTS-STARTPTS)/{rate:.4f}'
            take=min(use,d*rate+.3)
            if use/rate<d-.05:print('HOLD',sid,round(d-use/rate,1))
        elif c[0]=='ltx':
            _,sid,p,ss,d=c;src=f'{W}/ltx/{p}.mp4';o=f'{W}/pub/clips/{sid}.mp4';L=P(src)-ss-.05;rate=min(1,max(.85,L/d));take=min(L,d*rate+.3);fil=f'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setpts=(PTS-STARTPTS)/{rate:.4f}'
            if L/rate<d-.05:print('HOLD',sid,round(d-L/rate,1))
        else:
            _,sid,f,ss,d=c;src=f'{W}/broll/pixabay_{f}.mp4';o=f'{W}/pub/broll/b{sid}.mp4';L=P(src)-ss-.05;rate=min(1,max(.85,L/d));take=min(L,d*rate+.3);fil=f'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setpts=(PTS-STARTPTS)/{rate:.4f}'+BRIGHT.get(sid,'')
            if L/rate<d-.05:print('HOLD',sid,round(d-L/rate,1))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',f'{take:.3f}','-i',src,'-an','-vf',fil+f',fps=25,tpad=stop_mode=clone:stop_duration={d+1:.2f},setsar=1,format=yuv420p','-t',f'{d+.3:.3f}',*enc,o],check=True,stdin=subprocess.DEVNULL)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{W}/rec/PF-S06_second-thank-you-page.png','-vf','crop=880:495:716:170,scale=1920:1080:flags=lanczos',f'{W}/pub/assets/r51a.png'],check=True,stdin=subprocess.DEVNULL)
    print('CUT',len(cuts))
