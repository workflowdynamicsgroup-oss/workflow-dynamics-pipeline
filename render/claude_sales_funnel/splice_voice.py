"""Splice re-voiced lines into the narration at quiet points and move the Whisper words with them. Reads dry-orig.wav, captions-orig.json, fix/dry.wav, fix/captions.json; writes dry.wav, captions.json."""
import json,wave,sys
import numpy as np
V='/home/claude/work/voice/'
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32),w.getframerate()
A,sr=rd(V+'dry-orig.wav');B,s2=rd(V+'fix/dry.wav');assert sr==s2==24000
ca=json.load(open(V+'captions-orig.json'));cb=json.load(open(V+'fix/captions.json'))
def env(x,t,w=.04):return float(np.sqrt(np.mean(x[int((t-w/2)*sr):int((t+w/2)*sr)]**2)))/32768
def quiet(x,a,b):
    ts=np.arange(a,b,.01);e=[env(x,t) for t in ts];m=min(e);ok=[t for t,v in zip(ts,e) if v<=max(m*1.5,.0008)]
    t=ok[len(ok)//2];print('cut',round(t,2),'level',round(env(x,t),5));assert env(x,t)<.004;return t
def find(c,seq,n=1):
    for i in range(len(c)):
        if [x['word'].lower().strip('.,?') for x in c[i:i+len(seq)]]==seq:
            n-=1
            if n==0:return i
    raise SystemExit(('not found',seq))
# old-track cut points
i24=find(ca,['that','list','of','things']);p1=quiet(A,ca[i24]['startMs']/1000-.7,ca[i24]['startMs']/1000+.25)
i52=find(ca,['i','left','it','as']);p2=quiet(A,ca[i52]['startMs']/1000-.7,ca[i52]['startMs']/1000+.25)
i58=find(ca,['reviewers','give','it'])-1;i59=i58+next(k for k,x in enumerate(ca[i58:]) if x['word'].lower().startswith('trust'))
p3=quiet(A,ca[i58]['startMs']/1000-.5,ca[i58]['startMs']/1000+.35);p4=quiet(A,ca[i59]['startMs']/1000-.7,ca[i59]['startMs']/1000+.25)
g=lambda d:np.zeros(int(d*sr),np.float32)
fade=lambda x:x*np.minimum(1,np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/(.008*sr))
n1=(0.0,7.80);n2=(34.80,36.42);n3=(36.58,40.98)
lvl=lambda x:float(np.sqrt(np.mean(x[np.abs(x)>600]**2)))
k=lvl(A)/lvl(B);print('gain',round(k,3))
cut=lambda r:fade(np.clip(B[int(r[0]*sr):int(r[1]*sr)]*k,-32000,32000))
bw=lambda r,sub:[dict(w,_s=w['startMs']-r[0]*1000,_e=w['endMs']-r[0]*1000) for w in sub]
j2=find(cb,['change','the','answers'],2);j3=find(cb,["it's",'ai'],2);j4=find(cb,['reviewers','give','it'])-1;j5=find(cb,['reviewers','give','it'],2)-1
out=[];C=[];pos=0
def old(a,b,i,j):
    global pos
    x=A[int(a*sr):int(b*sr)];off=pos/sr*1000-a*1000
    for w in ca[i:j]:C.append(dict(word=w['word'],startMs=round(w['startMs']+off),endMs=round(w['endMs']+off)))
    out.append(fade(x));pos+=len(x)
def new(r,i,j,lead,tail):
    global pos
    out.append(g(lead));pos+=int(lead*sr);x=cut(r);off=pos/sr*1000
    for w in bw(r,cb[i:j]):C.append(dict(word=w['word'],startMs=round(max(0,w['_s'])+off),endMs=round(max(40,w['_e'])+off)))
    out.append(x);out.append(g(tail));pos+=len(x)+int(tail*sr)
old(0,p1,0,i24);new(n1,0,j2,.15,.12);old(p1,p2,i24,i52);new(n2,j3,j4,.12,.15);old(p2,p3,i52,i58);new(n3,j4,j5,.1,.1);old(p4,len(A)/sr,i59,len(ca))
x=np.concatenate(out);w=wave.open(V+'dry.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(np.clip(x,-32767,32767).astype('<i2').tobytes());w.close()
for a,b in zip(C,C[1:]):
    if b['startMs']<a['startMs']:print('ORDER',a,b);b['startMs']=a['startMs']+20
    a['endMs']=min(a['endMs'],max(b['startMs'],a['startMs']+20))
json.dump(C,open(V+'captions.json','w'));print('dur',round(len(x)/sr,2),'words',len(ca),'->',len(C))
