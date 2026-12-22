"""Original 120 bpm soundtrack for the Umentality short."""
from scipy import signal
from scipy.io.wavfile import write
import numpy as np
rng=np.random.default_rng(632)
S=48000
T=30
mix=np.zeros((T*S,2))
pi=np.pi
def timeline(d):return np.arange(int(d*S))/S
def freq(note):return 440*2**((note-69)/12)
def add(start,x,pan=0):
 i=round(start*S)
 if i>=len(mix):return
 m=min(len(x),len(mix)-i)
 mix[i:i+m,0]+=x[:m]*(1-pan)**.5
 mix[i:i+m,1]+=x[:m]*(1+pan)**.5
def air(t,lo,hi):return signal.sosfilt(signal.butter(2,[lo,hi],'bandpass',fs=S,output='sos'),rng.standard_normal(len(t)))
def impact(start):
 t=timeline(2.25)
 add(start,.58*np.sin(2*pi*(45*t+4.4*(1-np.exp(-19*t))))*np.exp(-3.8*t)+.64*air(t,45,1380)*np.exp(-4.4*t))
 for i in [-.67,.67]:add(start,.18*air(t,4500,12800)*np.exp(-3.9*t),i)
def rise(start,d):
 t=timeline(d)
 for p in [-.68,.68]:add(start,air(t,450,8200)*np.exp((t-d)*4.3/d)*.22,p)
def kick(a):
 t=timeline(.46)
 x=np.sin(2*pi*(48*t+3.1*(1-np.exp(-40*t))+1.1*(1-np.exp(-145*t))))
 add(a,.89*x*np.exp(-8*t)+.34*air(t,1300,13600)*np.exp(-200*t))
def bass(a,n,d):
 t=timeline(d)
 x=2*pi*freq(n)*t
 v=np.tanh(np.sin(x)*1.4+.42*np.sin(2*x)+.27*np.cos(3*x))
 add(a,.38*v*np.minimum(1,t/.01)*np.minimum(1,(d-t)*24)*np.exp(-1.3*t))
def pluck(a,n,vol,pan):
 t=timeline(1.6);x=2*pi*freq(n)*t
 v=(np.sin(x+.42*np.sin(2*x)*np.exp(-9*t))+.34*np.sin(x*2.004)+.12*np.sin(3*x))*np.exp(-6*t)*np.minimum(1,t*240)
 for i in range(4):add(a+i*.375,vol*v*.39**i,pan*(-1)**i)
chords=[[38,45,53,60,64],[34,41,53,57,62],[36,43,52,55,62],[33,40,52,57,60]]
for i in range(15):
 a=i*2;c=chords[(i if i<12 else (i-2))%4]
 if i==14:c=chords[0]
 t=timeline(3.28)
 for j,n in enumerate(c):
  x=2*pi*freq(n)*t
  v=(np.sin(x)+.37*np.sin(x*1.004)+.22*np.sin(x*2.005))*np.minimum(t*4,1)*np.clip(3.3-t,0,1)*(.76-.2*np.cos(4*pi*t))
  add(a,v*.076,(-1)**j*.48)
 if i in (0,1,6,7,13,14):
  pluck(a,c[4]+12,.175,-.36);pluck(a+.75,c[2]+12,.13,.4)
 if i in (0,1,6,7,14):continue
 for j in range(4):
  b=a+j*.5
  if b in [11.5,23.5,27.5]:continue
  kick(b)
  bass(b+.165,c[0]-12,.31)
  t=timeline(.22)
  add(b+.25,air(t,7600,17200)*np.exp(-t*24)*.16,.33*(-1)**j)
  if j%2:
   v=air(t,1150,9400)*(.61*np.exp(-34*t)+.28*np.exp(-97*abs(t-.021)))
   add(b,v+.15*np.sin(2*pi*t*187)*np.exp(-29*t))
  if i>=8:
   for l in [.125,.375]:add(b+l,.084*air(t,6700,16000)*np.exp(-58*t),-.58)
 for k,j in enumerate([0,.375,.75,1.25,1.5]):
  pluck(a+j,c[[3,2,4,3,2][k]]+(12 if i>=8 else 0),.132,(-1)**k*.32)
for a in [0,4,8,12,16,20,24,28]:impact(a)
for a,d in [(4,1.75),(8,.6),(12,.75),(16,2),(20,.52),(24,1),(28,1)]:rise(a-d,d)
mix=np.tanh(mix*1.36)*.92
mix[:960]*=np.linspace(0,1,960)[:,None]
mix[-62400:]*=np.linspace(1,0,62400)[:,None]
write('/tmp/score.wav',S,(mix*32767).astype('int16'))
