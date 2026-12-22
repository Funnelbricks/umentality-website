"""De watertoren van Vlaardingen, opgemeten uit foto's. Maten in meters, z omhoog."""
import numpy as np
from math import sin,cos,pi,tau,sqrt,radians
Z=np.array([0.,0.,1.])
BRICK,HEAD,CONCRETE,FRAME,GLASS,METAL,AWNING,ROOF,GRASS,PATH,HEDGE,PANEL,PARASOL,LOGO,LOGOSIDE,WARM=range(16)
def rad(a):return np.array([sin(a),-cos(a),0.])
def tan(a):return np.array([cos(a),sin(a),0.])
def unit(v):return v/np.linalg.norm(v)
R=7.65; SIDES=12; TURRET=.037+radians(75)   # uit foto.py
charts=[]   # (punten[n,m,3], uv in meters[n,m,2], masker, materiaal, texels per meter, venster-id)
wid=[0]
def chart(P,uv,mat,ref,dens=1.,mask=None,win=0):
    P=np.asarray(P,float);uv=np.asarray(uv,float)
    c=P.reshape(-1,3).mean(0);r=np.hypot(c[0],c[1])
    if r>4 and r<11 and c[1]>.36*r and mat not in(GRASS,PATH):return   # achterkant, nooit in beeld
    i=(len(P)-1)//2;n=np.cross(P[i+1,0]-P[i,0],P[i,1]-P[i,0])
    if n@ref<0:P=P[::-1];uv=uv[::-1];mask=None if mask is None else mask[::-1]
    charts.append((P,uv,mask,mat,dens,win))
def quad(o,x,y,w,h,mat,ref,**k):
    """Rechthoek vanaf hoek o."""
    P=[[o,o+y*h],[o+x*w,o+x*w+y*h]]
    u0=float(o@x);v0=float(o[2]) if abs(y[2])>.5 else float(o@y)
    chart(P,[[(u0,v0),(u0,v0+h)],[(u0+w,v0),(u0+w,v0+h)]],mat,ref,**k)
def box(c,x,y,z,w,d,h,mat,skip='',**k):
    for s,(n,a,b,ln,la,lb) in {'x':(x,y,z,w,d,h),'y':(y,x,z,d,w,h),'z':(z,x,y,h,w,d)}.items():
        for g in(1,-1):
            if s+('+' if g>0 else '-') in skip:continue
            o=c+n*g*ln/2-a*la/2-b*lb/2
            quad(o,a,b,la,lb,mat,n*g,**k)
def drum(r,z0,z1,mat,a0=-pi*.62,a1=pi*.62,n=120,rtop=None,**k):
    a=np.linspace(a0,a1,n+1);rt=r if rtop is None else rtop
    P=[[r*rad(t)+Z*z0,rt*rad(t)+Z*z1] for t in a]
    chart(P,[[(t*r,z0),(t*r,z1)] for t in a],mat,rad((a0+a1)/2),**k)
def disc(r0,r1,z,mat,up,n=120,a0=-pi*.62,a1=pi*.62,**k):
    a=np.linspace(a0,a1,n+1)
    chart([[r0*rad(t)+Z*z,r1*rad(t)+Z*z] for t in a],[[(t*r1,0),(t*r1,r1-r0)] for t in a],mat,Z*up,**k)
def ring(r,z0,z1,mat,inner,**k):
    drum(r,z0,z1,mat,**k);disc(inner,r,z0,mat,-1,**k);disc(inner,r,z1,mat,1,**k)

def window(o,x,n,x0,x1,z0,z1,cols,rows,depth=.26,wall=BRICK,lit=0,sill=True,bar=.05,frame=.085):
    """Neggen, kozijn, roeden, glas en dorpel. o ligt op de gevel bij z=0, x langs de gevel, n naar buiten."""
    p=lambda u,z,d=0:o+x*u+Z*z+n*d
    w,h=x1-x0,z1-z0;y=-n
    quad(p(x0,z0),y,Z,depth,h,wall,x);quad(p(x1,z0),y,Z,depth,h,wall,-x)
    quad(p(x0,z1),x,y,w,depth,wall,-Z);quad(p(x0,z0),x,y,w,depth,CONCRETE,Z)
    wid[0]+=1
    chart([[p(x0,z0,-depth),p(x0,z1,-depth)],[p(x1,z0,-depth),p(x1,z1,-depth)]],[[(0,0),(0,1)],[(1,0),(1,1)]],GLASS,n,dens=.3,win=wid[0]+1000*lit)
    f=-depth+.045
    for u in(x0+frame/2,x1-frame/2):box(p(u,(z0+z1)/2,f),x,n,Z,frame,.09,h,FRAME,skip='y-z+z-')
    for z in(z0+frame/2,z1-frame/2):box(p((x0+x1)/2,z,f),x,n,Z,w,.09,frame,FRAME,skip='y-x+x-')
    for i in range(1,cols):box(p(x0+w*i/cols,(z0+z1)/2,f-.01),x,n,Z,bar,.07,h,FRAME,skip='y-z+z-')
    for z in rows:box(p((x0+x1)/2,z,f-.012),x,n,Z,w,.07,bar,FRAME,skip='y-x+x-')
    if sill:box(p((x0+x1)/2,z0-.06,.03),x,n,Z,w+.26,.22,.13,CONCRETE,skip='y-')

