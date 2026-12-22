"""Bouwt de gevel als een plat vlak op 160 pixels per meter.
Vorm, kleur, ramen en beton komen uit de verscherpte foto; de bakstenen worden steen voor steen getekend.
s = gevelvak (30 graden = 4 m), rij = plek op het profiel van beneden naar boven."""
import sys,numpy as np,cv2
from math import *
import foto as F
D=160;BW=4.0;S0,S1=-3.0,3.5
u1=F.unpack(np.load('/tmp/w/cam1.npy'));ph=u1['ph'];ap=u1['ap'];CAM=u1['c'];wz=u1['z'];ww=u1['w'];R=F.R
# profiel van onder naar boven: soort (V = veelhoek, C = cirkel), straal, hoogte
PROFIEL=[('V',0,1.6),('V',0,22.883),('C',7.872,22.883),('C',7.872,22.965),('C',7.765,22.972),('C',7.765,24.12),('C',7.872,24.134),('C',7.872,24.645),('C',R,24.66),('C',R,35.70),('C',7.80,35.72),('C',7.80,35.86),('C',7.67,35.87),('C',7.67,36.62)]
LEN=[]
for (k0,r0,z0),(k1,r1,z1) in zip(PROFIEL[:-1],PROFIEL[1:]):LEN.append(max(hypot((r1 if k1=='C' else 7.39)-(r0 if k0=='C' else 7.39),z1-z0),1/D) if not(k0=='V' and k1=='C') else .5)
CUM=np.r_[0,np.cumsum(LEN)];TOT=CUM[-1];W=int(round((S1-S0)*BW*D));H=int(round(TOT*D))
def straal(k,r,s):
    if k=='C':return np.full(np.shape(s),float(r))
    x=(s-np.floor(s)-.5)*2*ap*tan(radians(15));return np.hypot(ap,x)
def hoek(k,s):
    if k=='C':return ph+s*radians(30)
    f=np.floor(s);x=(s-f-.5)*2*ap*tan(radians(15));return ph+(f+.5)*radians(30)+np.arctan2(x,ap)
def punt(s,l):
    """s en l (afstand langs het profiel) naar een punt in de ruimte."""
    s,l=np.broadcast_arrays(np.asarray(s,float),np.asarray(l,float));i=np.clip(np.searchsorted(CUM,l,side='right')-1,0,len(LEN)-1);out=np.zeros(s.shape+(3,))
    for j in np.unique(i):
        m=i==j;t=((l[m]-CUM[j])/LEN[j])[:,None];q=[]
        for k,r,z in(PROFIEL[j],PROFIEL[j+1]):
            rr,a=straal(k,r,s[m]),hoek(k,s[m]);q.append(np.stack([rr*np.sin(a),-rr*np.cos(a),np.full(rr.shape,z)],-1))
        out[m]=q[0]*(1-t)+q[1]*t
    return out
def l_van_z(z):
    if z<=PROFIEL[0][2]:return 0.
    if z>=PROFIEL[-1][2]:return TOT
    for j,((k0,r0,z0),(k1,r1,z1)) in enumerate(zip(PROFIEL[:-1],PROFIEL[1:])):
        if z0<=z<=z1 and z1>z0:return CUM[j]+LEN[j]*(z-z0)/(z1-z0)
