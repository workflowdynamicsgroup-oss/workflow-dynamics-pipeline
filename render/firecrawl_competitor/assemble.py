"""Firecrawl competitor tutorial: every shot, chart, crop and the props. Usage: assemble.py [cut [shot ids]]. Run timing.py first.
Each recording view names the part of the screen to show (x, y, w, h in the recording's own pixels). It is scaled to fit the
clear area between the top label and the captions; outside the recording the frame is filled with the page's own colour."""
import json,subprocess,sys,os,re
from PIL import Image
import io
W='/home/claude/work';K='/home/claude/fc/new/claude-competitor-analysis-firecrawl-2027'
src=json.load(open(K+'-source.json'));S=src['scenes'];SH=src['shots'];ids=[s['id'] for s in S];tm=json.load(open(W+'/new/time.json'));T=tm['T'];DUR=tm['DUR'];disp=tm['disp'];av=tm['av']
F=lambda x:round(round(x*25)/25,3);nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],stdin=subprocess.DEVNULL))
end=lambda k:T[ids[ids.index(k)+1]] if k!=ids[-1] else DUR
def at(sc,word,n=1):
    c=[d for d in disp if d['sc']==sc and nm(word)==nm(d['word'])];assert len(c)>=n,(sc,word);return F(c[n-1]['startMs']/1000)
B1=(470,960,980,90);B2=(460,890,1000,145)
# id: (rect, largest zoom, limit box or None)
V={'1a':((25,78,805,310),2.3,(0,78,830,568)),'2a':((25,78,805,490),2.3,(0,78,830,568)),'2b':((25,330,805,240),2.3,(0,78,830,568)),
'3a':((480,255,960,200),1.9,(0,240,1920,1080)),'3b':((480,425,960,540),1.45,(0,240,1920,1080)),'16a':((480,20,960,170),1.4,None),'16b':((460,950,1000,100),1.85,None),
'17a':(B1,1.4,None),'17b':(B1,1.95,None),'18a':(B2,1.4,None),'18b':(B2,1.95,None),'19a':(B2,1.3,None),'19b':(B2,1.9,None),
'20a':((480,10,960,210),1.5,None),'20b':((480,230,960,560),1.4,None),'21a':((480,215,960,640),1.3,None),'21b':((480,290,640,400),1.95,None),
'22a':((0,60,1920,960),1,None),'22b':((960,640,900,400),1.9,(966,60,1916,1020)),'23a':(B1,1.4,None),'23b':((480,20,960,230),1.95,None),'24a':(B1,1.6,None),'24b':((480,150,960,545),1.45,None),
'25a':((230,815,1460,220),1.05,None),'25b':((230,815,1460,220),1.26,None),'27a':(B1,1.4,None),'27b':(B2,1.9,None),
'28a':((110,440,1700,520),1.1,None),'28b':((0,380,1900,680),1.05,None),'28c':((280,380,1330,680),1.15,None),'29a':(B2,1.4,None),'29b':((480,230,960,520),1.45,None),
'30a':((480,10,960,560),1.4,None),'30b':(B2,1.9,None),'32a':((480,255,960,200),2.0,(0,240,1920,1080)),'33a':((480,425,960,540),1.45,(0,240,1920,1080)),'33b':((480,85,960,400),1.9,(0,0,1920,705)),
'38a':(B1,1.4,None),'38b':(B1,1.9,None),'39a':(B2,1.5,None),'39b':(B2,1.95,None),'40a':(B2,1.5,None),'40b':(B2,1.95,None),'41a':(B2,1.5,None),'41b':((480,15,960,180),1.9,None),
'43a':((480,15,960,180),1.5,None),'43b':((480,15,960,180),1.95,None),'44a':((480,300,960,640),1.25,None),'44b':((480,480,960,340),1.95,(0,0,1920,850)),
'45a':((460,930,1000,120),1.4,None),'45b':((480,150,960,330),1.95,None),'46a':((480,15,960,170),1.5,(0,0,1920,190)),'46b':((480,120,960,65),2.0,(0,0,1920,190)),
'47a':(B2,1.5,None),'47b':((480,130,960,280),1.9,None),'51a':((80,60,1250,600),1.3,None),'51b':((100,380,1290,260),1.45,None),'52a':((100,250,1290,500),1.2,None),'52b':((110,455,1290,90),1.45,None),
'61a':((500,90,900,470),1.65,None),'61b':((500,410,900,190),2.05,None),'62a':((270,130,1380,760),1.0,(0,0,1920,1030)),'62b':((760,130,900,420),1.9,(0,0,1920,1030)),
'69a':(B2,1.4,(0,908,1920,1080)),'69b':(B2,1.95,(0,908,1920,1080)),'70a':(B2,1.7,(0,908,1920,1080)),'71a':((0,370,1480,520),1.25,None),'71b':((290,130,1330,760),1.0,None),'72a':(B2,1.5,(0,908,1920,1080)),'72b':(B2,1.95,(0,908,1920,1080)),
'73a':((480,770,960,170),1.95,None),'73b':((50,440,1090,170),1.75,(0,0,1920,618)),'74a':((480,240,960,690),1.15,None),'74b':((480,240,960,500),1.6,None),
'81a':((560,700,780,140),1.9,None),'81b':((0,20,1720,700),1.1,None),'82a':((40,130,1180,640),1.25,None),'82b':((50,130,1100,500),1.55,None),'85a':((70,740,740,110),2.0,None),'85b':((70,20,740,260),2.1,None)}
SPLIT={'2b':at('S02','plans'),'7b':at('S07','and'),'22b':at('S22','find'),'61b':at('S61','since'),'73b':at('S73','to'),'90b':F((T['S90']+T['S91'])/2),
'71b':at('S71','AWeber')-.3}
STOCK={'4a':(215751,1),'5a':(232538,1),'6a':(380334,0),'13a':(107425,1),'14a':(27091,1),'15a':(152728,1),'26a':(27092,0),'31a':(87975,0),'48a':(137250,0),'49a':(5074,0),'50a':(141482,1),'53a':(43559,1),'54a':(14900,2),'55a':(217083,3),'80a':(5393,1),'83a':(3145,2),'84a':(273922,1),'88a':(286689,0),'88xa':(1656,1)}
BRIGHT={'4a':',eq=gamma=1.3','6a':',eq=gamma=1.2','54a':',eq=gamma=1.7:contrast=1.05','83a':',eq=gamma=1.35','88a':',eq=gamma=1.15','15a':',eq=gamma=1.15','31a':',eq=gamma=1.15','53a':',eq=gamma=1.15'}
SH=[h for h in SH if h['id'] not in('89b','91b')]  # one generated clip runs through each of those scenes
IN={'38a':3.2,'38b':6.3,'81a':3}
have=[];[have.append(h['scene']) for h in SH if h['scene'] not in have];A=[]
for i,k in enumerate(have):
    a=T[k];b=T[have[i+1]] if i+1<len(have) else DUR;q=[h for h in SH if h['scene']==k]
    for j,h in enumerate(q):A.append(0 if not A else F(a) if j==0 else F(SPLIT.get(h['id'],a+(b-a)*j/len(q))))