def panel(o,x,n,xs,zs,holes,mat):
    """Gevelvlak met openingen; een doorlopend vlak houdt het metselwerk in verband."""
    P=[[o+x*u+Z*z for z in zs] for u in xs];off=float(o@x)
    m=np.ones((len(xs)-1,len(zs)-1),bool)
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            u,z=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
            if any(a<u<b and c<z<d for a,b,c,d in holes):m[i,j]=False
    chart(P,[[(u+off+40,z) for z in zs] for u in xs],mat,n,mask=m)

TOP=23.75
ap=R*cos(pi/SIDES);half=R*sin(pi/SIDES)
def shaft():
    spec=[(20.35,21.55,.56,2,[]),(16.45,17.65,.56,2,[]),(11.3,14.1,.6,2,[12.3,13.25]),(7.0,9.65,.6,2,[7.95,8.8]),(.55,5.25,1.2,3,[1.75,2.45,3.15,3.85,4.55])]
    rng=np.random.default_rng(8)
    for k in range(SIDES):
        a=TURRET+tau*k/SIDES;n=rad(a);x=tan(a);o=n*ap
        if k==0:continue
        if n[1]>.5:continue
        holes=[(-w,w,z0,z1) for z0,z1,w,_,_ in spec]
        xs=sorted({-half,half,*[s*w for *_,w,_,_ in spec for s in(-1,1)]});zs=sorted({0.,TOP,*[v for s in spec for v in s[:2]]})
        panel(o,x,n,xs,zs,holes,BRICK)
        for i,(z0,z1,w,c,rows) in enumerate(spec):
            lit=1 if i==4 else int(rng.random()<.26)
            window(o,x,n,-w,w,z0,z1,c,rows,lit=lit,sill=i<4,depth=.3 if i==4 else .24)
        # begane grond: lichte betonomlijsting, dicht onderpaneel met ruitpatroon, groen zonnescherm
        for s in(-1,1):box(o+x*s*1.33+Z*2.75+n*.04,x,n,Z,.24,.22,5.5,CONCRETE,skip='y-z-')
        box(o+Z*5.39+n*.05,x,n,Z,2.9,.26,.26,CONCRETE,skip='y-')
        box(o+Z*1.1-n*.2,x,n,Z,2.4,.08,1.15,PANEL,skip='y-x+x-z-')
        for i in range(5):
            u=-1.2+i*.6
            for s in(-1,1):
                d=unit(x*s*.6+Z*1.05);c=o+x*(u)+Z*1.1-n*.14
                if abs(u+s*.3)<1.2 and abs(u-s*.3)<1.2:box(c,d,n,np.cross(d,n),1.15,.04,.05,FRAME,skip='y-x+x-')
        # zonnescherm: gebogen doek met zijkanten
        s=np.linspace(0,1,9);prof=[(1.45*sin(t*pi/2),5.35-1.75*(1-cos(t*pi/2))) for t in s]
        for sgn in(0,1):
            pts=[[o+x*u+n*(d+.08-(.03*sgn))+Z*z for d,z in prof] for u in np.linspace(-1.42,1.42,9)]
            chart(pts,[[(u,t*2.3) for t in s] for u in np.linspace(0,2.84,9)],AWNING,(n+Z)*(1 if not sgn else -1),dens=.7)
        for g in(-1,1):
            pts=[[o+x*g*1.42+n*(d+.08)+Z*z,o+x*g*1.42+n*.08+Z*z] for d,z in prof]
            chart(pts,[[(0,t),(1.4,t)] for t in s],AWNING,x*g,dens=.5)
        pts=[[o+x*u+n*1.53+Z*3.6,o+x*u+n*1.53+Z*3.32] for u in(-1.42,1.42)]
        chart(pts,[[(0,0),(0,.3)],[(2.84,0),(2.84,.3)]],AWNING,n,dens=.7)
    for k in range(SIDES):   # lisenen op de hoeken
        a=TURRET+tau*(k+.5)/SIDES;n=rad(a)
        if n[1]>.45:continue
        box(n*(R+.02)+Z*(TOP/2),tan(a),n,Z,.62,.5,TOP,BRICK,skip='y-z-')
        box(n*(R+.06)+Z*(TOP-.12),tan(a),n,Z,.8,.62,.34,CONCRETE,skip='y-')
    drum(R+.02,-.1,.45,CONCRETE)

