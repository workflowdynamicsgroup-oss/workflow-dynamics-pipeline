#!/usr/bin/env python3
"""GoHighLevel + Claude Short 1 redo, 1080x1920, 25 fps, drawn free in the cloud workspace.
usage: draw.py OUT.jpg t1,t2,..   (stills)   |   draw.py OUT.mp4"""
import sys,json,math,subprocess,numpy as np,cv2,cairocffi as C
W,H,FPS=1080,1920,25
D=json.load(open('voice/a.json'));SC,DUR,WORDS=D['scenes'],D['dur'],D['words'];WIN=json.load(open('win.json'))
ACC=(1.0,.83,.05);INK=(.05,.07,.11);BUB=(.10,.45,1.0);HEAD='Inter Black'
exec(open('help.py').read())
def wt(w,a=0.):
    for q in WORDS:
        if q['s']>=a-.05 and q['w'].lower().strip('".,?!').startswith(w):return q['s']
    raise SystemExit(f'no word {w}')
r25=lambda x:round(x*25)/25
T_build=wt('build',0) if False else 0
T_norm=wt('normally');T_mean=wt('meanwhile');T_mon=wt('monday');T_thu=wt('thursday');T_nob=wt('nobody')
T_board=wt('board',SC[2]);T_four=wt('four',SC[2]);T_rem=wt('reminder',SC[2]);T_3=wt('three',SC[2])
T_then=WIN[0][1];T_right=wt('right',SC[3]);T_drag=wt("didn't",SC[3])
T_card=wt('card',SC[4]);T_wait=wt('waits',SC[4]);T_task=wt('task',SC[4]);T_name=wt("customer's",SC[4])
T_pick=WIN[1][1];T_run=wt('run',SC[5]);T_pub=wt('publish',SC[5]);T_full=WIN[2][0];T_copy=wt('copy',SC[5])
T_trade=wt('trade',SC[6]);T_link=wt('full',SC[6])
# ---- pictures, slow zoom
def load(n):
    im=cv2.imread(f'pics/{n}.png');k=max(W*1.16/im.shape[1],H*1.16/im.shape[0]);return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