A.append(DUR)
G,Y,O,C,BL='#35D07F','#FFC23D','#FF7A59','#1FC8B4','#8FB4FF'
SRC3='systeme.io/pricing, mailerlite.com/pricing, aweber.com/pricing.htm, read Dec 30, 2026'
def chart(sid,a,b):
    r=lambda t:round(t-a,2);x=next(h for h in SH if h['id']==sid)['spec'];src_=x[3] if x[0]=='STAT' else None
    bar=lambda l,v,d,c,t:dict(label=l,value=v,display=d,color=c,at=r(t))
    if sid=='10a':c=dict(type='checklist',title='Firecrawl Free plan',items=[dict(t='1,000 credits a month',at=.3,done=r(at('S10','1000'))),dict(t='1 credit for each plain page',at=r(T['S11']-.3),done=r(at('S11','one'))),dict(t='No card needed',at=r(T['S12']-.2),done=r(at('S12','card')))],source=src_)
    elif sid=='34a':c=dict(type='prices',max=21,title='First paid plan, paid monthly',bars=[bar('Systeme.io',17,'$17',O,at('S34','17')-.4),bar('MailerLite',12,'$12',G,at('S35','12')-.4),bar('AWeber',15,'$15',BL,at('S36','15')-.4)],marks=[{'i':[0],'from':r(at('S37','Systemeios')),'to':r(b)}],source=src_)
    elif sid=='56a':c=dict(type='checklist',title='Firecrawl Hobby, the first paid plan',items=[dict(t='$19 a month',at=.4,done=r(at('S56','19'))),dict(t='15,000 credits a month',at=r(T['S57']-.2),done=r(at('S57','15000'))),dict(t="Unused credits don't carry over",at=r(T['S58']-.1))],source=src_)
    elif sid=='59a':c=dict(type='race',max=5,title='Firecrawl on G2, out of 5',bars=[bar('2,290 reviews',4.7,'4.7',C,at('S59','47')-.5)],source=src_+'. Top complaint: credits run out quickly')
    elif sid=='65a':c=dict(type='race',size=1,title='Contacts covered at that price',bars=[bar('MailerLite, $12',500,'500',G,at('S65','500')-.7),bar('AWeber, $15',500,'500',BL,at('S66','500')-.7),bar('Systeme.io, $17',5000,'5,000',O,at('S67','5000')-.9)],source=src_)
    elif sid=='75a':c=dict(type='prices',max=74,title='Same list size: 5,000 contacts, paid monthly',bars=[bar('Systeme.io',17,'$17',O,at('S75','17')-.4),bar('MailerLite',49,'$49',G,at('S76','49')-.4),bar('AWeber',60,'$60',BL,at('S77','60')-.4)],marks=[{'i':[0],'from':r(at('S78','costs')),'to':r(T['S79'])},{'i':[1,2],'from':r(T['S79']+.4),'to':r(b)}],source=src_)
    elif sid=='86a':c=dict(type='checklist',title='Your request needs 4 things',items=[dict(t='Say "use Firecrawl"',at=.5,done=r(at('S86','Firecrawl'))),dict(t='Name the columns',at=.8,done=r(at('S86','columns'))),dict(t='Set a page limit',at=1.1,done=r(at('S86','limit'))),dict(t='Give it one size to price',at=1.4,done=r(at('S86','price')))])
    if sid in('10a','75a'):c['srcLeft']=330
    c['bg']=f"stills/{x[4] if x[0]=='STAT' else x[1]}.png";return c
