import json,numpy as np,subprocess as sp,pretty_midi as pm,re,unicodedata
SR=44100;TL=json.load(open('tl.json'));T=TL[-1]['e']+1.0;N=int((T+1.5)*SR);rng=np.random.default_rng(4)
nm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
W=lambda i,k,d=0:next((w['t'] for w in TL[i]['w'] if nm(w['w']).startswith(k)),TL[i]['s'])+d
s=lambda i:TL[i]['s']-.06
# ---- music
m=pm.PrettyMIDI(initial_tempo=92);b=60/92
I={k:pm.Instrument(p) for k,p in dict(ep=4,cel=8,st=48,pad=89,bs=38,pz=45,pno=0,cho=52).items()};dr=pm.Instrument(0,is_drum=True);tim=pm.Instrument(47)
n=lambda ins,p,t,d,v:ins.notes.append(pm.Note(int(v),int(p),t,t+d))
A=[(57,[0,3,7,10]),(53,[0,4,7,11]),(60,[0,4,7,11]),(55,[0,4,7,9])]
def sec(t0,t1,fn):
    k=0;t=t0
    while t<t1-.05: fn(k,t,min(4*b,t1-t));k+=1;t+=4*b
def mist(k,t,d):
    r,iv=A[k%4]
    for x in iv: n(I['pad'],r+x,t,d,46)
    n(I['bs'],r-24,t,d*.9,58)
    for j in range(8):
        if j*b/2<d: n(I['pz'],r+[0,7,12,7,3 if k%4==0 else 4,7,12,10 if k%4==0 else 11][j],t+j*b/2,.3,50)
    for j in range(4):
        if j*b<d:
            if j%2==0:n(dr,36,t+j*b,.1,62)
            else:n(dr,37,t+j*b,.1,44)
            n(dr,42,t+j*b+b/2,.05,30)
def dream(k,t,d):
    r,iv=A[(k+1)%4]
    for x in iv: n(I['st'],r+x,t,d,50);n(I['cho'],r+x+(12 if x==0 else 0),t,d,34)
    n(I['bs'],r-24,t,d*.9,60)
    for j in range(16):
        if j*b/4<d: n(I['cel'],r+12+(iv*2)[j%8]+(12 if j%8>3 else 0),t+j*b/4,.4,44 if j%4 else 56)
    for j in range(4):
        if j*b<d: n(dr,36 if j%2==0 else 39,t+j*b,.1,66 if j%2==0 else 46);n(dr,42,t+j*b+b/2,.05,34)
def dang(k,t,d):
    r=[45,45,46,44][k%4]
    for j in range(16):
        if j*b/4<d: n(I['st'],r+(12 if j%4==2 else 0)+(1 if j%8==6 else 0),t+j*b/4,b/5,78 if j%4==0 else 58)
    n(I['pad'],r+12,t,d,50);n(I['pad'],r+18,t,d,40)
    for j in range(4):
        if j*b<d: n(tim,r-12+12,t+j*b,.5,80 if j%2==0 else 56);n(dr,36,t+j*b,.1,76)
def mem(k,t,d):
    r,iv=[(53,[0,4,7,11]),(55,[0,4,7,9]),(57,[0,3,7,10]),(60,[0,4,7,11])][k%4]
    for x in iv: n(I['st'],r+x,t,d,42)
    n(I['pno'],r-12,t,d,52)
    mel=[[76,72,79,76],[74,71,79,74],[72,76,81,79],[79,76,72,84]][k%4]
    for j in range(4):
        if j*b<d: n(I['pno'],mel[j],t+j*b,b*1.2,60);n(I['pno'],r+iv[(j+1)%4],t+j*b+b/2,b,42)
c17=W(17,'agarrou',.25)
sec(0,s(8),mist);sec(s(8),s(10),dream);sec(s(10),s(11),dang);sec(s(11),s(14),dream);sec(s(14),c17,dang);sec(c17,s(19),mem);sec(s(19),T,mist)
m.instruments+=list(I.values())+[dr,tim];m.write('mus.mid')
sp.run(['fluidsynth','-ni','-g','0.6','-r','44100','-F','mus.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2','mus.mid'],capture_output=True)
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
mus=rd('mus.wav')[:N];mus=np.pad(mus,((0,N-len(mus)),(0,0)))
# ---- sfx
fx=np.zeros((N,2))
def put(t,x,g=1,pan=0):
    q=int(t*SR);
    if q<0 or q>=N:return
    x=x[:N-q];fx[q:q+len(x),0]+=x*g*(1-max(0,pan));fx[q:q+len(x),1]+=x*g*(1+min(0,pan))