rij=lambda z:H-1-int(round(l_van_z(z)*D));kol=lambda s:int(round((s-S0)*BW*D))
sas=S0+(np.arange(W)+.5)/D/BW;las=TOT-(np.arange(H)+.5)/D
zas=np.interp(las,CUM,[p[2] for p in PROFIEL])
def uitrol(img,ox,oy,S,ds=0.):
    out=np.zeros((H,W,3),img.dtype)
    for y in range(0,H,800):
        s,l=np.meshgrid(sas+ds,las[y:y+800]);q=F.proj(punt(s,l).reshape(-1,3),CAM);n=s.shape
        out[y:y+800]=cv2.remap(img,((q[:,0]-ox+.5)*S-.5).reshape(n).astype('f'),((q[:,1]-oy+.5)*S-.5).reshape(n).astype('f'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return out
lin=lambda c:(np.asarray(c,'f4')/255)**2.2
srgb=lambda c:np.clip(np.round(np.clip(c,0,1)**(1/2.2)*255),0,255).astype('u1')
def ruis(h,w,schalen,rng):
    """Ruis met een paar schalen (in pixels), gemiddeld 0 en spreiding 1."""
    o=np.zeros((h,w),'f4')
    for sc,g in schalen:
        n=rng.standard_normal((int(h/sc)+3,int(w/sc)+3)).astype('f4');o+=g*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC if sc>1 else cv2.INTER_NEAREST)
    return o/np.sqrt(sum(g*g for _,g in schalen))
LAAG=10                     # pixels per steenlaag (6,25 cm)
def metselwerk(h,w,rng,rol=(),dx=0):
    """Halfsteens wildverband: per pixel steenkleur (3 factoren) en de vorm van voeg en steenrand.
    rol: vakken (x0,x1,y0,y1) met een rollaag van staande stenen boven een raam."""
    f=np.ones((h,w,3),'f4');voeg=np.zeros((h,w),'f4');licht=np.ones((h,w),'f4')
    prof=np.array([1.,.93,.965,1.,1.,1.,1.,1.02,.97,.98],'f4')        # van boven naar onder binnen een laag
    vb=np.array([1.,.72,.06,0,0,0,0,0,0,.10],'f4')
    x=np.arange(w)
    def tint(n):
        t=np.exp(rng.normal(0,.125,n));k=rng.random(n);c=np.ones((n,3))
        d=k<.13;t[d]*=rng.uniform(.58,.80,d.sum());o=(k>.13)&(k<.27);c[o]*=[.80,.96,1.13];t[o]*=1.08       # BGR
        p=(k>.27)&(k<.40);c[p]*=[1.07,.93,.95];l=k>.93;t[l]*=1.22;c[l]*=[.95,1.0,1.02]
        return (c*t[:,None]).astype('f4')
    n=h//LAAG+2
    for j in range(n):
        y0=j*LAAG
        if y0>=h:break
        L=np.where(rng.random(w//12+40)<.36,17,34).astype(float);e=np.cumsum(L)-rng.uniform(20,80)-40;e=e[e<w+60]
        b=np.searchsorted(e,x,side='right');T=tint(len(e)+2);c=T[b]
        lo=np.r_[-99,e][b];hi=np.r_[e,w+99][np.minimum(b,len(e))];dl=x-lo;dr=hi-x
        st=np.clip(1.25-np.minimum(dl,dr+.0),0,1).astype('f4')          # stootvoeg
        y1=min(h,y0+LAAG);m=y1-y0
        f[y0:y1]=c[None];voeg[y0:y1]=np.maximum(vb[:m,None],st[None]);licht[y0:y1]=prof[:m,None]
        licht[y0:y1]*=np.where((dl<2.4)[None],1.035,1)*np.where((dr<2.)[None],.95,1)
    for x0,x1,y0,y1 in rol:
        x0,x1,y0,y1=max(x0,0),min(x1,w),max(y0,0),min(y1,h)
        if x1<=x0 or y1<=y0:continue
        k=(np.arange(x1-x0)//10);T=tint(k.max()+1);u=np.arange(x1-x0)%10
        f[y0:y1,x0:x1]=T[k][None];v=np.where(u==0,1.,np.where(u==1,.5,0)).astype('f4');voeg[y0:y1,x0:x1]=v[None];licht[y0:y1,x0:x1]=1
        voeg[y0:min(y0+2,y1),x0:x1]=.8
    # onregelmatig gebakken randen en korrel
    g=ruis(h,w,[(1,1.),(2.3,1.),(5,.7)],rng);f*=(1+.060*g)[...,None]
    voeg=np.clip(voeg*(1+.35*ruis(h,w,[(3,1.),(9,1.)],rng)),0,1)
    schaduw=np.zeros((h,w),'f4');schaduw[1:]=voeg[1:]*0
    return f,voeg,licht
def steen(veld,rng,rol=(),mortel=1.22,contrast=1.):
    """veld: lineaire kleur (BGR) van de muur zonder stenen; geeft de muur met stenen terug."""
    h,w=veld.shape[:2];f,voeg,licht=metselwerk(h,w,rng,rol)
    f=f**contrast;f/=f.mean((0,1));gr=veld@np.array([.1,.6,.3],'f4')
    grijs=gr[...,None]*np.array([.80,.95,1.10],'f4')*mortel
    m=.55*grijs+.45*veld*mortel
    o=veld*f*licht[...,None]*(1-voeg[...,None])+m*voeg[...,None]
    # schaduw van de steen boven de voeg
    s=np.zeros((h,w),'f4');s[:-1]=voeg[1:];o*=(1-.16*np.clip(s-voeg,0,1))[...,None]
    k=cv2.blur(veld@np.array([.1,.6,.3],'f4'),(161,161))/np.maximum(cv2.blur(o@np.array([.1,.6,.3],'f4'),(161,161)),1e-4)
    return o*k[...,None]
def veldkleur(c,m,sig,ds=8):
    """Vloeiende muurkleur zonder ramen: gewogen vervaging, met een bredere als er weinig muur in de buurt is."""
    h,w=c.shape[:2];C=cv2.resize(c,(w//ds,h//ds),interpolation=cv2.INTER_AREA);M=cv2.resize(m,(w//ds,h//ds),interpolation=cv2.INTER_AREA);o=None
    for k in(1,3,9,27):
        g=lambda x:cv2.GaussianBlur(x,(0,0),sig*k/ds,borderType=cv2.BORDER_REPLICATE)
        q=g(C*M[...,None])/np.maximum(g(M),1e-5)[...,None];q=q.astype('f4');b=np.clip(g(M)*3,0,1)[...,None]
        if o is None:o,a=q*b,b
        else:o=o+(1-a)*q*b;a=a+(1-a)*b
    return cv2.resize(o/np.maximum(a,1e-4),(w,h),interpolation=cv2.INTER_CUBIC)
def zacht(m,p=1.):return cv2.GaussianBlur(m.astype('f4'),(0,0),p)
def lees_foto1():
    """Verscherpte foto 1; de zwaarste bewerking alleen waar de toren staat."""
    b=cv2.imread('/tmp/w/sr/uit/foto1_plk.png')
    try:
        a=cv2.imread('/tmp/w/sr/uit/foto1_atd.png');x,y=185*4,85*4;h,w=a.shape[:2];m=np.zeros((h,w),'f4');m[12:-12,12:-12]=1;m=cv2.blur(m,(23,23))[...,None]
        b[y:y+h,x:x+w]=np.round(a*m+b[y:y+h,x:x+w]*(1-m));print('foto1: beste bewerking')
    except Exception:print('foto1: snelle bewerking')
    return b
VENSTER=[(.51,wz[1],wz[0]+.062),(.51,wz[3],wz[2]+.065),(.515,wz[5],wz[4]+.115),(.52,wz[7],wz[6]+.115),(1.16,1.0,wz[8]+.05)]
def bouw_gevel(foto):
    rng=np.random.default_rng(11);A=uitrol(foto,0,0,4)
    cL=kol(-2);A[:,:cL]=A[:,kol(-1)-cL:kol(-1)];cR=kol(1.78);q=slice(rij(24.70),rij(22.2));A[q,cR:]=A[q][:,cR-int(BW*D)+np.arange(W-cR)%int(BW*D)]
    y=rij(24.645);A[y-12:y+11]=A[y+11:y+14].mean(0,keepdims=True)
    AL=lin(A);muur=np.ones((H,W),'f4');rol=[]
    def weg(x0,x1,z0,z1,v=0.):muur[max(rij(z1),0):rij(z0),max(int(x0),0):int(x1)]=v
    for k in range(-3,2):
        cx=(k+.5-S0)*BW*D-3
        for j,(w,z0,z1) in enumerate(VENSTER):
            weg(cx-w*D,cx+w*D,z0,z1);weg(cx-(w+.13)*D-3,cx+(w+.13)*D-3,z0-.125,z0+.01)
            if j<4:rol.append((int(cx-w*D)-6,int(cx+w*D)+6,rij(z1)-34,rij(z1)))
    # rand tussen steen en beton onder de raamband, op kleur gezocht
    y0,y1=rij(22.88),rij(21.9);c=cv2.GaussianBlur(A[y0:y1].astype('f4'),(0,0),3);sat=(c[...,2]-c[...,0])/(c.sum(2)+30)
    b=cv2.morphologyEx((sat>.085).astype('u1'),cv2.MORPH_OPEN,np.ones((9,25),'u1'));grens=np.zeros(W)
    vol=cv2.blur(b.astype('f4'),(9,1));vol=np.stack([vol[min(i,vol.shape[0]-1):min(i+14,vol.shape[0])].mean(0) for i in range(vol.shape[0]-14)])
    y9=rij(22.42)-y0
    for x in range(W):
        v=np.flatnonzero(vol[y9:,x]>.93);grens[x]=y9+(v[0] if len(v) else 14)
    g2=np.array([np.median(grens[max(0,x-14):x+15]) for x in range(W)]);mid=np.median(g2);g2=np.where(abs(g2-mid)>26,mid,g2)-2
    for x in range(W):muur[y0:y0+int(g2[x])+1,x]=0
    muur[rij(24.80):rij(22.88)]=0;kop=slice(0,rij(24.645));muur[kop]=1;muur[rij(22.30):,kol(1.97):]=1
    los=muur.copy();los[rij(24.98):rij(24.60)]=0;los[:rij(35.35)]=0                    # hier zie je op de foto beton of lucht, dus niet meetellen voor de kleur
    los[rij(22.5):rij(21.95)]*=.3;los[:,kol(1.80):][:rij(21.6)]=0;los[:,kol(1.98):]=0;los[:rij(29.5),:kol(-1.80)]=0;los[:rij(30.),kol(1.70):]=0;los=cv2.erode(los,np.ones((13,13)))
    B=cv2.medianBlur(A,37);V=veldkleur(lin(B),los,26)
    m=np.arange(W)<cL;V[:,:cL]=V[:,cL:2*cL][:,::-1]
    V[:rij(35.4)]=V[rij(35.4)]*np.linspace(.90,1,rij(35.4))[:,None,None]
    # verticale naden bij de hoeken, gemiddeld over de hoogte zodat alleen de lijn overblijft
    G=(AL@np.array([.1,.6,.3],'f4'))/(V@np.array([.1,.6,.3],'f4'));naad=np.ones((H,W),'f4')
    r0,r1=rij(22.25),rij(4.9);Q=cv2.blur(np.clip(G[r0:r1],.1,1.8),(1,321))
    Q=cv2.blur(Q,(1,321))
    for k in(-2,-1,0,1,2):
        x0,x1=kol(k)-88,kol(k)+72
        if k==2:x1=kol(k)+10
        q=Q[:,x0:x1];q=q/np.median(q,1,keepdims=True);t=np.arange(x0,x1);w=np.clip(np.minimum(t-x0,x1-1-t)/14.,0,1);q=cv2.GaussianBlur(q,(0,0),1.3);q=np.where(q<.86,q-.02,1+(q-1)*.45);naad[r0:r1,x0:x1]=1+(q-1)*w
    naad[rij(22.88):r0]=naad[r0+3];naad[:,:kol(-2)-72]=1;q=naad[:,kol(-1)-88:kol(-1)+72];x0=kol(-3)-88;naad[:,0:72]=q[:,-72:]
    # kleurverschillen tussen de meetpunten in: verwering
    pat=ruis(H,W,[(26,.6),(70,1.),(190,.8)],rng);streep=cv2.resize(rng.standard_normal((H//420+3,W//7+3)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
    V=V*(1+.050*pat+.028*streep)[...,None]*(1+np.array([-.02,0,.02],'f4')*ruis(H,W,[(120,1.)],rng)[...,None])
    M=steen(V.astype('f4'),rng,rol,contrast=.80)*naad[...,None]
    # niet-steen: foto, met een fijne korrel zodat beton geen plastic wordt
    N=AL*(1+.035*ruis(H,W,[(1,1.),(2.6,1.)],rng)+.03*ruis(H,W,[(9,1.),(30,1.)],rng))[...,None]
    N[:,:cL]*=np.clip(V[:,:cL].mean((0,1))/V[:,kol(-1)-cL:kol(-1)].mean((0,1)),.4,1.2)
    # vitrage en lichte ruiten temperen, kozijnen blijven licht
    ruit=np.zeros((H,W),'u1');l8=(cv2.GaussianBlur(A,(0,0),1)@np.array([.1,.6,.3]))
    for k in range(-3,2):
        cx=int((k+.5-S0)*BW*D-3)
        for j,(w,z0,z1) in enumerate(VENSTER):y0_,y1_,x0_,x1_=rij(z1),rij(z0),cx-int(w*D),cx+int(w*D);ruit[y0_:y1_,x0_:x1_]=(l8[y0_:y1_,x0_:x1_]>118)
    ruit=cv2.morphologyEx(ruit,cv2.MORPH_OPEN,np.ones((21,21),'u1'));rz=zacht(ruit,1.2)[...,None];N=N*(1-rz)+(.30*N+.045+.05*ruis(H,W,[(60,1.),(200,1.)],rng)[...,None]*N)*rz
    m=zacht(muur,.9)[...,None];O=M*m+N*(1-m)
    # lijst, borstwering en afdekband bovenaan
    beton=np.array([.44,.60,.70],'f4');k=1+.05*ruis(H,W,[(2,1.),(12,1.),(60,1.4)],rng)[...,None]
    l0,l1=rij(35.71),rij(35.865);O[l1:l0]=(beton*k[l1:l0])*np.linspace(1.04,.90,l0-l1)[:,None,None];O[l0:l0+9]*=np.linspace(.22,.85,9)[:,None,None];O[l1-3:l1]*=.55
    d=rij(36.52);O[:d]=(beton*.62*k[:d]);O[d:d+5]*=np.linspace(.35,.9,5)[:,None,None]
    y=rij(24.645);O[y-6:y]*=np.linspace(1,.75,6)[:,None,None]
    return O.astype('f4'),muur,V
if __name__=='__main__':
    foto=lees_foto1();O,muur,V=bouw_gevel(foto);np.save('/tmp/w/gevel.npy',O.astype('f2'));cv2.imwrite('/tmp/w/gevel.png',srgb(O));print(O.shape,W,H)
