"""Word times, scene starts and sound mix for a Short built in the cloud workspace.
usage: prep2.py NARR.txt CAPTIONS-TRIMMED.json DRY-TRIMMED.wav MUSIC.mp3 OUT_DIR   (writes OUT_DIR/a.json and a_mix.wav)
Narration: one paragraph per scene. Read the printed scene starts and any 'guessed' words, and look at them on preview frames."""
import sys,json,re,wave,difflib,subprocess,numpy as np
NARR,CAP,WAV,MUS,OUT=sys.argv[1:6]
w=wave.open(WAV);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.;D=len(x)/sr
h=int(.02*sr);db=[20*np.log10(np.sqrt((x[i:i+h]**2).mean())+1e-9) for i in range(0,len(x)-h,h)]
sil=[];a=None
for i,v in enumerate(db+[0]):
    if v<-38: a=i if a is None else a
    else:
        if a is not None and (i-a)*.02>=.2: sil.append((a*.02,i*.02))
        a=None
n=lambda s:re.sub('[^a-z0-9]','',s.lower())
paras=[p.split() for p in open(NARR).read().strip().split('\n\n')];sw=[q for p in paras for q in p]
wh=[(n(q['word']),q['startMs']/1000,q['endMs']/1000) for q in json.load(open(CAP))]
T=[None]*len(sw)
for i,j,c in difflib.SequenceMatcher(None,[n(q) for q in sw],[q[0] for q in wh],autojunk=False).get_matching_blocks():
    for k in range(c):T[i+k]=wh[j+k][1:]
print('guessed',[sw[i] for i in range(len(sw)) if not T[i]]);i=0
while i<len(sw):
    if T[i] is None:
        j=i
        while j<len(sw) and T[j] is None:j+=1
        a=T[i-1][1] if i else 0;b=T[j][0] if j<len(sw) else D
        if b<=a:a=b-.12*(j-i)
        for k in range(i,j):T[k]=(a+(b-a)*(k-i)/(j-i),a+(b-a)*(k-i+1)/(j-i))
        i=j
    else:i+=1
W=[{'w':q,'s':t[0],'e':t[1]} for q,t in zip(sw,T)]
for q in W:                                   # Whisper starts a word inside the pause before it
    for s,e in sil:
        if s-.16<=q['s']<e and q['e']>e-.05:q['s']=e-.02
for p,q in zip(W,W[1:]):q['s']=max(q['s'],p['s'])
for q in W:q['s'],q['e']=round(q['s'],3),round(max(q['e'],q['s']+.05),3)
sc=[];i=0
for p in paras:sc.append(0. if not i else round((W[i]['s']-.06)*25)/25);i+=len(p)
dur=round((D+.48)*25)/25;json.dump({'words':W,'scenes':sc,'dur':dur},open(OUT+'/a.json','w'));print('scenes',sc,'dur',dur)
vol=lambda f:float(re.search(r'mean_volume: (\S+)',subprocess.run(['ffmpeg','-hide_banner','-i',f,'-t','60','-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr)[1])
subprocess.run(['ffmpeg','-v','error','-y','-i',WAV,'-af','loudnorm=I=-14:TP=-1.5:LRA=7,apad=pad_dur=0.5','-ar','48000','-ac','1',OUT+'/v48.wav'],check=True)
g=vol(OUT+'/v48.wav')-23-vol(MUS)
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'/v48.wav','-i',MUS,'-filter_complex',f'[1:a]atrim=0:{dur},volume={g}dB,afade=t=in:d=0.8,afade=t=out:st={dur-1.5}:d=1.5[m];[0:a][m]amix=inputs=2:normalize=0:duration=first,aformat=channel_layouts=stereo[o]','-map','[o]',OUT+'/a_mix.wav'],check=True);print('music gain dB',round(g,1))
