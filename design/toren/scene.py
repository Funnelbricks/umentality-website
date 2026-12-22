"""Losse onderdelen van het beeld: uitbouw-details, dakrand, hek, mast, vlag en logo. Maten in meters."""
import numpy as np
from math import *
import gevel as G,uitbouw as U
R=G.R;TOP=36.62;Zas=np.array([0.,0.,1.])
BETON,DONKER,METAAL,WIT,LOGO,LOGORAND,VLAG=1,2,3,4,5,6,14
rad=lambda a:np.array([sin(a),-cos(a),0.]);tan_=lambda a:np.array([cos(a),sin(a),0.])
class Bak:
    def __init__(s):s.v=[]
    def vier(s,p,q,r,t,m,n=None,uv=((0,0),(1,0),(1,1),(0,1))):
        p,q,r,t=map(np.asarray,(p,q,r,t));k=np.cross(q-p,r-p) if n is None else np.asarray(n,float);k=k/(np.linalg.norm(k)+1e-12)
        for a,b,c in((0,1,2),(0,2,3)):
            for i in(a,b,c):s.v.append((*(p,q,r,t)[i],*k,*uv[i],m))
    def doos(s,hoek,m):
        """hoek: functie (i,j,k in 0/1) -> punt."""
        c=np.array([[[hoek(i,j,k) for k in(0,1)] for j in(0,1)] for i in(0,1)]);mid=c.reshape(-1,3).mean(0)
        for q in([c[0,0,0],c[0,0,1],c[0,1,1],c[0,1,0]],[c[1,0,0],c[1,0,1],c[1,1,1],c[1,1,0]],[c[0,0,0],c[1,0,0],c[1,0,1],c[0,0,1]],[c[0,1,0],c[1,1,0],c[1,1,1],c[0,1,1]],[c[0,0,0],c[1,0,0],c[1,1,0],c[0,1,0]],[c[0,0,1],c[1,0,1],c[1,1,1],c[0,1,1]]):
            n=np.cross(q[1]-q[0],q[2]-q[0]);n=n if n@(sum(q)/4-mid)>0 else -n;s.vier(*q,m,n)
    def staaf(s,p,q,r,m,k=8,r2=None):
        p,q=np.asarray(p,float),np.asarray(q,float);u=(q-p)/np.linalg.norm(q-p);i=np.cross(u,Zas if abs(u[2])<.9 else [0,1.,0]);i/=np.linalg.norm(i);j=np.cross(u,i);r2=r if r2 is None else r2
        for b in range(k):
            a0,a1=tau*b/k,tau*(b+1)/k;v,w=cos(a0)*i+sin(a0)*j,cos(a1)*i+sin(a1)*j
            for P,N in((p+r*v,v),(p+r*w,w),(q+r2*w,w),(p+r*v,v),(q+r2*w,w),(q+r2*v,v)):s.v.append((*P,*N,0,0,m))
    def uit(s):return np.array(s.v,'f4')
def vast():
    b=Bak();P=lambda t,r,z:U.P(t,r,z);wb,ws,rf,rb0,rmc,zb,zc,wr,rr=U.wb,U.ws,U.rf,U.rb0,U.rmc,U.zb,U.zc,U.wr,U.rr
    d=U.DIK
    for s in(-1,1):   # platen onder de bovenbouw en de console
        b.doos(lambda i,j,k:P(s*(ws+(wb+.045-ws)*i),rb0-.02+(rf+.035-rb0+.02)*j,zb-d+(d+.01)*k),BETON)
    b.doos(lambda i,j,k:P(-(ws+(wb+.045-ws)*i),7.2+(rmc+.04-7.2)*j,zc-.19+.20*k),BETON)
    # gebogen dak met opstaande rand
    n=40;tt=np.linspace(-wr,wr,n+1);h=.19;boog=lambda t:float(U.boog(t))
    for a,c in zip(tt[:-1],tt[1:]):
        za,zc_=boog(a),boog(c)
        b.vier(P(a,rr,za-h),P(c,rr,zc_-h),P(c,rr,zc_),P(a,rr,za),BETON,rad(U.AS))
        nn=np.cross(P(c,rr,zc_)-P(a,rr,za),P(a,7,za)-P(a,rr,za));nn=nn if nn[2]>0 else -nn
        b.vier(P(a,7.0,za-h),P(c,7.0,zc_-h),P(c,rr,zc_-h),P(a,rr,za-h),DONKER,-nn);b.vier(P(a,7.0,za),P(c,7.0,zc_),P(c,rr,zc_),P(a,rr,za),BETON,nn)
    e=boog(wr)
    for s in(-1,1):b.vier(P(s*wr,7.0,e-h),P(s*wr,rr,e-h),P(s*wr,rr,e),P(s*wr,7.0,e),BETON,s*tan_(U.AS))
    b.doos(lambda i,j,k:P(-wr+.01+(wr-wb+.05)*i,7.2+.92*j,e-.56+.40*k),BETON)
    for t in np.linspace(-1.5,1.5,1):b.doos(lambda i,j,k:P(t-.06+.12*i,rf+(rr-rf-.02)*j,boog(t)-h-.16+.18*k),BETON)
    # hek op het dak
    N=112
    for z,r in((TOP+1.10,.024),(TOP+.78,.014),(TOP+.46,.014),(TOP+.16,.014)):
        for i in range(N):
            a0,a1=tau*i/N,tau*(i+1)/N;b.staaf(7.28*rad(a0)+Zas*z,7.28*rad(a1)+Zas*z,r,METAAL,6)
    for i in range(N):
        a=tau*i/N;b.staaf(7.28*rad(a)+Zas*(TOP-.1),7.28*rad(a)+Zas*(TOP+1.10),.026 if i%4==0 else .011,METAAL,6)
    b.staaf(Zas*(TOP-.2),Zas*(TOP+12.4),.085,WIT,14,.05);b.staaf(Zas*(TOP+12.4),Zas*(TOP+12.52),.085,WIT,12)
    for a in(.56,-1.13):   # uithouders voor het abseilen
        n_,t_=rad(a),tan_(a);p=lambda r,z,t=0:n_*r+Zas*z+t_*t
        b.staaf(p(6.9,TOP),p(6.9,37.85),.05,METAAL,10);b.staaf(p(6.9,37.85),p(8.42,37.85),.045,METAAL,10);b.staaf(p(6.9,37.1),p(7.9,37.82),.03,METAAL,8);b.staaf(p(8.35,37.85),p(8.35,37.70),.05,METAAL,10)
    return b.uit()
