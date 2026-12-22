"""Splitst de luchtfoto in wolken (kunnen bewegen) en bomen (staan stil)."""
import cv2,numpy as np
b=cv2.imread('/tmp/w/sr/uit/sky_plk.png')[:,:,1].astype('f4');o=cv2.imread('../sky.jpg')[:,:,1];H,W=b.shape
zacht=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4')
# bomen: donker, alleen in het onderste deel, vergeleken met de lucht eromheen
k=4;s=cv2.resize(b,(W//k,H//k),interpolation=cv2.INTER_AREA);h,w=s.shape;Y=np.arange(h)[:,None]/h
don=(cv2.GaussianBlur(s,(0,0),1.5)<34)&(Y>.60)
n,lab,st,_=cv2.connectedComponentsWithStats(don.astype('u1'),connectivity=8);raakt=np.unique(lab[int(h*.985):]);boom=np.isin(lab,raakt[raakt>0])
zone=cv2.dilate(boom.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)));zone=cv2.morphologyEx(zone,cv2.MORPH_CLOSE,np.ones((25,25),'u1'))
# lucht achter de bomen aanvullen vanuit de lucht erboven
vrij=((zone==0)).astype('f4');v=np.zeros_like(s);a=np.zeros_like(s)
for sg in(14,40,110,300):
    g=lambda x:cv2.GaussianBlur(x,(0,0),sg);m=g(vrij);q=g(s*vrij)/np.maximum(m,1e-5);t=np.clip(m*4,0,1);v+=(1-a)*t*q;a+=(1-a)*t
v=v/np.maximum(a,1e-4);open_=cv2.dilate(cv2.GaussianBlur(s,(0,0),1),np.ones((9,9)));achter=np.where(zone>0,np.maximum(v*.95,0),s)
achter=cv2.GaussianBlur(achter,(0,0),3);zf=cv2.GaussianBlur(zone.astype('f4'),(0,0),6)
A=cv2.resize(achter,(W,H),interpolation=cv2.INTER_CUBIC);Z=np.clip(cv2.resize(zf,(W,H)),0,1)
fijn=cv2.bilateralFilter(b,7,9,3)
wolk=(fijn*.55+zacht*.45)*(1-Z)+A*Z
# dunne lichte krulletjes in de wolken: alleen de felle, smalle lijntjes zelf vervagen
kl=cv2.resize(wolk,(W//4,H//4),interpolation=cv2.INTER_AREA);th=kl-cv2.morphologyEx(kl,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
m=(th>13).astype('u1');n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=8);groot=np.isin(lab,np.flatnonzero((st[:,4]>40)&(np.arange(n)>0)))
m=cv2.dilate(groot.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));print('krulletjes:',int(groot.sum()))
f_=(1-m).astype('f4');vu=cv2.GaussianBlur(kl*f_,(0,0),7)/np.maximum(cv2.GaussianBlur(f_,(0,0),7),1e-3);mz=cv2.resize(cv2.GaussianBlur(m.astype('f4'),(0,0),2.2),(W,H));vu=cv2.resize(vu,(W,H),interpolation=cv2.INTER_CUBIC)
wolk=wolk*(1-mz)+vu*mz
alfa=np.clip((A*.80-b)/np.maximum(A*.80-15,8),0,1)*np.clip(Z*1.6-.1,0,1);alfa=np.where(b<20,np.clip(Z*2,0,1),alfa)
# kleine marge links en rechts, voor de beweging van de camera en de wolken
E=int(W*.08);rand=lambda im:cv2.copyMakeBorder(im,0,0,E,E,cv2.BORDER_REFLECT);wolk=rand(wolk);alfa=rand(alfa)
wolk=cv2.resize(wolk,(wolk.shape[1]*5//8,H*5//8),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/w/wolk.png',np.clip(np.round(wolk*200),0,65535).astype('u2'));alfa=cv2.GaussianBlur(alfa,(0,0),1.7);blad=rand(np.clip(b,0,42)/42);cv2.imwrite('/tmp/w/bomen.png',np.dstack([np.round(np.clip(alfa,0,1)*255),np.round(blad*255),0*alfa]).astype('u1'));print(wolk.shape,alfa.shape);cv2.imwrite('/tmp/w/krul.png',np.hstack([kl,m*255.])[::2,::2])
