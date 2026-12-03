# 10 s test mix: synthesized SFX + small march score, ducked under the voice. Times mirror Test10 SEGS.
import numpy as np, subprocess, wave
SR=48000; FPS=30; N=300; DUR=N/FPS; L=int(DUR*SR)
rng=np.random.default_rng(7)
def rd(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def put(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i>=len(buf): return
    n=min(len(x),len(buf)-i); buf[i:i+n]+=g*x[:n]
def env(n,a=0.002,d=0.1):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def lp(x,k): # one-pole lowpass
    y=np.empty_like(x); s=0.0; 
    for i,v in enumerate(x): s+=k*(v-s); y[i]=s
    return y
def boot():
    n=int(.12*SR); t=np.arange(n)/SR
    thud=np.sin(2*np.pi*(90-40*t/.12)*t)*env(n,.002,.03)
    wood=lp(rng.standard_normal(n),.25)*env(n,.001,.018)
    return .6*thud+.5*wood
def crack():
    n=int(.6*SR); t=np.arange(n)/SR
    ping=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,d in [(1650,.25),(2430,.18),(3900,.09)])
    return .35*ping+.8*rng.standard_normal(n)*env(n,.0005,.02)
def crash(len_s=1.0):
    n=int(len_s*SR); t=np.arange(n)/SR
    rumble=lp(rng.standard_normal(n),.02)*np.exp(-t/.5)*6
    creak=np.sin(2*np.pi*(180+60*np.sin(9*t))*t)*np.exp(-t/.4)*.25
    return rumble+creak
def splash():
    n=int(1.2*SR); t=np.arange(n)/SR
    w=rng.standard_normal(n); w=w-lp(w,.08)
    return w*env(n,.01,.35)*.7
def tone(f,d,a=.004,r=.12,h=(1,.5,.25)):
    n=int(d*SR); t=np.arange(n)/SR
    x=sum(g*np.sin(2*np.pi*f*(k+1)*t) for k,g in enumerate(h))
    return x*np.minimum(1,t/a)*np.exp(-t/r)
sfx=np.zeros(L); mus=np.zeros(L)
# source frame -> output time for each segment
SEGS=[(0,150,0),(150,125,987),(275,25,1140)]
def tau_of(src):  # story time per source frame (story.ts SHOTS)
    t=src/FPS
    return 29.5+t if src<130 else t
for a,n,s in SEGS:
    prev=None
    for k in range(n*8):
        src=s+k/8; ta=tau_of(src); ph=int(ta*2)
        if prev is not None and ph!=prev and s<1090 and src<1090 and a<275:
            put(sfx,boot(),(a+k/8)/FPS,.9)
        prev=ph
put(sfx,crack(),(150+1039-987)/FPS,1.0)               # bolt snaps (SNAP 34.62 s)
put(sfx,crash(1.2),(150+1090-987)/FPS,1.0)            # deck drops (DROP0)
put(sfx,splash(),(150+1106-987)/FPS,1.0)              # into the river (DROP1)
put(sfx,splash()*.4,275/FPS,1.0)
# march score at 120 bpm (2 beats/s, on the footfalls) until the snap, then a sad tuba fall
bass=[98,147,98,147,110,165,98,147]; mel=[392,440,494,392,523,494,440,392]
beat=0.5
for i in range(int(6.7/beat)):
    t=i*beat
    put(mus,tone(bass[i%8]/1,.45,r=.18,h=(1,.6,.3,.15)),t,.35)
    if i%2==1: put(mus,lp(rng.standard_normal(int(.15*SR)),.5)*env(int(.15*SR),.001,.04),t,.25)
    put(mus,tone(mel[i%8]*2,.22,r=.09,h=(1,.3)),t,.10); put(mus,tone(mel[(i+3)%8]*2,.2,r=.08,h=(1,.3)),t+.25,.07)
for j,f in enumerate([196,185,175,147]):  # wah-wah descent after the snap
    put(mus,tone(f/2,.55,a=.03,r=.4,h=(1,.7,.5,.3)),7.9+j*.45,.35)
voice=np.zeros(L); v=rd("voice.wav"); voice[:min(L,len(v))]=v[:L]
# duck music under voice (-8 dB, 80 ms smooth)
e=np.abs(voice); e=np.convolve(e,np.ones(int(.08*SR))/int(.08*SR),"same")
duck=1-(1-10**(-8/20))*np.clip(e/ (e.max()*.15),0,1)
db=lambda x:10**(x/20)
mix=voice + db(-6)*sfx*1.0 + db(+3)*mus*duck*.5
mix/=max(1e-9,np.abs(mix).max()/0.89)
pcm=(np.clip(mix,-1,1)*32767).astype(np.int16)
with wave.open("mix.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok",len(pcm)/SR)