def logo(H=5.0,zc=30.5,A0=radians(7),dik=(.10,.36)):
    """U-logo uit site/u.svg als lichtbak, gebogen langs de kop."""
    from shapely.geometry import Polygon,box
    from shapely.ops import triangulate
    def bez(p,n=28):
        t=np.linspace(0,1,n+1)[1:,None];p=np.array(p,float);return ((1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]).tolist()
    a=[[8,1],[20,1],[14.9,27.1]];a+=bez([a[-1],[12.4,39.9],[30.1,39.9],[32.6,27.1]]);a+=[[35.1,14.6],[48.5,9.2],[44.6,29]];a+=bez([a[-1],[39.8,53.8],[-2.2,53.8],[2.8,28]])
    k=[[37.8,1],[50,1],[49,6],[35.6,11.5]];s=H/48;b=Bak();r0,r1=R+dik[0],R+dik[1]
    def put(q,r):t=A0+(q[0]-26)*s/R;return r*rad(t)+Zas*(zc-(q[1]-24)*s)
    vl=[]
    for poly in(a,k):
        P=Polygon(poly)
        for i in range(104):
            g=P.intersection(box(i*.5,-5,i*.5+.5,60))
            for part in getattr(g,'geoms',[g]):
                if part.geom_type!='Polygon' or part.area<1e-5:continue
                for t in triangulate(part):
                    if part.buffer(1e-6).contains(t.representative_point()) and part.intersection(t).area>.98*t.area:
                        q=np.array([put(x,r1) for x in list(t.exterior.coords)[:3]]);n=rad(A0+(t.centroid.x-26)*s/R);vl.append(q)
                        for x in q:b.v.append((*x,*n,0,0,LOGO))
        pts=np.array(P.exterior.coords)
        for p,q in zip(pts[:-1],pts[1:]):
            m=6 if np.linalg.norm(q-p)>3 else 1
            for j in range(m):b.vier(put(p+(q-p)*j/m,r0),put(p+(q-p)*(j+1)/m,r0),put(p+(q-p)*(j+1)/m,r1),put(p+(q-p)*j/m,r1),LOGORAND)
    return b.uit(),np.array(vl)
def vlag(t):
    """Vlag van 3,9 bij 2,2 meter; golven lopen van de mast naar buiten en sluiten na 18 seconden."""
    n,m=72,20;s,h=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1),indexing='ij');ph=11*tau*t
    x=.09+3.8*s;y=s**.8*(.30*np.sin(8.2*s-ph+1.1*h)+.13*np.sin(15*s-2*ph+2.3*h)+.035*np.sin(29*s-3*ph+4*h));z=TOP+12.1-2.15*h-.30*s**1.5+.10*s*np.sin(7*s-ph+h)
    P=np.stack([x,y,z],-1);nn=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    A=np.concatenate([P,nn,s[...,None],h[...,None],np.full((n+1,m+1,1),float(VLAG))],-1)
    return np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,9).astype('f4')