shots=[];cuts=[]
for i,h in enumerate(SH):
    a,b=A[i],A[i+1];sid=h['id'];t=h['tag'];o=dict(id=sid,startSec=a,endSec=b,src='')
    if t=='ASSET-CLIP':o.update(kind='clip',src=f'assets/r{sid}.mp4');cuts.append(('rec',sid,h['spec'][1]+'.mp4',IN.get(sid,h['src_in']),b-a))
    elif t=='ASSET-BRAND':o.update(kind='still',src=f'assets/r{sid}.png')
    elif t=='ASSET-SHOT':o.update(kind='still',src=f'assets/r{sid}.png')
    elif t=='STAT' or sid=='86a':o.update(kind='chart',chart=chart(sid,a,b))
    elif t=='GEN-STILL':o.update(kind='still',src=f"stills/{h['spec'][1]}.png")
    elif t=='GEN-VIDEO':o.update(kind='wan',src=f'clips/{sid}.mp4');cuts.append(('ltx',sid,h['spec'][1],0,b-a))
    else:o.update(kind='broll',src=f'broll/b{sid}.mp4');cuts.append(('broll',sid,*STOCK[sid],b-a))
    shots.append(o)
shots[0].update(overlay=['3 COMPETITORS. 1 MESSAGE.'],headline=True,overlayTop=30)
kind=lambda t:next(s for s in shots if s['startSec']-.001<=t<s['endSec']-.001)
NOLABEL={'S10','S11','S12','S34','S35','S36','S56','S57','S59','S65','S66','S67','S75','S76','S77','S86'};txt=[]
for s in S[1:]:
    k=kind(T[s['id']])['kind']
    if s['id'] in NOLABEL:continue
    txt.append(dict(text=s['on'].split('|')[0].strip(),startSec=F(T[s['id']]+.08),endSec=F((next(h['startSec'] for h in shots if h['id']=='22b') if s['id']=='S22' else end(s['id']))-.04),top=22 if s['id'] in('S04','S88') else {'chart':4,'clip':30}.get(k,120)))
txt=[t for t in txt if t['text'] not in('USE MY LINK FIRST',)]
a=at('S61','since');b=T['S62'];txt=[t for t in txt if not t['text'].startswith('JSON')]+[dict(text='JSON = 5 CREDITS A PAGE',startSec=F(T['S61']+.08),endSec=F(a-.04),top=30),dict(text='1 + 4 = 5 CREDITS A PAGE',startSec=F(a),endSec=F(b-.04),top=30)]
for x,y in zip(shots,shots[1:]):assert abs(x['endSec']-y['startSec'])<.001,(x['id'],y['id'])
for s in shots:
    d=s['endSec']-s['startSec']
    if d<1.2 or d>(16.5 if s['kind'] in('still','chart') else 10 if s['kind']=='broll' else 6 if s['kind']=='wan' else 5):print('LEN',s['id'],s['kind'],round(d,1))
    if s['kind']=='clip' and any(p<s['endSec']-.01 and q>s['startSec']+.01 for p,q in av):print('AVATAR OVER RECORDING',s['id'])