def band():
    ring(R+.14,TOP,TOP+.4,CONCRETE,6.9)
    ring(R+.05,TOP+.4,TOP+.5,CONCRETE,6.9)
    drum(7.34,TOP+.5,TOP+1.92,BRICK)
    N=72
    for i in range(N):
        a=tau*(i+.5)/N;n=rad(a)
        if n[1]>.4:continue
        b=TOP+.5;h=1.42;x=tan(a);o=n*7.42
        wid[0]+=1;w=2*7.42*sin(pi/N)
        P=[[o-x*w/2+Z*b,o-x*w/2+Z*(b+h)],[o+x*w/2+Z*b,o+x*w/2+Z*(b+h)]]
        chart(P,[[(0,0),(0,1)],[(1,0),(1,1)]],GLASS,n,dens=.3,win=wid[0]+(1000 if i%5 in(1,2) else 0))
        q=rad(a+pi/N)
        box(q*7.54+Z*(b+h/2),tan(a+pi/N),q,Z,.15,.26,h,CONCRETE,skip='y-z+z-')
        box(o+n*.03+Z*(b+h*.68),x,n,Z,w,.06,.05,FRAME,skip='y-x+x-')
        for zz in(b+.03,b+h-.03):box(o+n*.03+Z*zz,x,n,Z,w,.06,.06,FRAME,skip='y-x+x-')
    ring(R+.1,TOP+1.92,TOP+2.42,CONCRETE,7.2)
HB=24.83;HT=36.12
def head():
    drum(R,HB,HT,HEAD,n=180)
    disc(7.0,R+.12,HT+.4,CONCRETE,1)
    disc(0,7.1,HT+.1,ROOF,1)
    for z in(.72,1.05,1.42):
        for rr in[7.35]:
            drum(rr,HT+z,HT+z+.035,METAL,-pi*.98,pi*.98,n=140,dens=.5)
            drum(rr-.03,HT+z,HT+z+.035,METAL,-pi*.98,pi*.98,n=140,dens=.3)
    for i in range(96):
        n=rad(tau*i/96)
        if n[1]<.3:box(n*7.35+Z*(HT+.85),tan(tau*i/96),n,Z,.05 if i%4==0 else .022,.04,1.15,METAL,skip='z-',dens=.5)
    # lantaarn
    drum(1.75,HT,HT+2.3,WARM,-pi,pi,n=16,dens=.3)
    for i in range(16):
        n=rad(tau*i/16);box(n*1.8+Z*(HT+1.2),tan(tau*i/16),n,Z,.13,.16,2.3,CONCRETE,dens=.5)
    ring(2.35,HT+2.3,HT+2.55,CONCRETE,0.05)
    for i in range(8):
        a=tau*i/8;n=rad(a);box(n*.065+Z*(HT+6.),tan(a),n,Z,.055,.01,12,FRAME,skip='z-z+y-x+x-',dens=.5)
    for a in(.56,-1.13):   # takelbalken voor het abseilen
        n=rad(a);box(n*7.9+Z*37.75,tan(a),n,Z,.12,1.3,.14,METAL);box(n*7.4+Z*37.2,tan(a),n,Z,.12,.12,1.1,METAL)

