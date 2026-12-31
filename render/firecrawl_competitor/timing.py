"""Firecrawl competitor tutorial: scene starts, avatar windows and display words from the voiced track. Writes work/new/time.json."""
import json,re,difflib,subprocess
W='/home/claude/work';K='/home/claude/fc/new/claude-competitor-analysis-firecrawl-2027'
src=json.load(open(K+'-source.json'));S=src['scenes'];ids=[s['id'] for s in S]
P=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],stdin=subprocess.DEVNULL))
F=lambda x:round(round(x*25)/25,3);nm=lambda w:re.sub(r'[^a-z0-9]','',w.lower())
dur=P(W+'/voice/dry.wav');toks=[];own=[]
for i,s in enumerate(S):
    for w in re.split(r'[\s-]+',s['say']):
        if nm(w):toks.append(nm(w));own.append(i)
st0=dict(json.load(open('/home/claude/fc/voice/starts-v2.json')))
c2=[]
for c in json.load(open(W+'/voice/captions.json')):
    ps=[x for x in re.split(r'[\s-]+',c['word']) if nm(x)]
    for k,x in enumerate(ps):
        d=(c['endMs']-c['startMs'])/len(ps);c2.append((nm(x),c['startMs']+d*k,c['startMs']+d*(k+1)))
t0=[None]*len(toks);t1=[None]*len(toks)
# aligned scene by scene, so one misheard word never shifts another line
for i,s in enumerate(S):
    a=st0[ids[i]]*1000;b=st0[ids[i+1]]*1000 if i+1<len(S) else dur*1000
    idx=[k for k,o in enumerate(own) if o==i];C=[c for c in c2 if a-30<=(c[1]+c[2])/2<b]
    T_=[toks[k] for k in idx]
    for tag,p,q,x,y in difflib.SequenceMatcher(None,T_,[c[0] for c in C],autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(q-p):t0[idx[p+k]],t1[idx[p+k]]=C[x+k][1],C[x+k][2]
        elif tag!='insert':
            u=C[x][1] if y>x else (t1[idx[p-1]] if p else a+80);e=C[y-1][2] if y>x else (C[y][1] if y<len(C) else b-150)
            for k in range(q-p):t0[idx[p+k]]=u+(e-u)*k/(q-p);t1[idx[p+k]]=u+(e-u)*(k+1)/(q-p)
first={}
for k,o in enumerate(own):first.setdefault(o,k)
T={s['id']:0 if i==0 else F(max(st0[s['id']],t0[first[i]]/1000-.10)) for i,s in enumerate(S)}
DUR=F(max(dur+1.2,T['S91']+6.0));disp=[]
for i,s in enumerate(S):
    idx=[k for k,o in enumerate(own) if o==i];nt=[toks[k] for k in idx];dw=s['line'].split();dn=[nm(x) for x in dw];a_=[None]*len(dw);b_=[None]*len(dw)
    for tag,a,b,x,y in difflib.SequenceMatcher(None,dn,nt,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(b-a):a_[a+k],b_[a+k]=t0[idx[x+k]],t1[idx[x+k]]
        elif b>a:
            u=t0[idx[x]] if y>x else (b_[a-1] if a else t0[idx[0]]);e=t1[idx[y-1]] if y>x else u+120
            for k in range(b-a):a_[a+k]=u+(e-u)*k/(b-a);b_[a+k]=u+(e-u)*(k+1)/(b-a)
    for k,w in enumerate(dw):disp.append(dict(word=w,startMs=round(a_[k]),endMs=round(b_[k]),sc=s['id']))
for a,b in zip(disp,disp[1:]):
    if b['startMs']<a['startMs']:b['startMs']=a['startMs']+20
end=lambda k:T[ids[ids.index(k)+1]] if k!=ids[-1] else DUR
av=[]
for s in S:
    if s.get('av'):
        a,b=T[s['id']],end(s['id'])
        if av and abs(av[-1][1]-a)<.01:av[-1][1]=b
        else:av.append([a,b])
json.dump(dict(T=T,DUR=DUR,dur=dur,av=av,disp=disp),open(W+'/new/time.json','w'))
if __name__=='__main__':print(DUR,dur,'avatar',round(sum(b-a for a,b in av),1),av);print({k:T[k] for k in('S16','S63','S75','S89','S90','S91')})
