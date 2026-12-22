"""De uitbouw met het gebogen dak: vlakken recht uit de twee foto's gehaald, stenen opnieuw getekend."""
import numpy as np,cv2
from math import *
import foto as F,gevel as G
x3=np.load('/tmp/w/cam3.npy');CAM3=x3[:9];da,wb,ws,rf,rb0,rmc,zb,zc,wr,rr,za,cr,tr=[float(v) for v in x3[9:]]
AS=float(G.ph)+radians(75)+da;D=G.D
def P(t,r,z):t,r,z=np.broadcast_arrays(np.asarray(t,float),np.asarray(r,float),np.asarray(z,float));return r[...,None]*F.rad(np.asarray(AS))+t[...,None]*F.tan_(np.asarray(AS))+z[...,None]*np.array([0,0,1.])
boog=lambda t:za-cr*np.asarray(t)**2
def vlak(o,u,v,w,h,cam,img,ox,oy,S):
    """Vlak met linkeronderhoek o (t,r,z), richting u en v; geeft het vlak recht van voren."""
    n,m=int(round(w*D)),int(round(h*D));a,b=np.meshgrid((np.arange(n)+.5)/D,h-(np.arange(m)+.5)/D)
    c=[o[i]+u[i]*a+v[i]*b for i in range(3)];q=F.proj(P(*c).reshape(-1,3),cam)
    return cv2.remap(img,((q[:,0]-ox+.5)*S-.5).reshape(m,n).astype('f'),((q[:,1]-oy+.5)*S-.5).reshape(m,n).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def lees():
    f1=G.lees_foto1();f3=cv2.imread('/tmp/w/sr/uit/foto3_plk.png')
    a=cv2.imread('/tmp/w/sr/uit/foto3_atd.png');x,y=(560-380)*4,(260-60)*4;h,w=a.shape[:2];m=np.zeros((h,w),'f4');m[12:-12,12:-12]=1;m=cv2.blur(m,(23,23))[...,None]
    f3[y:y+h,x:x+w]=np.round(a*m+f3[y:y+h,x:x+w]*(1-m));return f1,f3
VL={'zij_boven':((-wb,7.0,zc-.2),(0,1,0),(0,0,1),rf-7.0,29.3-zc+.2,1),'zij_schacht':((-ws,7.1,1.6),(0,1,0),(0,0,1),rf-7.1,zb-1.6,1),
    'voor':((-wb,rf,1.6),(1,0,0),(0,0,1),2*wb,29.2-1.6,3),'console':((-wb,rmc,zc),(1,0,0),(0,(rb0-rmc)/hypot(rb0-rmc,zb-zc),(zb-zc)/hypot(rb0-rmc,zb-zc)),wb-ws,hypot(rb0-rmc,zb-zc),3),
    'dakrand':((-wr,6.9,float(boog(wr))-.62),(0,1,0),(0,0,1),rr-6.9,.80,1)}
rm=lambda z:rmc+(rb0-rmc)*np.clip((np.asarray(z)-zc)/(zb-zc),0,1.)
DIK=.16                     # dikte van de betonplaten
def meetkunde(naam,h,w):
    """Coordinaten (t of r, z) van elke pixel in een vlak."""
    p,u,v,ww,hh,b=VL[naam];a,c=np.meshgrid((np.arange(w)+.5)/D,hh-(np.arange(h)+.5)/D);return (p[0]+a if u[0] else p[1]+a),p[2]+v[2]*c
def vul(img,ok,sig,med,rng,contrast=.8,ruw=.05,rol=()):
    """Muurkleur uit de geldige pixels, en daar nieuwe stenen op."""
    q=cv2.medianBlur(img,med);V=G.veldkleur(G.lin(q),ok.astype('f4'),sig,ds=4);h,w=ok.shape
    V=V*(1+ruw*G.ruis(h,w,[(26,.6),(70,1.),(160,.7)],rng))[...,None];return G.steen(V.astype('f4'),rng,rol,contrast=contrast),V
def bouw():
    f1,f3=lees();rng=np.random.default_rng(23);im={}
    for k,(p,u,v,w,h,b) in VL.items():im[k]=vlak(p,u,v,w,h,*((G.CAM,f1,0,0,4) if b==1 else (CAM3,f3,380,60,4)))
    # kleur van foto 3 gelijktrekken met foto 1: hetzelfde stuk muur in beide foto's
    s,l=np.meshgrid(np.linspace(.18,.40,60),np.linspace(G.l_van_z(14.5),G.l_van_z(21.5),200));X=G.punt(s,l).reshape(-1,3)
    g=[]
    for cam,f,ox,oy in((G.CAM,f1,0,0),(CAM3,f3,380,60)):
        q=F.proj(X,cam);g.append(G.lin(cv2.remap(f,((q[:,0]-ox+.5)*4-.5).reshape(200,60).astype('f'),((q[:,1]-oy+.5)*4-.5).reshape(200,60).astype('f'),cv2.INTER_AREA)).mean((0,1)))
    win=g[0]/g[1];print('kleurverschil foto 3 naar foto 1 (BGR):',np.round(win,2));T={}
    # zijkant van de bovenbouw
    k='zij_boven';a=im[k];r,z=meetkunde(k,*a.shape[:2]);ok=(r>7.74)&(r<rf-.24)&(z<26.9)&~((r<8.25)&(z>26.55))&np.where(z>zb+.14,True,(z<zb-.4)&(r<rm(z)-.20))&(z>zc+.05)
    o,V=vul(a,ok,9,31,rng);o*=np.clip(.16+.84*np.clip((27.36-z)/.20,0,1),0,1)[...,None];T[k]=o
    # zijkant van de schacht
    k='zij_schacht';a=im[k];r,z=meetkunde(k,*a.shape[:2]);ok=(r>7.66)&(r<rf-.12)&~((z>zc-.45)&(r<rm(z)+.12))&(z<24.15)
    o,V=vul(a,ok,9,25,rng);n=np.clip(abs(r-7.53)/.05,0,1);sch=np.clip((24.36-z)/.05,0,1)*.80+.20;T[k]=o*((.45+.55*n)*sch)[...,None]
    # voorkant met raam
    k='voor';a=im[k];h,w=a.shape[:2];t,z=meetkunde(k,h,w);X=np.arange(w)[None]*np.ones((h,1));Y=np.arange(h)[:,None]*np.ones((1,w));u=(X-354)/170.
    raam=(abs(u)<1)&(Y>297+38*u*u)&(Y<657-34*u*u);dicht=cv2.dilate(raam.astype('u1'),np.ones((31,31))).astype(bool)
    ok=np.where(z>zb+.17,abs(t)<wb-.16,(abs(t)<ws-.26)&(z<zb-.35))&(z>19.2)&~dicht&(z<boog(np.minimum(abs(t),wb))-.62)
    q=G.lin(a);kl=(q*ok[...,None]).sum((0,1))/ok.sum();y0=1500;ref=T['zij_schacht'][600:y0].mean((0,1))        # kleurzweem van de telefoonfoto eruit
    L=q@np.array([.1,.6,.3],'f4');q=q*.35+(L[...,None]*(kl/(kl@np.array([.1,.6,.3]))))*.65;q=q*(ref/(ref@np.array([.1,.6,.3])))/((kl*win)/((kl*win)@np.array([.1,.6,.3])))
    q=G.srgb(np.clip(q,0,1));y1=int((29.2-19.6)*D);bl=int(4.2*D)                  # onder de boom op de foto: muur van erboven herhalen
    for y in range(y1,h,bl):
        n=min(bl,h-y);q[y:y+n]=q[y1-n:y1][::-1] if ((y-y1)//bl)%2==0 else q[y1-bl:y1-bl+n];ok[y:y+n]=ok[y1-n:y1][::-1] if ((y-y1)//bl)%2==0 else ok[y1-bl:y1-bl+n]
    o,V=vul(q,ok,11,31,rng);A=G.lin(a)*win*.50;A=A/(1+.55*A.mean(2,keepdims=True));A=A*(1+.05*G.ruis(h,w,[(1,1.),(3,1.)],rng))[...,None]
    m=G.zacht(raam,1.6)[...,None];o=o*win;o=o*(1-m)+A*m
    o*=np.clip(.14+.86*np.clip((boog(np.minimum(abs(t),wb))-.26-z)/.50,0,1),0,1)[...,None];T[k]=o
    # schuine voorkant van de console, ligt in de schaduw
    k='console';h,w=im[k].shape[:2];V=np.ones((h,w,3),'f4')*T['zij_schacht'][1200:2400,120:380].mean((0,1));T[k]=G.steen(V,rng,contrast=.8)*np.linspace(.13,.40,h)[:,None,None]
    return T,win
def vlakken():
    """Driehoeken per vlak: punten en de plek op de textuur."""
    M={}
    def veel(naam,pts):
        p,u,v,w,h,b=VL[naam];Q=[]
        for a,c in pts:Q.append(((a-(p[0] if u[0] else p[1]))/w,(c-p[2])/(h*v[2])))
        P3=np.array([P(*((a,rf,c) if naam=='voor' else (p[0],a,c))) for a,c in pts]);tri=[(0,i,i+1) for i in range(1,len(pts)-1)]
        return P3,np.array(Q),tri
    e=float(boog(wb))
    M['zij_boven']=veel('zij_boven',[(7.25,zb),(rf,zb),(rf,e),(7.25,e)]);a=veel('zij_boven',[(7.25,zc),(rmc,zc),(rb0,zb),(7.25,zb)]);M['zij_boven']=(np.vstack([M['zij_boven'][0],a[0]]),np.vstack([M['zij_boven'][1],a[1]]),M['zij_boven'][2]+[tuple(j+4 for j in q) for q in a[2]])
    M['zij_schacht']=veel('zij_schacht',[(7.25,1.65),(rf,1.65),(rf,zb),(7.25,zb)])
    tt=np.linspace(wb,-wb,25);b=veel('voor',[(-wb,zb),(wb,zb)]+[(float(t),float(boog(t))) for t in tt]);a=veel('voor',[(-ws,1.65),(ws,1.65),(ws,zb),(-ws,zb)])
    M['voor']=(np.vstack([b[0],a[0]]),np.vstack([b[1],a[1]]),b[2]+[tuple(j+len(b[0]) for j in q) for q in a[2]])
    M['console']=(np.array([P(-wb,rmc,zc),P(-ws,rmc,zc),P(-ws,rb0,zb),P(-wb,rb0,zb)]),np.array([(0,0),(1,0),(1,1),(0,1.)]),[(0,1,2),(0,2,3)])
    return M
if __name__=='__main__':
    T,win=bouw();np.savez('/tmp/w/uitbouw.npz',**{k:v.astype('f2') for k,v in T.items()})
    H=1180;L=[G.srgb(T[k][:H]) for k in T];c=np.zeros((H,sum(i.shape[1] for i in L)+80,3),'u1');x=0
    for i in L:c[:i.shape[0],x:x+i.shape[1]]=i;x+=i.shape[1]+20
    cv2.imwrite('/tmp/w/v.jpg',c)