c0=T['S89']
props=dict(format='16x9',fps=25,durationSec=DUR,shots=shots,captions=[{k:v for k,v in d.items() if k!='sc'} for d in disp],disclosure='Some links here are affiliate links. I may earn a commission.',disclosureWindowsSec=[[0,5],[c0,F(c0+5)],[F(DUR-5),DUR]],cornerTag='Affiliate links',grade=False,
 avatarBlocks=[dict(src=f'avatar/av{n+1}.webm',startSec=F(p),endSec=F(q)) for n,(p,q) in enumerate(av)],narrationSrc='narration/narration.wav',screenText=txt,ctaButtons=[dict(text='Use my link first',startSec=c0,endSec=F(c0+5))])
json.dump(props,open(W+'/new/props.json','w'),indent=1,ensure_ascii=False)
ch=[(T[s['id']],s['ch']) for s in S if s.get('ch')];open(W+'/new/chapters.txt','w').write("\n".join(f"{int(p//60)}:{int(p%60):02d} {c}" for p,c in ch));print(open(W+'/new/chapters.txt').read())
print('dur',DUR,'shots',len(shots),'avatar',round(sum(q-p for p,q in av),1))
enc=['-c:v','libx264','-preset','veryfast','-crf','14','-g','25','-pix_fmt','yuv420p']
def rec(sid,name,ss,d):
    f=f'{W}/rec/{name}';(x,y,w,h),cap,lim=V[sid];l,t,r,bm=lim or (0,0,1920,1080)
    top=215 if sid=='1a' else 135;area=500 if sid=='1a' else 760
    z=min(cap,1840/w,area/h);WW=1920/z;HH=1080/z;X=x+w/2-WW/2;Y=y-top/z-(area/z-h)/2
    if not lim and z>=1 and WW<=1920:X=min(max(X,0),1920-WW)
    # part of the frame that is inside the recording
    x0,y0,x1,y1=max(l,X),max(t,Y),min(r,X+WW),min(bm,Y+HH);e=lambda v:int(v)//2*2
    x0,y0=e(x0),e(y0);cw,chh=e(x1-x0),e(y1-y0)
    fr=Image.open(io.BytesIO(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',f,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True,stdin=subprocess.DEVNULL).stdout)).convert('RGB')
    q=fr.crop((x0,y0,x0+cw,y0+chh));cs=q.getcolors(1<<24);col='%02x%02x%02x'%(fr.getpixel((1880,700)) if sid in('3a','32a','69a','69b','70a','72a','72b') else max(cs)[1])
    ow,oh=e(cw*z),e(chh*z);px,py=e(max(0,(x0-X)*z)),e(max(0,(y0-Y)*z));ow=min(ow,1920-px);oh=min(oh,1080-py)
    L=P(f)-ss-.04;use=min(L,d);rate=max(.85,use/d) if use<d else 1
    if use/rate<d-.05:print('HOLD',sid,round(d-use/rate,1))
    return f,f'crop={cw}:{chh}:{x0}:{y0},scale={ow}:{oh}:flags=lanczos,pad=1920:1080:{px}:{py}:0x{col},setpts=(PTS-STARTPTS)/{rate:.4f}',min(L,d*rate+.3)
if 'cut' in sys.argv:
    only=sys.argv[sys.argv.index('cut')+1:]
    for c in cuts:
        if only and c[1] not in only:continue
        sid,d=c[1],c[-1]
        if c[0]=='rec':f,fil,take=rec(sid,c[2],c[3],d);ss=c[3];o=f'{W}/pub/assets/r{sid}.mp4'
        else:
            f=f'{W}/ltx/{c[2]}.mp4' if c[0]=='ltx' else f'{W}/broll/pixabay_{c[2]}.mp4';ss=c[3];o=f'{W}/pub/clips/{sid}.mp4' if c[0]=='ltx' else f'{W}/pub/broll/b{sid}.mp4'
            if not os.path.exists(f):print('WAIT',sid);continue
            L=P(f)-ss-.05;rate=min(1,max(.85,L/d));take=min(L,d*rate+.3);fil=f'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setpts=(PTS-STARTPTS)/{rate:.4f}'+BRIGHT.get(sid,'')
            if L/rate<d-.05:print('HOLD',sid,round(d-L/rate,1))
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',f'{take:.3f}','-i',f,'-an','-vf',fil+f',fps=25,tpad=stop_mode=clone:stop_duration={d+1:.2f},setsar=1,format=yuv420p','-t',f'{d+.3:.3f}',*enc,o],check=True,stdin=subprocess.DEVNULL)
    print('CUT',len(cuts))
