import numpy as np,subprocess,wave
from plan import *
R=48000;N=int(DUR*R);rng=np.random.default_rng(4)
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voix.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
V=np.zeros(N)
for a,b,p in CUTS:
    x=v[int(a*R):int(b*R)].astype(float); f=int(.012*R); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); i=int(p*R); V[i:i+len(x)]+=x[:N-i]
S=np.zeros(N);M=np.zeros(N)
T=lambda d:np.arange(int(d*R))/R
def add(b,t,x,g=1):
    i=int(t*R)
    if i>=N:return
    x=x[:N-i]; b[i:i+len(x)]+=g*x
def pluck(f,d=.5): t=T(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*8)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*14))*np.exp(-t*7)*np.minimum(1,t/.004)
def noise(d,k): n=rng.standard_normal(int(d*R)); return np.convolve(n,np.ones(k)/k,'same')*np.sqrt(k)
def whoosh(d=.4): t=T(d); return noise(d,14)*np.sin(np.pi*t/d)**2
def tick(f=1900): t=T(.04); return np.sin(2*np.pi*f*t)*np.exp(-t*130)
def bell(f): t=T(1.1); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*(3+m)) for m,a in((1,1),(2.0,.5),(3.01,.25)))
def thud(f=48): t=T(.9); return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*18))/18*3))*np.exp(-t*5)
n=lambda m:440*2**((m-69)/12)
# musique : pizzicato mysterieux, 100 bpm, la mineur ; se tait au niveau 4
b=.3; pat=[57,64,69,72,71,69,64,60, 53,60,65,69,68,65,60,57, 50,57,62,65,64,62,57,53, 52,59,64,68,67,64,59,56]
i=0;t=0
while t<LV[3][0]-.2:
    add(M,t,pluck(n(pat[i%32]+(0 if i%2 else 12))),.16)
    if i%8==0: add(M,t,pluck(n(pat[i%32]-12),1.2),.42)
    if i%4==2: add(M,t,noise(.05,2)*np.exp(-T(.05)*90),.035)
    i+=1;t=i*b
# niveau 4 + fin : nappe sourde
a,e=LV[3][0],DUR; x=T(e-a); u=np.minimum(1,x/(LV[3][2]-a)); dr=sum(g*np.sin(2*np.pi*f*x+2*np.sin(2*np.pi*.17*x+f)) for f,g in((55,.5),(82.4,.3),(110.8,.25),(116.5,.22),(233.6,.05)))
add(M,a,dr*(.12+.2*u)*np.minimum(1,x/.6)*np.minimum(1,(e-a-x)/.05))
beat=a+.5
while beat<LV[3][2]: 
    p=(beat-a)/(LV[3][2]-a); add(S,beat,thud(52),.28+.25*p); add(S,beat+.22,thud(46),.18+.2*p); beat+=1.15-.4*p
# grincement de porte
d0,d1=DOOR
for c in np.arange(d0+1.5,d1-1,2.7):
    d=1.1; x=T(d); f=330+70*np.sin(2*np.pi*.9*x+c); sq=np.sin(2*np.pi*np.cumsum(f)/R)*(np.sin(2*np.pi*np.cumsum(28+14*x)/R)>.2); add(S,c,np.convolve(sq,np.ones(12)/12,'same')*np.sin(np.pi*x/d)**1.5,.045)
for a,bl,an,en in LV:
    add(S,a-.15,whoosh(),.16)
    if bl:
        add(S,bl-.02,whoosh(.22),.22); add(S,bl+.18,thud(70),.3)
        for q in np.arange(a+.5,bl,.5): add(S,q,tick(1300),.05)
        for q in np.arange(bl+.5,an-.05,.5): add(S,q,tick(1900 if an-q>2 else 2500),.1)
        for k,m in enumerate((76,81,88)): add(S,an+.02+k*.08,bell(n(m)),.13)
AV=[[(.05,.7),(1.75,2.25)],[(.05,1.48),(2.3,2.85)],[(1.5,2.2),(2.9,3.45)],[(1.0,1.6),(2.2,2.8)]]
for i_ in range(4):
    for p,q in AV[i_]: add(S,LV[i_][2]+p,tick(700),.1); add(S,LV[i_][2]+q,tick(900),.14)
for i_ in range(4):
    for k,m in enumerate((72,79)): add(S,LV[i_][2]-HINT[i_]+k*.1,bell(n(m)),.1)
for k in range(1,4): add(S,k*LV[0][0]/4-.1,whoosh(.25),.14)
add(S,0,thud(60),.5); add(S,LV[3][2],thud(40),.9); add(S,LV[3][2],whoosh(1.2),.12)
for m in(69,72,76): add(S,LV[3][3],bell(n(m)),.08)
add(S,EYES,thud(36),1.1); add(S,EYES,sum(np.sin(2*np.pi*f*T(1.7))*np.exp(-T(1.7)*2) for f in(933,988,1047)),.05)
# musique attenuee sous la voix
env=np.convolve(np.abs(V),np.ones(int(.12*R))/int(.12*R),'same') if False else np.sqrt(np.maximum(0,np.cumsum(V**2)[np.minimum(N-1,np.arange(N)+int(.1*R))]-np.cumsum(V**2)[np.maximum(0,np.arange(N)-int(.1*R))])/(.2*R))
duck=1-.55*np.clip(env/.05,0,1)
rms=lambda x:np.sqrt(np.mean(x[np.abs(x)>.02]**2))
g=.16/rms(V); mix=V*g+(M*.75+S*.8)*duck
w=lambda n_,x:(lambda f:(f.setnchannels(1),f.setsampwidth(2),f.setframerate(R),f.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()),f.close()))(wave.open(n_,'wb'))
w('mix0.wav',mix*.7); w('voix_calee.wav',V*g)
subprocess.run(['ffmpeg','-v','error','-y','-i','mix0.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,volume=2.2dB,alimiter=limit=0.84:level=false','-ac','2','mix.wav'],check=True)
