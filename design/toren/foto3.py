"""Tweede foto: standpunt van de camera en de maten van de uitbouw (uit foto 1 en foto 3 samen)."""
import numpy as np
from math import *
from scipy.optimize import least_squares
import foto as F
u1=F.unpack(np.load('/tmp/w/cam1.npy'));C1=u1['c'];ph=u1['ph'];ap=u1['ap'];z=u1['z'];w=u1['w'];zr=u1['zr']
# ramen in foto 3 (pixels in de originele foto): kolom, rij, hoeken LB RB LO RO (None = verscholen)
W3={(2,0):[(502.3,408.5),(519.5,408.4),(501.9,424.6),(519.6,424.4)],(3,0):[(566,409.3),(581.6,410.3),(565.6,424.8),(582,426.2)],(1,0):[(450.4,419.6),(460.1,416.6),(449.6,434.6),(460.2,431.8)],
(2,1):[(502.2,466.2),(519.6,466.0),(501.9,483.4),(519.8,483.2)],(3,1):[(567,467.4),(583,467.8),(566.6,483.2),(583,484)],(1,1):[(449.3,476.4),(459.6,473.6),(448.8,491.6),(459.6,488.8)],
(2,2):[(501.7,526.6),(519,526.5),(501.4,567.8),(519,567.4)],(1,2):[(447.3,534.2),(458.2,531.8),(446.4,575),(457.8,572.2)],(3,2):[(568,525.8),None,None,None],
(2,3):[(501.4,597.6),(518.8,597.4),(501.2,642),(518.9,641.6)],(1,3):[(445.4,604.6),(457.2,602.8),(444.6,647.8),(456.8,645.6)],(3,3):[None,None,(569,641.2),(585.6,641)]}
rings=[(0,.0,[(430,355),(450,343.4),(470,337.4),(490,333.9),(510,332.4),(530,331.8),(550,332.4),(570,334.4),(590,337.2)]),
       (1,.12,[(430,379.2),(450,371),(470,365.6),(490,362),(510,360),(540,358.8),(560,360),(580,362.4),(600,366.6)])]
def P(t,r,zz,a):return r*F.rad(np.asarray(a))+t*F.tan_(np.asarray(a))+np.array([0,0,zz])
rp=[(i,d,*p) for i,d,q in rings for p in q]
S1=lambda X,Y:np.array([(X/1.4+1650)/4,(Y/1.4+1050)/4])      # uitsnede van foto 1
S3=lambda X,Y:np.array([580+X/9,260+Y/9])                    # uitsnede van foto 3
names=['da','wb','ws','rf','rb0','rmc','zb','zc','wr','rr','za','cr','tr']
def turret(q):
    da,wb,ws,rf,rb0,rmc,zb,zc,wr,rr,za,cr,tr=q;a=ph+radians(75)+da
    p1=[(P(-wb,rf,zb,a),S1(613,407)),(P(-wb,rb0,zb,a),S1(490,427)),(P(-wb,rmc,zc,a),S1(462,729)),(P(-ws,rmc,zc,a),S1(488,774)),(P(-wr,rr,za-cr*wr*wr,a),S1(640,126))]
    p3=[(P(-wb,rf,zb,a),S3(418,590)),(P(wb,rf,zb,a),S3(822,808)),(P(-ws,rf,zb,a),S3(515,634)),(P(ws,rf,zb,a),S3(747,777)),(P(-wb,rb0,zb,a),S3(281,635)),(P(-wb,rmc,zc,a),S3(268,1072)),(P(-ws,rmc,zc,a),S3(355,1092)),
        (P(-ws,rf,zb-7.,a),None),(P(-wr,rr,za-cr*wr*wr,a),S3(428,176)),(P(0,rr,za,a),None),(P(wr,rr,za-cr*wr*wr,a),S3(889,470))]
    # verticale randen: x op gegeven y
    v3=[((-ws,rf),[(515,660),(540,1610)]),((ws,rf),[(750,870),(782,1610)]),((-wb,rf),[(402,300),(420,585)]),((wb,rf),[(817,520),(818,790)])]
    v1=[((ws,rf),[(625,560),(640,820),(651,1000)]),((-wb,rf),[(607,215),(612,400)])]
    arc=[(655.6,280.),(660,283.6),(665.6,292.2),(670,299.4),(674.4,306.7),(634,277.6),(643,276.9)]
    return a,p1,p3,v1,v3,arc
nq=len(names)
def res(x):
    c=x[:9];q=x[9:9+nq];ang=x[9+nq:];e=[]
    for (col,r),pts in W3.items():
        a=ph+(col-1.5)*radians(30)
        for k,p in enumerate(pts):
            if p is None:continue
            X=ap*F.rad(np.asarray(a))+F.tan_(np.asarray(a))*w[r]*(1 if k%2 else -1)+np.array([0,0,z[2*r+(k>1)]])
            e.extend(F.proj(X,c)[0]-p)
    for (i,d,x0,y0),a in zip(rp,ang):e.extend((F.proj((F.R+d)*F.rad(np.asarray(a))+np.array([0,0,zr[i]]),c)[0]-(x0,y0)))
    a,p1,p3,v1,v3,arc=turret(q)
    for X,p in p1:e.extend((F.proj(X,C1)[0]-p)*1.2)
    for X,p in p3:
        if p is not None:e.extend(F.proj(X,c)[0]-p)
    def vert(cam,t,r,pts,S):
        zz=np.linspace(2,33,40);Q=F.proj(np.array([P(t,r,v,a) for v in zz]),cam)
        for p in pts:
            s=S(*p);e.append(np.interp(s[1],Q[::-1,1],Q[::-1,0])-s[0])
    for (t,r),pts in v3:vert(c,t,r,pts,S3)
    for (t,r),pts in v1:vert(C1,t,r,pts,S1)
    da,wb,ws,rf,rb0,rmc,zb,zc,wr,rr,za,cr,tr=q
    tt=np.linspace(-wr,wr,41);Q=F.proj(np.array([P(t,rr,za-cr*t*t,a) for t in tt]),c)
    for s in arc:e.append(np.min(np.hypot(Q[:,0]-s[0],Q[:,1]-s[1])))
    e.extend([(c[1]-600)*.004,(c[2]-491)*.004,q[0]*20,(tr-.3)])
    return np.array(e)
def fit():
    best=None
    for f,D,az in((1000,60,.2),(800,48,.25),(1200,75,.2)):
        x0=np.r_[f,600,491,-.25,-az,0,D*sin(az),-D*cos(az),2.,[0,2.3,1.6,9.6,8.6,8.3,25.6,22.6,2.8,10.1,29.2,.18,.3],[(p[2]-530)/120. for p in rp]]
        s=least_squares(res,x0,x_scale=np.maximum(abs(x0),.1),loss='soft_l1',max_nfev=800)
        print('start',f,D,'kosten',round(s.cost,2))
        if best is None or s.cost<best.cost:best=s
    return best
if __name__=='__main__':
    s=fit();x=s.x;e=res(x);print('rms',np.sqrt((e**2).mean()),'max',abs(e).max());print('camera',np.round(x[:9],3))
    for n,v in zip(names,x[9:9+nq]):print(n,round(float(v),3))
    np.save('/tmp/w/cam3.npy',x[:9+nq])
    d=x[6:9];print('afstand',np.hypot(d[0],d[1]),'hoek graden',degrees(atan2(d[0],-d[1])),'t.o.v. uitbouw',degrees(ph)+75+degrees(x[9])-degrees(atan2(d[0],-d[1])))