def turret():
    n=rad(TURRET);x=tan(TURRET)
    def body(w,r,z0,z1,m=BRICK):
        quad(n*r-x*w/2+Z*z0,x,Z,w,z1-z0,m,n)
        for s in(-1,1):quad(n*6.4+x*s*w/2+Z*z0,n,Z,r-6.4,z1-z0,m,x*s)
    body(3.4,9.35,0,23.7)
    box(n*7.95+Z*23.72,x,n,Z,4.05,3.3,.24,CONCRETE,skip='y-')
    body(3.8,9.5,23.84,26.35)
    box(n*8.2+Z*26.45,x,n,Z,4.85,3.95,.26,CONCRETE,skip='y-')
    W=4.5;r=10.05;b=26.58;e=29.85;rise=1.0
    arc=lambda u:e+rise*(1-(u/(W/2))**2)
    for s in(-1,1):quad(n*6.4+x*s*W/2+Z*b,n,Z,r-6.4,e-b,BRICK,x*s)
    us=np.array(sorted({*np.linspace(-W/2,W/2,15),-1.02,1.02}));zs=[b,27.35,29.45,1.]
    P=[[n*r+x*u+Z*(z if i<3 else arc(u)) for i,z in enumerate(zs)] for u in us]
    m=np.ones((len(us)-1,3),bool)
    for i in range(len(us)-1):
        if abs((us[i]+us[i+1])/2)<1.02:m[i,1]=False
    chart(P,[[(u+20,(p[2])) for p in col] for u,col in zip(us,P)],BRICK,n,mask=m)
    window(n*r,x,n,-1.02,1.02,27.35,29.45,3,[27.7,28.05,28.4,28.75,29.1],lit=0,sill=False)
    for s in(-1,1):box(n*(r+.05)+x*s*1.13+Z*28.4,x,n,Z,.24,.2,2.5,CONCRETE,skip='y-')
    for z in(27.23,29.57):box(n*(r+.05)+Z*z,x,n,Z,2.5,.24,.24,CONCRETE,skip='y-')
    for sx in(-1,1):   # afgeschuinde hoeken van het raam
        for zc in(27.35,29.45):
            d=unit(x*sx+Z*(-1 if zc>28 else 1)*-1);d=unit(x*sx*1.+Z*(1. if zc<28 else -1.))
            c=n*(r-.06)+x*sx*.88+Z*(zc+(.14 if zc<28 else -.14))
            box(c,d,n,np.cross(d,n),.62,.2,.2,CONCRETE,skip='y-')
    # gebogen betondak
    us=np.linspace(-2.75,2.75,25);t=.26
    f=lambda u:e+rise*(1-(u/(W/2))**2) if abs(u)<2.45 else e+rise*(1-(2.45/(W/2))**2)
    lo=[f(u)+.0 for u in us];r1=r+.5
    chart([[n*6.2+x*u+Z*(l+t),n*r1+x*u+Z*(l+t)] for u,l in zip(us,lo)],[[(u,0),(u,4.4)] for u in us],CONCRETE,Z)
    chart([[n*6.2+x*u+Z*l,n*r1+x*u+Z*l] for u,l in zip(us,lo)],[[(u,0),(u,4.4)] for u in us],CONCRETE,-Z)
    chart([[n*r1+x*u+Z*l,n*r1+x*u+Z*(l+t)] for u,l in zip(us,lo)],[[(u,0),(u,t)] for u in us],CONCRETE,n)
    for s,i in((-1,0),(1,-1)):quad(n*6.2+x*us[i]+Z*lo[i],n,Z,r1-6.2,t,CONCRETE,x*s)