tt=lambda d:np.arange(int(d*SR))/SR
def plim(f=1568,d=.6): x=tt(d);return (np.sin(TAU*f*x)+.45*np.sin(TAU*f*1.5*x)+.2*np.sin(TAU*f*2.01*x))*np.exp(-x*9)*np.minimum(1,x*300)
TAU=2*np.pi
def noise(d,lo,hi):
    k=int(d*SR);F=np.fft.rfft(rng.standard_normal(k));f=np.fft.rfftfreq(k,1/SR);F*=np.exp(-(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/np.log(hi/lo)*2)**2);x=np.fft.irfft(F,k);return x/np.abs(x).max()
def whoo(d=.7,lo=250,hi=1400): x=noise(d,lo,hi);return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def tick(f=2300): x=tt(.09);return np.sin(TAU*f*x)*np.exp(-x*75)+.5*np.sin(TAU*f*.41*x)*np.exp(-x*50)
def rumble(d): x=noise(d,30,110);return x*np.minimum(1,tt(d)*2)*np.minimum(1,(d-tt(d))*2)
def bell(d): x=tt(d);am=.5+.5*np.sign(np.sin(TAU*13*x));y=sum(np.sin(TAU*f*x)/k for k,f in enumerate([1180,1770,2490,3310],1));return y*am*np.exp(-x*1.6)*np.minimum(1,x*60)/2
def hit(): x=tt(1.4);return np.sin(TAU*(46+50*np.exp(-x*14))*x)*np.exp(-x*3.2)
# hook
for k in range(9): put(.4+k*.23,plim(1318*(2**(k/12)),.25),.035)
put(W(0,'emprego',-.1),plim(1568),.06)
for i in (1,3,4,6,9): put(s(i),plim(1175 if i%2 else 1318),.045)
put(W(1,'dois'),hit(),.18)
q=W(2,'sonhar');[put(q+k*.13,np.sign(np.sin(TAU*330*(1-k*.2)*tt(.1)))*.5*np.exp(-tt(.1)*12),.06) for k in range(2)]
for k in range(3): put(s(4)+.1+k*.28,noise(.1,900,4000)*np.exp(-tt(.1)*40),.12)
put(s(5)+.5,whoo(1.0,300,2600),.07);put(s(5)+1.5,tick(500),.2)
for k in range(4): put(W(6,'trava')+k*.13,tick(1500+k*120),.13)
put(s(8),plim(1046,1.4),.07);put(s(8)+.1,plim(1568,1.4),.05);put(s(8),whoo(1.4,300,1800),.07)
put(W(9,'azul'),plim(1318,.8),.07);[put(W(9,'dourado')+k*.09,plim(f,1.2),.06) for k,f in enumerate([1046,1318,1568,2093])]
t=s(10);k=0
while t<s(11)-.1: put(t,tick(2300 if k%2 else 1750),.22);t+=.5;k+=1
put(s(10)+1.1,hit(),.3)
for k,key in enumerate(['azul','outra','mais']): put(W(11,key,.1 if k==2 else 0),plim([1318,1568,1976][k],.8),.1)
for q in (W(11,'pulou'),W(17,'pulou')): put(q,whoo(.55),.09)
[put(s(13)+.6+k*.12,plim(f,1.6),.05) for k,f in enumerate([1568,1976,2349])]
put(s(14),rumble(c17-s(14)),.16);q=W(14,'despertador',-.2);put(q,hit(),.42);put(q,bell(1.7),.055)
t=s(15);k=0
while t<c17-.3: put(t,tick(2300 if k%2 else 1750),.12);t+=.25 if t>s(16) else .5;k+=1
put(W(16,'perde'),hit(),.3)
[put(c17-.05+k*.1,plim(f,2.2),.06) for k,f in enumerate([1046,1318,1568,2093,2637])]
put(W(18,'vender'),plim(988),.07);put(W(18,'guardar'),plim(1318),.08)
t=s(19);k=0
while t<T-.2: put(t,tick(2300 if k%2 else 1750),.17);t+=.5;k+=1
put(W(19,'parte',-.25),hit(),.38)
wind=noise(N/SR,180,900);we=np.zeros(N);we[int(s(8)*SR):int(s(19)*SR)]=1;we=np.convolve(we,np.ones(8820)/8820,'same');fx[:,0]+=wind*we*.014;fx[:,1]+=np.roll(wind,9000)*we*.014
# ---- mix
vo=np.fromfile('voz.f32',np.float32);vo=np.pad(vo,(0,max(0,N-len(vo))))[:N];vo=vo/np.abs(vo).max()*.8
env=np.convolve(np.abs(vo),np.ones(3000)/3000,'same');du=1-.5*np.convolve(np.clip(env/.05,0,1),np.ones(9000)/9000,'same')
mus=mus/np.percentile(np.abs(mus),99.5)*.17*du[:,None];mix=vo[:,None]+mus+fx;f=np.ones(N);e=int(T*SR);q=int(.5*SR);f[e-q:e]=np.linspace(1,0,q);f[e:]=0;mix*=f[:,None]
mix=np.tanh(mix*1.05);mix/=max(1,np.abs(mix).max()/.97);mix[:e].astype(np.float32).tofile('mix.f32');print('T',T)
