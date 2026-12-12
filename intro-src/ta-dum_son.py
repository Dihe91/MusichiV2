import numpy as np
from scipy.signal import lfilter, butter, sosfilt
SR=48000;T=3.0;n=int(SR*T);t=np.arange(n)/SR;rng=np.random.default_rng(7)
def env(t0,a,d,shape=4.0):
    x=t-t0;e=np.where(x<0,0,np.where(x<a,x/a,np.exp(-(x-a)/d)));return e
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def saw(f,ph=0):return 2*((np.cumsum(f)/SR+ph)%1)-1
H1,H2=19/30,56/30   # images 19 et 56
out=np.zeros((n,2))
# 1. souffle montant (0 → H1), bruit filtré dont la coupure monte, panoramique qui tourne
nz=rng.standard_normal(n)
rise=np.clip(t/H1,0,1)
lo_=bp(nz,200,900);mid_=bp(nz,700,3000);hi_=bp(nz,2500,9000)
r2=rise**1.6
sw=lo_*np.clip(1-2*r2,0,1)+mid_*(1-np.abs(2*r2-1))+hi_*np.clip(2*r2-1,0,1)
swe=np.where(t<H1,(t/H1)**2.4,np.exp(-(t-H1)/0.05))*0.22
pan=0.5+0.45*np.sin(2*np.pi*t*1.6)
out[:,0]+=sw*swe*(1-pan);out[:,1]+=sw*swe*pan
# ton qui monte (riser)
fr=110*2**(2*np.clip(t/H1,0,1));ri=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.where(t<H1,(t/H1)**3,0)*0.08
out+=ri[:,None]
def hit(t0,root,dec,gain,sub_dec,bright):
    x=t-t0;on=x>=0
    # sub : chute de hauteur 2 octaves → racine
    fsub=root/2*(1+3*np.exp(-np.maximum(x,0)/0.03))
    sub=np.sin(2*np.pi*np.cumsum(np.where(on,fsub,0))/SR)*env(t0,0.004,sub_dec)
    # accord épais : racine, quinte, octave, tierce majeure haute, saws désaccordées puis passe-bas
    ch=np.zeros(n)
    for m,g in ((1,1),(1.5,.7),(2,.6),(2.52,.35),(3,.3)):
        for dt in (-0.006,0,0.007):
            ch+=g*saw(np.full(n,root*m*(1+dt)),rng.random())
    cut=lp(ch,900+bright,2)*env(t0,0.008,dec)
    cut=np.where(on,cut,0)
    # transitoire : clic de bruit
    tr=bp(nz,600,5000)*env(t0,0.001,0.012)*0.35
    return gain*(1.1*sub+0.16*cut+tr)
h1=hit(H1,98.0,0.32,0.9,0.42,1400)    # « ta » (sol)
h2=hit(H2,73.4,0.95,1.05,0.9,2200)    # « dum » (ré grave), plus long
out[:,0]+=h1*0.95+h2;out[:,1]+=h1+h2*0.95
# scintillement de cloche sur le point rose
x=t-H2;bell=np.zeros(n)
for f,g,d in ((1174.7,.5,.9),(1760,.32,.7),(2349.3,.22,.55),(3520,.12,.4)):
    bell+=g*np.sin(2*np.pi*f*np.maximum(x,0))*env(H2+0.02,0.006,d)
out[:,0]+=bell*0.07;out[:,1]+=np.roll(bell,int(.011*SR))*0.07
# réverbération simple (Schroeder) pour l'ampleur
def reverb(x,mix=.2):
    y=np.zeros_like(x)
    for dl,g in ((1557,.8),(1617,.79),(1491,.81),(1422,.8),(1277,.82),(1356,.81)):
        y+=lfilter([0]*dl+[1],[1]+[0]*(dl-1)+[-g],x)
    for dl,g in ((225,.5),(556,.5),(441,.5)):
        y=lfilter([-g]+[0]*(dl-1)+[1],[1]+[0]*(dl-1)+[-g],y)
    return x+mix*lp(y,3200)/6
out[:,0]=reverb(out[:,0]);out[:,1]=reverb(np.roll(out[:,1],37))
# fondu final et normalisation
fade=np.clip((T-t)/0.6,0,1)**1.5;out*=fade[:,None]
out=np.tanh(out*1.4)/np.tanh(1.4);out/=np.max(np.abs(out))*1.12
import wave
w=wave.open('ta-dum.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes());w.close()
print('ok',round(float(np.sqrt(np.mean(out**2))),3))