def ground():
    rng=np.random.default_rng(3)
    xs=np.linspace(-75,75,60);ys=np.linspace(-62,60,50)
    chart([[(u,v,-.02) for v in ys] for u in xs],[[(u,v) for v in ys] for u in xs],GRASS,Z,dens=.085)
    a=np.linspace(-pi,pi,97)
    chart([[7.2*rad(t),13.5*rad(t)] for t in a],[[(t*10,0),(t*10,6)] for t in a],PATH,Z,dens=.3)
    ys=np.linspace(-62,-12,20)
    chart([[(1.8+u+3*sin(v*.06),v,.01) for v in ys] for u in(-1.6,1.6)],[[(u,v) for v in ys] for u in(-1.6,1.6)],PATH,Z,dens=.3)
    def bush(c,rx,ry,rz):
        th=np.linspace(-pi,pi,37);ph=np.linspace(0,pi/2,11)
        sq=lambda v:np.sign(v)*abs(v)**.55
        P=np.array([[(c[0]+rx*sq(cos(p))*sq(cos(t)),c[1]+ry*sq(cos(p))*sq(sin(t)),rz*sq(sin(p))) for p in ph] for t in th])
        P[:-1]+=rng.normal(0,.05,(36,11,3));P[-1]=P[0]
        n=len(charts);charts.append((P,np.array([[(t*2,p*2) for p in ph] for t in th]),None,HEDGE,.45,0))
    for t in(-68,-52,-38,-24,-10,8,24,64,80):
        q=rad(radians(t))*(12.6+rng.random());bush(q,1.5+rng.random()*.5,1.1,1.0+.45*rng.random())
    # terras met rode parasols, zoals op de foto's
    for px,py in((-14.5,-12.5),(-19,-9.5),(-18.5,-15),(-24,-12)):
        c=np.array([px,py,0.]);k=8
        for i in range(k):
            a0,a1=tau*i/k,tau*(i+1)/k
            p0=c+rad(a0)*2.5+Z*2.55;p1=c+rad(a1)*2.5+Z*2.55;t=c+Z*3.5
            for g in(1,-1):
                h=Z*(.02*g)
                chart([[p0+h,t+h],[p1+h,t+h+rad(a1)*.01]],[[(0,0),(1,2.5)],[(2,0),(1,2.5)]],PARASOL,(rad((a0+a1)/2)+2*Z)*g,dens=.45)
            chart([[p0,p0-Z*.28],[p1,p1-Z*.28]],[[(0,0),(0,.3)],[(2,0),(2,.3)]],PARASOL,rad((a0+a1)/2),dens=.45)
        box(c+Z*1.7,tan(0),rad(0),Z,.07,.07,3.4,METAL,dens=.5)
        box(c+Z*2.42,tan(0),rad(0),Z,.3,.3,.06,WARM,dens=.5)
        for q in(-1,1):
            box(c+np.array([q*1.1,-.3,.72]),tan(0),rad(0),Z,.9,.9,.05,PANEL,dens=.5)
            for s in(-1,1):
                box(c+np.array([q*1.1+s*.75,-.3,.45]),tan(0),rad(0),Z,.42,.42,.05,METAL,dens=.4);box(c+np.array([q*1.1+s*.95,-.3,.75]),tan(0),rad(0),Z,.04,.42,.6,METAL,dens=.4)
    for px in(-1.2,4.8):   # hekpijlers bij de ingang
        c=np.array([px,-19.,0.]);box(c+Z*1.05,tan(0),rad(0),Z,.8,.8,2.1,BRICK,skip='z-');box(c+Z*2.18,tan(0),rad(0),Z,1.0,1.0,.16,CONCRETE)
        box(c+Z*2.45,tan(0),rad(0),Z,.24,.24,.36,WARM,dens=.6);box(c+Z*2.66,tan(0),rad(0),Z,.34,.34,.06,METAL)

def bezier(p,n=18):
    t=np.linspace(0,1,n+1)[1:,None];p=np.array(p,float)
    return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def logo():
    """Het U-logo uit site/u.svg als lichtreclame, gebogen langs de kop."""
    from shapely.geometry import Polygon,box as sb
    from shapely.ops import triangulate
    a=[[8,1],[20,1],[14.9,27.1]];a+=bezier([a[-1],[12.4,39.9],[30.1,39.9],[32.6,27.1]]).tolist()
    a+=[[35.1,14.6],[48.5,9.2],[44.6,29]];a+=bezier([a[-1],[39.8,53.8],[-2.2,53.8],[2.8,28]]).tolist()
    b=[[37.8,1],[50,1],[49,6],[35.6,11.5]]
    H=5.0;s=H/48;zc=30.5;A0=radians(7)
    tris=[];sides=[]
    def put(q,r):
        t=A0+(q[0]-26)*s/R;return r*rad(t)+Z*(zc-(q[1]-24)*s)
    r0,r1=R+.12,R+.42
    for poly in(a,b):
        P=Polygon(poly)
        for i in range(52):
            g=P.intersection(sb(i,-5,i+1,60))
            for part in getattr(g,'geoms',[g]):
                if part.geom_type!='Polygon' or part.area<1e-4:continue
                for t in triangulate(part):
                    if part.buffer(1e-6).contains(t.representative_point()) and part.intersection(t).area>.98*t.area:
                        tris.append([put(q,r1) for q in list(t.exterior.coords)[:3]])
        pts=np.array(P.exterior.coords)
        fine=[p+(q-p)*k/6 for p,q in zip(pts[:-1],pts[1:]) for k in range(6 if np.linalg.norm(q-p)>3 else 1)]+[pts[-1]]
        ccw=P.exterior.is_ccw
        for p,q in zip(fine[:-1],fine[1:]):sides.append([put(p,r0),put(q,r0),put(q,r1),put(p,r1)])
    return np.array(tris),np.array(sides)
def build():
    """Alleen wat de foto niet laat zien: uitbouw, dakrand, hek en mast. De gevel zelf komt uit de foto."""
    turret()
    for k,c in enumerate(charts):charts[k]=(c[0]*[1,1,.952],*c[1:])
    head()
    return [c for c in charts if c[3]!=HEAD]
