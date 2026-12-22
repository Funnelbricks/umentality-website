"""Bepaalt uit de foto waar de camera stond en hoe de toren precies is ingedeeld."""
import numpy as np
from math import *
from scipy.optimize import least_squares
R=7.65
# hoekpunten van de ramen in de foto, afgelezen op 2,6x vergroting: kolom, rij, LB RB LO RO
o1=np.array([180,80.]);o2=np.array([180,460.])
W={(0,0):[(159,872),(190,861),(157,915),(189,907)],(1,0):[(323,815),(376,811),(321,862),(376,858)],(2,0):[(539,815),(592,820),(538,861),(592,868)],(3,0):[(718,870),(747,884),(717,917),(747,928)],
(0,1):[(152,1047),(182,1036),(151,1090),(181,1083)],(1,1):[(320,997),(374,993),(318,1046),(373,1043)],(2,1):[(541,999),(595,1002),(540,1048),(595,1052)],(3,1):[(725,1045),(753,1055),(724,1092),(753,1103)]}
W2={(0,2):[(145,243),(173,235),(142,370),(171,363)],(1,2):[(317,204),(370,201),(314,340),(369,338)],(2,2):[(544,206),(598,208),(543,343),(598,346)],(3,2):[(732,243),(757,250),(733,372),(759,381)],
(0,3):[(136,468),(164,461),(132,601),(160,596)],(1,3):[(313,441),(366,439),(309,586),(364,584)],(2,3):[(548,443),(602,445),(548,588),(602,590)],(3,3):[(741,470),(766,476),(742,602),(768,612)],
(1,4):[(265,702),(402,700),(258,1017),(395,1017)],(2,4):[(514,702),(647,704),(513,1018),(650,1020)]}
obs=[(c,r,k,*(np.array(p)/2.6+o1)) for (c,r),q in W.items() for k,p in enumerate(q)]+[(c,r,k,*(np.array(p)/2.6+o2)) for (c,r),q in W2.items() for k,p in enumerate(q)]
rings=[[(200,610),(300,578),(440,566),(560,574),(660,606),(740,664)],[(300,664),(440,648),(560,655),(700,710)],[(160,215),(250,125),(350,84),(447,73),(560,86),(650,125),(740,220)],[(200,130),(300,64),(447,43),(590,65),(700,140)]]
rp=[(i,*(np.array(p)/2.6+o1)) for i,q in enumerate(rings) for p in q]
sil=[(np.array(p)/2.6+o1,s) for p,s in[((120,330),-1),((100,600),-1),((776,330),1),((783,540),1)]]
def rodr(r):
    t=np.linalg.norm(r)+1e-12;k=r/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+sin(t)*K+(1-cos(t))*K@K
B=np.array([[1,0,0],[0,0,-1],[0,1,0.]])   # wereld -> camera (x rechts, y omlaag, z vooruit), kijkend langs +y
def proj(X,c):   # c: f,cx,cy,rot3,pos3
    q=(np.atleast_2d(X)-c[6:9])@(rodr(c[3:6])@B).T;return np.stack([c[0]*q[:,0]/q[:,2]+c[1],c[0]*q[:,1]/q[:,2]+c[2]],1)
def rad(a):return np.stack([np.sin(a),-np.cos(a),0*np.asarray(a)],-1)
def tan_(a):return np.stack([np.cos(a),np.sin(a),0*np.asarray(a)],-1)
nr=5;Z0=np.array([21.55,20.35,17.65,16.45,14.1,11.3,9.65,7.,5.4,0.]);
def unpack(x):
    i=9;return dict(c=x[:9],ph=x[9],ap=x[10],z=np.r_[x[11:20],0.],w=x[20:25],zr=x[25:29],ang=x[29:])
def res(x):
    u=unpack(x);X=[]
    for c,r,k,_,_ in obs:
        a=u['ph']+(c-1.5)*radians(30);X.append(u['ap']*rad(a)+tan_(a)*u['w'][r]*(1 if k%2 else -1)+np.array([0,0,u['z'][2*r+(k>1)]]))
    e=(proj(np.array(X),u['c'])-np.array([o[3:] for o in obs])).ravel()
    P=np.array([(R+(.0,.12,.1,.12)[i])*rad(a)+np.array([0,0,u['zr'][i]]) for (i,_,_),a in zip(rp,u['ang'])]);e2=(proj(P,u['c'])-np.array([o[1:] for o in rp])).ravel()
    s=[]
    d=u['c'][6:8]-0;D=np.hypot(*d);ac=atan2(d[0],-d[1])
    for p,g in sil:
        a=ac+g*acos(R/D);zz=np.linspace(25,40,16);q=proj(R*rad(np.full(16,a))+zz[:,None]*[0,0,1.],u['c']);s.append(np.interp(p[1],q[::-1,1],q[::-1,0])-p[0])
    return np.r_[e,e2,np.array(s)*2,(u['c'][1]-347)*.01,(u['c'][2]-520)*.004]
def fit():
    best=None
    for D in(28,40):
        x0=np.r_[D*24,347,520,-.3,0,0,0,-D,2.,0.,7.4,Z0[:9],.55,.55,.6,.6,1.4,26.2,24.,37.8,38.4,[(p[1]-350)/140. for p in rp]]
        s=least_squares(res,x0,x_scale=np.maximum(abs(x0),.1),loss='soft_l1',max_nfev=600)
        if best is None or s.cost<best.cost:best=s
    return best
if __name__=='__main__':
    s=fit();u=unpack(s.x);e=res(s.x);n=2*len(obs)
    print('kosten',s.cost,'rms ramen',np.sqrt((e[:n]**2).mean()),'rms ringen',np.sqrt((e[n:n+2*len(rp)]**2).mean()))
    for k,v in u.items():print(k,np.round(v,3))
    np.save('/tmp/w/cam1.npy',s.x)
