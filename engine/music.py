import numpy as np, wave
SR=44100; T=37.0; bpm=120; beat=60/bpm
n=int(SR*T); t=np.arange(n)/SR; out=np.zeros(n)
def add(sig,start):
    i=int(start*SR); j=min(n,i+len(sig)); out[i:j]+=sig[:j-i]
def kick():
    d=.35; tt=np.arange(int(SR*d))/SR; f=50+90*np.exp(-tt*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)*0.9
def hat():
    d=.06; tt=np.arange(int(SR*d))/SR; x=np.random.randn(len(tt)); x=np.diff(x,prepend=0)
    return x*np.exp(-tt*70)*0.12
def clap():
    d=.2; tt=np.arange(int(SR*d))/SR; x=np.random.randn(len(tt))
    return x*np.exp(-tt*25)*0.25
def bass(freq,d):
    tt=np.arange(int(SR*d))/SR
    s=np.sign(np.sin(2*np.pi*freq*tt))*0.5+np.sin(2*np.pi*freq*tt)*0.5
    return s*np.minimum(1,tt*80)*np.exp(-tt*3)*0.22
def pad(freqs,d):
    tt=np.arange(int(SR*d))/SR; s=sum(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*2.001*tt) for f in freqs)
    env=np.minimum(1,tt/0.3)*np.minimum(1,(d-tt)/0.3)
    return s*env*0.04
prog=[(55,[220,261.6,329.6]),(43.65,[174.6,220,261.6]),(65.4,[196,261.6,329.6]),(49,[196,246.9,293.7])]  # Am F C G
bar=4*beat; nb=int(T/bar)+1
for b in range(nb):
    root,ch=prog[b%4]; s=b*bar
    add(pad(ch,bar),s)
    for k in range(8): add(bass(root,beat/2),s+k*beat/2)
    if s<0.0: continue
    for k in range(4):
        add(kick(),s+k*beat)
        if k%2==1: add(clap(),s+k*beat)
    for k in range(8): add(hat(),s+k*beat/2+beat/4)
# scene-change whooshes
for st in [5.6,13.3,23.0,31.0]:
    d=.6; tt=np.arange(int(SR*d))/SR; x=np.random.randn(len(tt))
    x=np.convolve(x,np.ones(8)/8,'same'); add(x*np.sin(np.pi*tt/d)**2*0.35,st-0.35)
fade=np.minimum(1,t/0.3)*np.minimum(1,(T-t)/1.2)
out=out*fade; out=np.tanh(out*1.2); out/=np.max(np.abs(out))*1.12
st=np.stack([out,out],1); data=(st*32767).astype(np.int16)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes()); w.close()
