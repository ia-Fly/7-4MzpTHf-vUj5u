import numpy as np, librosa, soundfile as sf
from scipy.signal import butter, sosfiltfilt
SR=48000; D=29.4; N=int(D*SR)
L=lambda p: librosa.load(p,sr=SR,mono=True)[0]
A='/home/claude/ff6/audio/'
# v2 (demande de Matis) : voix déjà resserrée (pauses ≤ 0,13 s) puis accélérée ×1,1 (ffmpeg atempo) -> v2/voice_fast.wav
v=L('/home/claude/ff6/v2/voice_fast.wav'); v=v/np.max(np.abs(v))*0.89
# silences ajoutés aux pauses détectées (coupe au milieu du silence) : (instant dans la voix brute, durée ajoutée)
CUTS=[]
parts=[];prev=0
for c,g in CUTS:
    i=int(c*SR); parts+=[v[prev:i],np.zeros(int(g*SR))]; prev=i
parts.append(v[prev:]); vv=np.concatenate(parts)
voice=np.zeros(N); voice[:min(N,len(vv))]=vv[:N]
pres=sosfiltfilt(butter(2,[2000,5000],btype='band',fs=SR,output='sos'),voice)
voice=voice+0.4*pres
voice=voice-sosfiltfilt(butter(2,120,btype='low',fs=SR,output='sos'),voice)*0.7
# musique réutilisée (flow raa3nwek3AfIh8xt8w9h) : boucle sans couture
m=L(A+'music.mp3'); X=int(1.5*SR)
if len(m)<N+X: m=np.concatenate([m,m])
mus=m[:N].copy(); fi=np.linspace(0,1,X)
mus[:X]=m[:X]*fi+m[N:N+X]*(1-fi)
mus=mus/np.sqrt(np.mean(mus**2))*0.0316
mid=sosfiltfilt(butter(2,[350,3500],btype='band',fs=SR,output='sos'),mus)
env=np.abs(voice); k=int(0.25*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.clip(env/0.08,0,1)
duck=1-0.8*env
out=np.zeros(N)
def put(t,x,g):
    i=int(t*SR); e=min(N,i+len(x)); out[i:e]+=g*x[:e-i]
def synth_pop(t,g,f0=900):
    n=int(0.09*SR); tt=np.arange(n)/SR; put(t,np.sin(2*np.pi*(f0+800*np.exp(-tt*40))*tt)*np.exp(-tt*45),g)
def synth_tick(t,g):
    n=int(0.03*SR); x=np.random.RandomState(int(t*100)).randn(n)*np.exp(-np.arange(n)/SR*250)
    x=np.convolve(x,[1,-0.95],'same'); put(t,x/np.max(np.abs(x)),g)
def thump(t,g,f=70):
    n=int(0.35*SR); tt=np.arange(n)/SR; x=np.sin(2*np.pi*(f+60*np.exp(-tt*30))*tt)*np.exp(-tt*12)
    nz=np.random.RandomState(7).randn(n)*np.exp(-tt*60)*0.3; put(t,x+nz,g)
def noise_band(t,d,g,lo,hi,seed=1,mod=0):
    n=int(d*SR); tt=np.arange(n)/SR; x=np.random.RandomState(seed).randn(n)
    x=sosfiltfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x); x/=np.max(np.abs(x))
    envv=np.minimum(1,np.minimum(tt/0.15,(d-tt)/0.3))
    if mod: envv*=0.6+0.4*np.abs(np.sin(2*np.pi*mod*tt))
    put(t,x*envv,g)
def chime(t,g):
    for j,f in enumerate([1320,1760,2640]):
        n=int(0.6*SR); tt=np.arange(n)/SR; put(t+j*0.07,np.sin(2*np.pi*f*tt)*np.exp(-tt*7),g)
def blop(t,g):
    n=int(0.12*SR); tt=np.arange(n)/SR; put(t,np.sin(2*np.pi*(300+500*tt/0.12)*tt)*np.exp(-tt*25),g)
def ring(t,d,g):                    # sonnerie de téléphone (double bip 2 tons)
    n=int(d*SR); tt=np.arange(n)/SR; x=(np.sin(2*np.pi*1400*tt)+np.sin(2*np.pi*1750*tt))*0.5
    gate=((tt%0.5)<0.18)|(((tt%0.5)>0.24)&((tt%0.5)<0.42)); envv=np.minimum(1,np.minimum(tt/0.02,(d-tt)/0.05))
    put(t,x*gate*envv,g)
ring(0.0,1.6,0.02)                  # sonnerie (début)
thump(1.62,0.13,80)                 # révélation : l'escroc
synth_pop(2.90,0.07,700)            # FAUX CONSEILLER
thump(4.35,0.09,110)                # NUMÉRO USURPÉ
synth_pop(5.40,0.08,600); synth_pop(5.55,0.06,600)   # alerte paiement suspect
blop(6.76,0.09)                     # SMS reçu
synth_pop(8.58,0.06,900)            # appli : VALIDER
synth_tick(11.40,0.10); thump(11.42,0.13,70)          # appui : fraude envoyée
synth_pop(12.45,0.07,800)           # carte Banque de France
for j in range(6): synth_tick(13.75+j*0.2,0.045)      # compteur 516 M€
thump(17.38,0.10,120)               # +34 %
synth_pop(19.10,0.08,1200)          # vraie banque
synth_tick(21.20,0.10); chime(21.65,0.045)            # raccroché
synth_pop(21.92,0.07,700)           # déjà piégé ?
for c in (22.75,23.75,24.55): synth_pop(c,0.06,1300)  # cases cochées
synth_pop(25.40,0.07,800)           # carte abonnement
synth_tick(26.10,0.10); synth_pop(26.18,0.09,1400)   # clic + ABONNÉ
ring(27.3,2.1,0.02)                 # sonnerie (fin, reboucle sur le début)
mus_d=(mus-mid*0.6*env)*duck
mix=voice+mus_d+out
import pyloudnorm as pyln
meter=pyln.Meter(SR); lu=meter.integrated_loudness(mix)
mix=mix*10**((-12.6-lu)/20)
mix=np.tanh(mix*1.2)/1.2
mix=mix/max(1,np.max(np.abs(mix))/0.89)
print('LUFS final',round(meter.integrated_loudness(mix),2))
sf.write('/home/claude/ff6/v2/out/mix.wav',mix,SR)
sf.write('/home/claude/ff6/v2/out/voice_only.wav',voice/np.max(np.abs(voice))*0.89,SR)
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
print('voix',round(db(voice),1),'musique',round(db(mus_d),1),'avant ducking',round(db(mus),1),'fx',round(db(out),1))
