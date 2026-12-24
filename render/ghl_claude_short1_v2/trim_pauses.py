# Shorten every pause over 0.42 s in a voice track and move the caption times to match.
# Usage: python3 trim_pauses.py dry.wav captions.json OUT.wav OUT.json
import json,re,subprocess,sys
wav,caps,owav,ocaps=sys.argv[1:5]; CAP=0.42
r=lambda *a:subprocess.run(a,capture_output=True,text=True,stdin=subprocess.DEVNULL)
dur=float(r('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav).stdout)
log=r('ffmpeg','-hide_banner','-nostats','-i',wav,'-af','silencedetect=n=-38dB:d=0.25','-f','null','-').stderr
S=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
cuts=[(s+CAP/2,e-CAP/2) for s,e in zip(S,E) if e-s>CAP and s>0.05 and e<dur-0.05]
keep=[]; p=0
for a,b in cuts: keep.append((p,a)); p=b
keep.append((p,dur))
f=';'.join(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[k{i}]' for i,(a,b) in enumerate(keep))
f+=';'+''.join(f'[k{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-filter_complex',f,'-map','[o]','-c:a','pcm_s16le',owav],check=True,stdin=subprocess.DEVNULL)
def m(t): return t-sum(min(max(t-a,0),b-a) for a,b in cuts)
W=json.load(open(caps))
for w in W:
    for k in ('startMs','endMs','timestampMs'):
        if w.get(k) is not None: w[k]=round(m(w[k]/1000)*1000)
json.dump(W,open(ocaps,'w'),ensure_ascii=False)
new=float(r('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',owav).stdout)
print(f'TRIM_OK cuts={len(cuts)} {dur:.2f}s -> {new:.2f}s expected {m(dur):.2f}s')