BG={f'f{i}':load(f'f{i}') for i in range(1,8)}
_b=BG['f6'];_h,_w=_b.shape[:2]                     # truck badge and plate softened
y0,y1,x0,x1=int(_h*.60),int(_h*.69),int(_w*.60),int(_w*.75);_b[y0:y1,x0:x1]=cv2.GaussianBlur(_b[y0:y1,x0:x1],(0,0),16)
_b=BG['f2'];_h,_w=_b.shape[:2];_y=int(_h*.70);_p=_b[_y:int(_h*.90),int(_w*.22):int(_w*.86)];_gr=cv2.cvtColor(_p,cv2.COLOR_BGR2GRAY)
_m=((cv2.GaussianBlur(_gr,(0,0),28).astype(int)-_gr)>16).astype(np.uint8)*255;_m[:int(_h*.06)]=0
_p[:]=cv2.inpaint(_p,cv2.dilate(_m,np.ones((9,9),np.uint8)),7,cv2.INPAINT_TELEA)      # scribble marks in the wood
g=np.linspace(0,1,H)[:,None]
SHADE=cv2.cvtColor(np.repeat((255*np.clip(.93-.40*np.exp(-((g-.36)/.24)**2),0,1)).astype(np.uint8),W,1),cv2.COLOR_GRAY2BGR)
SHOTS=[(0,'f1'),(1.6,'f3'),(SC[1],'f1'),(T_mean-.1,'f2'),(SC[2],'f3'),(T_four-.6,'f4'),(SC[3],'f6'),(T_then,'f4'),(SC[4],'f5'),(T_task-.35,'f1'),(SC[5],'f6'),(T_pick,'f5'),(T_full,'f6'),(SC[6],'f7')]
SHOTS=[(r25(a),b) for a,b in SHOTS]
def bg(i,u):
    im=BG[SHOTS[i][1]];h,w=im.shape[:2];z=1+.13*u if i%2==0 else 1.13-.13*u;k=max(z/1.16*1.02,W/w,H/h)
    dx=(.5+(.12 if i%3 else -.12)*(u-.5))*(W-w*k);dy=.5*(H-h*k)
    return cv2.multiply(cv2.warpAffine(im,np.float32([[k,0,dx],[0,k,dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),SHADE,scale=1/255)
# ---- real screens
RAW={'ask':cv2.imread('../rec/R31-C01.png'),'flow':cv2.imread('../rec/R33-C06.png'),'board':cv2.imread('../shots/GHL-S006-pipeline-estimate-follow-up-demo.png')}
_c={}
def shot(c,n,box,x,y,w,k=1.,r=26,edge=None):
    """a real screenshot crop, w px wide, rounded; returns the bottom y"""
    x0,y0,x1,y1=box;h=round((y1-y0)*w/(x1-x0));key=(n,tuple(round(v) for v in box),w)
    if key not in _c:
        if len(_c)>40:_c.clear()
        s=cv2.resize(RAW[n][round(y0):round(y1),round(x0):round(x1)],(w,h),interpolation=cv2.INTER_LANCZOS4)
        bl=cv2.GaussianBlur(s,(0,0),1.6);s=cv2.addWeighted(s,1.5,bl,-.5,0)
        a=np.full((h,w,4),255,np.uint8);a[:,:,:3]=s;_c[key]=(C.ImageSurface(C.FORMAT_RGB24,w,h,memoryview(bytearray(a.tobytes())),w*4),a)
    with pop(c,x+w/2,y+h/2,k):
        rr(c,x+6,y+12,w,h,r);c.set_source_rgba(0,0,0,.35);c.fill()
        c.save();rr(c,x,y,w,h,r);c.clip();c.set_source_surface(_c[key][0],x,y);c.paint();c.restore()
        if edge:rr(c,x,y,w,h,r);c.set_source_rgb(*edge);c.set_line_width(8);c.stroke()
    return y+h
def ring(c,x,y,w,h,k,r=22):
    if k<=0:return
    with pop(c,x+w/2,y+h/2,1+.25*(1-ease(k))):rr(c,x,y,w,h,r);c.set_source_rgba(*ACC,clamp(k*2));c.set_line_width(10);c.stroke()
def fit(c,s,base,mx,f=HEAD):
    font(c,f,base);z=min(base,base*mx/tw(c,s));font(c,f,z);return z
def headline(c,l1,l2,k=1.):
    for s,y,col,b in ((l1,474,ACC,100),(l2,576,(1,1,1),92)):
        fit(c,s,b,930)
        with pop(c,W/2,y-30,k):text(c,s,W/2,y,col,1,'c',16)
def title(c,s,t,t0,y=520,col=(1,1,1)):
    fit(c,s,80,920)
    with pop(c,W/2,y-26,back((t-t0)/.28)):text(c,s,W/2,y,col,1,'c',16)
def scene(c,i,t):
    t0=SC[i]
    if i==0:
        headline(c,'GOHIGHLEVEL FOLLOW-UP','1 MESSAGE',1.0 if t<.02 else 1+.06*math.exp(-t*7))
        if t<1.6:shot(c,'flow',(842,474,1118,576),90,650,900,1+.05*math.exp(-t*6));s=900/276;ring(c,90+18*s,650+15*s,240*s,71*s,(t-.5)/.2)
        else:
            shot(c,'flow',(830,474,1130,738),240,614,500,back((t-1.6)/.25));s=500/300
            ring(c,240+30*s,614+15*s,240*s,71*s,(t-1.7)/.2);ring(c,240+30*s,614+175*s,240*s,71*s,(t-2.3)/.2)
    elif i==1:
        if t<T_mean-.1:
            title(c,'LEARN ALL THIS FIRST?' if t>T_norm-.1 else 'SOUND LIKE YOU?',t,T_norm-.1 if t>T_norm-.1 else t0)
            if t>T_norm-.1:
                u=ease((t-T_norm-.6)/2.2);d=270*u;shot(c,'flow',(600,112+d,1360,480+d),90,610,900,back((t-T_norm+.1)/.3))
            else:
                k=back((t-t0-.12)/.3)
                with pop(c,W/2,800,k):
                    card(c,170,620,740,380,40);font(c,'Inter Black',58);text(c,'Quote',230,716,INK)
                    for j,q in enumerate(('Gutter cleaning','Sent Monday')):font(c,'Inter Medium',48);text(c,q,230,800+j*74,(.25,.29,.36))
                    c.set_line_width(7);c.set_source_rgb(*ACC);c.move_to(230,930);c.line_to(230+560*ease((t-t0-.4)/.8),930);c.stroke()
        else:
            title(c,'QUOTE SENT. THEN...',t,T_mean-.1);card(c,70,620,940,410,44)
            L,R=170,910;xs=[L+(R-L)*j/3 for j in range(4)]
            u=clamp((t-T_mon)/(T_thu-T_mon));c.set_line_cap(C.LINE_CAP_ROUND);c.set_line_width(22)
            c.set_source_rgb(.87,.89,.92);c.move_to(L,800);c.line_to(R,800);c.stroke()
            if u>0:c.set_source_rgb(*BUB);c.move_to(L,800);c.line_to(L+(R-L)*u,800);c.stroke()
            for j,(x,n) in enumerate(zip(xs,('MON','TUE','WED','THU'))):
                on=u>=j/3-.001 and t>T_mon-.05;hot=j==3 and on
                with pop(c,x,800,1+.35*(1-ease((t-(T_mon+(T_thu-T_mon)*j/3))/.3)) if on else 1):
                    c.new_path();c.arc(x,800,34,0,7);c.set_source_rgb(*(ACC if hot else BUB if on else (.80,.83,.87)));c.fill()
                font(c,'Inter Black',50);text(c,n,x,722,INK if on else (.55,.59,.65),1,'c')
            if t>T_mon-.05:font(c,'Inter Bold',42);text(c,'Quote sent',100,920,BUB,clamp((t-T_mon+.05)/.2))
            if t>T_nob-.15:
                font(c,'Inter Bold',42)
                with pop(c,860,905,back((t-T_nob+.15)/.3)):rr(c,690,866,290,78,39);c.set_source_rgb(*ACC);c.fill();text(c,'No call yet',835,920,INK,1,'c')
    elif i==2:
        title(c,'I JUST ASKED CLAUDE',t,t0);y=shot(c,'ask',(555,28,1180,178),50,590,980,back((t-t0-.05)/.3))
        if t>T_four-.6:shot(c,'ask',(564,82,1000,105),60,856,960,back((t-T_four+.6)/.3),14,ACC)
        if t>T_rem-.2:shot(c,'ask',(894,103,1152,126),150,944,780,back((t-T_rem+.2)/.3),14,ACC)
    elif i==3:
        if t<T_then:title(c,'LOOKS BEFORE IT BUILDS',t,t0)
        else:
            title(c,'4 STAGES, READY',t,T_then)
            shot(c,'board',(281,60,640,96),70,580,760,back((t-T_then-.05)/.3),18)
            for j,(x0,w) in enumerate(((284,254),(540,254),(796,254),(1052,254))):
                shot(c,'board',(x0,182,x0+w,234),70+(j%2)*478,690+(j//2)*134,462,back((t-T_then-.35-.28*j)/.3),18,ACC if t>T_right and t<T_drag-.1 else None)
            if t>T_drag-.1:
                s='0 BOXES DRAGGED';font(c,HEAD,54);w=tw(c,s)+80
                with pop(c,W/2,1000,back((t-T_drag+.1)/.3)):rr(c,(W-w)/2,958,w,92,46);c.set_source_rgb(*ACC);c.fill();text(c,s,W/2,1023,INK,1,'c')
    elif i==4:
        title(c,'HOW IT RUNS',t,t0)
        rows=((T_card,'1','Card in Estimate Sent',None),(T_wait,'2','Wait 3 days','bar'),(T_task-.35,'3','Task: Follow up with Maria',None))
        for j,(a,n,s,b) in enumerate(rows):
            k=back((t-a+.12)/.3)
            if t<a-.12:continue
            y=594+j*152;now=t>=a-.12 and (j==2 or t<rows[j+1][0]-.12)
            with pop(c,W/2,y+66,k):
                card(c,70,y,940,132,34,(1,1,1));c.new_path();c.arc(142,y+66,42,0,7);c.set_source_rgb(*(ACC if now else BUB));c.fill()
                font(c,HEAD,52);text(c,n,142,y+85,INK if now else (1,1,1),1,'c');z=fit(c,s,52,760,'Inter Bold')
                text(c,s,212,y+(64 if b else 84),INK)
                if b:
                    for d in range(3):
                        u=ease((t-T_wait-.25-.42*d)/.35);rr(c,212+d*250,y+88,232,20,10);c.set_source_rgb(.87,.89,.92);c.fill()
                        if u>.05:rr(c,212+d*250,y+88,232*u,20,10);c.set_source_rgb(*BUB);c.fill()
    elif i==5:
        if t<T_pick:title(c,"NOW IT'S YOUR TURN",t,t0,500,ACC)
        elif t<T_full:
            title(c,"NOW IT'S YOUR TURN",t,-9,500,ACC)
            shot(c,'flow',(850,644,1190,734),110,570,860,back((t-T_pick)/.3));s=860/340;ring(c,110+(1098-850)*s-46,570+(718-644)*s-46,92,92,(t-T_pick-.3)/.2,46)
            for j,(a,s) in enumerate(((T_pick,'Pick who gets the task'),(T_run,'Run a test card'),(T_pub,'Publish'))):
                on=t>a+.1;y=822+j*78;k=back((t-T_pick-.1-.08*j)/.3)
                with pop(c,W/2,y+34,k):
                    card(c,110,y,860,70,24);rr(c,132,y+11,48,48,12);c.set_source_rgb(*(ACC if on else (.88,.90,.93)));c.fill()
                    if on:c.set_source_rgb(*INK);c.set_line_width(9);c.set_line_cap(C.LINE_CAP_ROUND);c.move_to(143,y+35);c.line_to(153,y+47);c.line_to(170,y+22);c.stroke()
                    font(c,'Inter Bold',44);text(c,s,206,y+50,INK)
        else:title(c,'FREE TO COPY',t,T_full,500)
    else:
        title(c,"WHAT'S YOUR TRADE?",t,t0,520,ACC)
        for j,(s,x,y) in enumerate((('Plumbing',300,660),('Lawn care',770,660),('Painting',300,780),('Cleaning',770,780))):
            font(c,'Inter Bold',52);w=400
            with pop(c,x,y,back((t-t0-.25-.14*j)/.3)):rr(c,x-w/2,y-50,w,100,50);c.set_source_rgb(1,1,1);c.fill();text(c,s,x,y+18,INK,1,'c')
        if t>T_link-.15:
            s='Full video: under my name';font(c,'Inter Black',50);w=tw(c,s)+90
            with pop(c,W/2,940,back((t-T_link+.15)/.3)):rr(c,(W-w)/2,884,w,112,56);c.set_source_rgb(*ACC);c.fill();text(c,s,W/2,958,INK,1,'c')
def panel(c,i):
    c.new_path();rr(c,-20,1166,W+40,900,56);c.set_source_rgb(*INK);c.fill();c.rectangle(60,1166,W-120,8);c.set_source_rgb(*ACC);c.fill()
    if i==0:shot(c,'ask',(440,250,1120,300),60,1290,960,1,20);shot(c,'ask',(663,274,972,298),60,1390,960,1,16,ACC)
    elif i==1:shot(c,'flow',(850,484,1112,726),260,1290,560,1,24)
    else:shot(c,'ask',(555,28,1180,178),40,1290,1000,1,24)
# ---- captions
G=[];_u=[]
for i,w in enumerate(WORDS):
    _u.append(i)
    if len(_u)==3 or w['w'][-1] in '.?!,' or i+1==len(WORDS) or any(abs(WORDS[i+1]['s']-.06-s)<.05 for s in SC):G.append(_u);_u=[]
def captions(c,t):
    g=None
    for q in G:
        if WORDS[q[0]]['s']-.04<=t:g=q
    if g is None or t>WORDS[g[-1]]['e']+.7:return
    ws=[WORDS[i]['w'].upper().rstrip('.,') for i in g];s=' '.join(ws)
    font(c,'Inter Black',60);sp=20;tot=lambda:sum(tw(c,x) for x in ws)+sp*(len(ws)-1);font(c,'Inter Black',60*min(1,800/tot()));T=tot();x=(W-T)/2;y=1126
    rr(c,x-30,y-66,T+60,92,24);c.set_source_rgba(.03,.05,.09,.93);c.fill()
    for i,q in zip(g,ws):
        on=WORDS[i]['s']-.04<=t and (i==g[-1] or t<WORDS[i+1]['s']-.04);text(c,q,x,y,ACC if on else (1,1,1));x+=tw(c,q)+sp
def legal(c,t):
    full=t<5 or t>=min(SC[6],DUR-5)
    s='Some links here are affiliate links. I may earn a commission.' if full else 'Affiliate links'
    font(c,'Inter Medium',30);w=tw(c,s)+36;x=(W-w)/2 if full else 1000-w
    rr(c,x,1184,w,50,14);c.set_source_rgba(.03,.05,.09,.8 if full else .5);c.fill();text(c,s,x+18,1219,(1,1,1),1 if full else .75)
AV=None
def avatar(f,t):
    global AV
    n=0
    for j,(a,b) in enumerate(WIN):
        m=round((b-a)*25)
        if a-1e-6<=t<b-1e-6:
            if AV is None:
                try:
                    v=[cv2.VideoCapture('av/a.mp4'),cv2.VideoCapture('av/a_alpha.mp4')];AV=[]
                    while 1:
                        o,p=v[0].read();o2,q=v[1].read()
                        if not(o and o2):break
                        AV.append((p,q))
                except Exception:AV=[]
            if AV:
                p,q=AV[min(n+round((t-a)*25),len(AV)-1)];w,h=900,675;x0=90;y0=548+int((1-ease((t-a)/.28))*200)
                p=cv2.resize(p,(w,h),interpolation=cv2.INTER_CUBIC);q=cv2.resize(q,(w,h));R=f[y0:y0+h,x0:x0+w]
                R[:]=cv2.add(cv2.multiply(p,q,scale=1/255),cv2.multiply(R,255-q,scale=1/255))
            return j
        n+=m
def render(t):
    i=max(k for k,s in enumerate(SC) if s<=t+1e-6);q=max(k for k,s in enumerate(SHOTS) if s[0]<=t+1e-6);end=SHOTS[q+1][0] if q+1<len(SHOTS) else DUR
    f=bg(q,clamp((t-SHOTS[q][0])/(end-SHOTS[q][0])));j=avatar(f,t)
    b=np.empty((H,W,4),np.uint8);b[:,:,:3]=f;b[:,:,3]=255;sf=C.ImageSurface(C.FORMAT_RGB24,W,H,memoryview(b.reshape(-1)),W*4);c=C.Context(sf)
    if j is not None:panel(c,j)
    scene(c,i,t);captions(c,t);legal(c,t);sf.flush();f=b[:,:,:3];d=t-SHOTS[q][0]
    if q and d<.16:
        k=1+.08*(1-d/.16);f=cv2.warpAffine(f,np.float32([[k,0,W/2*(1-k)],[0,k,800*(1-k)]]),(W,H))
    return f
if __name__=='__main__':
    if len(sys.argv)>2:
        ims=[cv2.resize(render(float(x)),(400,711),interpolation=cv2.INTER_AREA) for x in sys.argv[2].split(',')]
        while len(ims)%5:ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[k:k+5]) for k in range(0,len(ims),5)]),[1,88]);sys.exit()
    n=round(DUR*FPS);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-i','voice/a_mix.wav','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-shortest',sys.argv[1]],stdin=subprocess.PIPE)
    for k in range(n):p.stdin.write(cv2.cvtColor(np.ascontiguousarray(render(k/25)),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close();print('FRAMES',n,'rc',p.wait())
