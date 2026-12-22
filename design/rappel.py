"""Articulated abseilers. Local frame = outward, near side, vertical. Units in metres."""
import numpy as np
from math import sin,cos,pi,tau,sqrt
from functools import lru_cache

X,Y,Z=np.eye(3)
def unit(v):
 return v/np.linalg.norm(v)
def ease(x):
 x=min(1.,max(0.,x))
 return x*x*(3-2*x)
def bend(p,q,guide,l1,l2):
 d=q-p
 r=np.linalg.norm(d)
 u=d/r
 n=unit(guide-u*(u@guide))
 a=(l1*l1-l2*l2+r*r)/(2*r)
 return p+a*u+sqrt(max(.001,l1*l1-a*a))*n

@lru_cache(None)
def facets(rows,k):
 a=np.arange((rows-1)*k)
 b=a-(a%k)+((a+1)%k)
 return np.column_stack((a,b,b+k,a,b+k,a+k)).ravel()
@lru_cache(None)
def trig(k):
 a=np.arange(k)*tau/k
 return np.cos(a)[:,None],np.sin(a)[:,None]

class Mesh:
 def __init__(self):
  self.parts=[]
 def tube(self,p,q,profile,m,side=Y,k=12):
  # Shaped cross sections, with vertex normals following the cloth surface.
  axis=q-p
  w=unit(axis)
  u=side-(side@w)*w
  if u@u<.001:u=X-(X@w)*w
  u=unit(u);v=np.cross(w,u)
  c,s=trig(k)
  spec=np.asarray(profile)
  a,b=spec[:,1,None,None],spec[:,-1,None,None]
  mid=p+spec[:,0,None,None]*axis
  pt=mid+a*(c*u)+b*(s*v)
  nn=(c*u)/a+(s*v)/b
  tangent=pt[np.minimum(np.arange(len(spec))+1,len(spec)-1)]-pt[np.maximum(np.arange(len(spec))-1,0)]
  nn-=w*((nn*tangent).sum(2)/(tangent@w))[:,:,None]
  nn/=np.linalg.norm(nn,axis=2,keepdims=True)
  d=np.zeros((len(spec),k,9),'f');d[:,:,:3]=pt;d[:,:,3:6]=nn;d[:,:,6]=spec[:,0,None];d[:,:,7]=np.arange(k)/k;d[:,:,8]=m
  self.parts.append((d.reshape(-1,9),facets(len(spec),k)))
 def line(self,p,q,r,m,k=7):
  self.tube(p,q,[(0,r),(1,r)],m,k=k)
 def oval(self,p,rx,ry,rz,m,axis=Z,side=Y):
  self.tube(p-rz*axis,p+rz*axis,[(.5+.499*sin(i*pi/8),ry*max(.035,cos(i*pi/8)),rx*max(.035,cos(i*pi/8))) for i in range(-4,5)],m,side)
 def finish(self,origin,basis):
  a,idx=zip(*self.parts)
  mat=np.vstack(a)
  mat[:,:3]=mat[:,:3]@basis+origin
  mat[:,3:6]=mat[:,3:6]@basis
  return mat[np.concatenate([i+n for n,i in zip(np.cumsum([0]+[len(p) for p in a]),idx)])]

# Each interval is a planted step or a short push away from the wall.
# The two routes have different take-off times and different landing heights.
def motion(t,left):
 if left:
  route=[(.94,.56,0),(.66,.49,0),(1.43,2.38,.49),(.75,.53,0),(.68,.57,0),(1.6,2.88,.69),(.78,.47,0),(.82,.59,0),(1.43,2.53,.54),(.61,.49,0),(1.56,2.91,.73),(.73,.58,0),(1.5,2.69,.55),(1.46,2.55,.61),(1.5,2.7,.64)]
 else:
  route=[(.83,.53,0),(1.67,2.98,.65),(.83,.56,0),(.68,.54,0),(1.43,2.6,.59),(.72,.49,0),(1.59,2.83,.48),(.82,.61,0),(.7,.57,0),(1.56,2.82,.64),(.73,.56,0),(1.54,2.78,.65),(.63,.5,0),(1.55,2.76,.66),(1.44,2.62,.54)]
 z=38.69
 for j,(dur,drop,h) in enumerate(route):
  if t<=dur:break
  t-=dur;z-=drop
 p=min(1,max(0,t/dur))
 # Constant through-speed near the keys. The harness accelerates into a drop.
 f=.34*p+.66*ease(p) if h else .78*p+.22*ease(p)
 b=sin(pi*p)
 push=h*b**1.45
 flex=b*b if not h else 0
 return z-drop*f, p, j, push, flex, drop, h

def athlete(a,time):
 left=a<0
 sec=(time-(12.73 if left else 11.08))%18
 # On approach the climber traverses around the far side of the curved facade.
 anchorA=a
 approach=ease((sec-16.5)/1.5) if sec>15 else 1.
 a+=(-1 if left else 1)*.86*(1-approach)
 out=np.array([sin(a),-cos(a),0])
 near=np.array([cos(a),sin(a),0])* (1 if left else -1)
 basis=np.stack([out,near,Z])
 m=Mesh();ln=m.line;oval=m.oval;tube=m.tube

 alt,p,j,push,flex,drop,h=motion((.81*sec+.19*max(0.,sec-7.)*1.82) if sec<15 else 0,left)
 if sec>=15:alt=38.69-.04*(1-approach)
 active=sec<15 or sec>16.5
 wave=sin(sec*3.48+.65)
 drift=.09*sin(sec*1.72)+.036*sin(sec*3.1)
 if sec>15:drift=.0
 wall=7.65-.15*ease((24.4-alt)/2)
 # Allow for the ledges below the windows.
 lip=.145*ease((1.1-abs(alt-24.65))/.72)+.225*ease((1.-abs(alt-22.58))/.71)
 gap=.906+push-.089*flex+.012*wave
 radius=wall+gap+lip

 origin=radius*out+Z*alt+near*drift
 anchor=np.array([8.35-radius,-drift,40.18-alt])
 actual=(8.35*np.array([sin(anchorA),-cos(anchorA),0])+40.18*Z-origin)@basis.T
 if not active:
  for i in range(2):
   line=(origin+actual@basis)+i*.046*near
   ln(line,line-37*Z,.011,24 if i else 23)
  return m.finish(np.zeros(3),np.eye(3))
 phase=sec*3.2+(0 if left else 1.65)
 jump=push/.7
 # The waist carries the load. Upper body stays upright relative to the legs.
 lean=.565+.112*jump+.084*sin(phase)-.077*flex
 U=X*sin(lean)+Z*cos(lean)
 F=-X*cos(lean)+Z*sin(lean)
 pelvis=.008*Z
 shoulder=.537*U+.061*F
 chest=.32*U+.02*F
 jacket=16 if left else 25
 oval(pelvis,.149,.174,.133,15,U)
 tube(pelvis,shoulder,[(-.07,.132,.11),(.14,.156,.147),(.21,.149,.137),(.29,.168,.146),(.34,.159,.139),(.51,.176,.151),(.79,.2,.149),(.9,.208,.137),(1.,.181,.119),(1.09,.098,.083)],jacket,k=20)
 # Folded hood, neck, jaw, cheek, nose, wraparound glasses and helmet.
 oval(shoulder-.113*F-.034*U,.084,.144,.123,jacket,U)
 ln(shoulder,shoulder+.155*U,.071,15)
 look=.32+.215*sin(1.87*sec)-.15*jump
 V=Z*cos(look)-X*sin(look);front=-X*cos(look)-Z*sin(look)
 head=shoulder+.176*U+.068*F+.022*V
 def face(x,y,z):return head+x*front+y*Y+z*V
 oval(head,.112,.091,.132,17,V)
 oval(face(.041,0,-.061),.075,.078,.073,17,V)
 oval(face(.112,0,-.032),.023,.022,.025,17,V)
 oval(face(-.043,0,.008),.091,.102,.107,15,V)
 oval(face(.077,0,.003),.049,.101,.034,18,V)
 for d in [-1,1]:
  oval(face(-.002,d*.09,-.032),.023,.012,.032,17,V)
  ln(face(-.047,d*.092,.049),face(.033,d*.074,-.117),.009,15)
  ln(face(.033,d*.074,-.117),face(.04,0,-.128),.009,15)
  ln(face(.072,d*.075,.045),face(.033,d*.074,-.117),.007,15)
 tube(face(0,0,.022),face(0,0,.165),[(0,.111,.139),(.18,.122,.151),(.52,.118,.141),(.82,.093,.113),(.96,.051,.056),(1,.006,.007)],19,k=20)
 oval(face(.012,0,.028),.161,.126,.018,15,V)
 oval(face(.012,0,.04),.162,.126,.014,19,V)
 for i in [-1,0,1]:
  oval(face(.057*i,.116-.013*abs(i),.085),.02,.009,.009,15,V)
 # Harness, webbing, steel buckles and belay device.
 for d in (-1,1):
  strap=shoulder-.087*F+d*.132*Y
  ln(strap,.112*U-.088*F+d*.123*Y,.021,15)
  ln(strap,shoulder+.088*F+d*.118*Y,.022,15)
  ln(shoulder+.088*F+d*.118*Y,.09*U+.113*F+d*.102*Y,.019,20)
  ln(.1*U+d*.156*Y,.07*U+d*.16*Y,.027,21)
 tube(.032*U,.139*U,[(0,.182,.164),(.17,.18,.163),(.89,.18,.162),(1,.18,.156)],20)
 tube(.066*U,.105*U,[(0,.185,.165),(1,.185,.165)],15)
 belay=.18*F+.123*U+.03*Y
 ln(belay,.108*U+.127*F,.019,21)
 oval(belay,.036,.038,.057,21,U)
 # Resolve knee bends from fixed contact points. During hops both boots leave
 # the masonry, then the leading foot touches down before the trailing foot.
 for d in (-1,1):
  lead=d*(1 if j%2==0 else -1)
  hip=pelvis+.095*d*Y
  if h:
   shift=(.232*lead*(1-2*ease(p))+.055)+(.128*d-.156)*sin(pi*p)
   dx=.778+(.03-.085*d)*sin(pi*p)**2
   lift=sin(pi*p)**2
  else:
   shift=.055+.232*lead*(1-2*ease(p))+.78*drop*(p-ease(p))
   lift=sin(pi*p)**2*(1 if lead>0 else 0)
   dx=gap-.128-.117*lift
  ankle=-dx*X+d*(.18+.045*cos(phase+d))*Y+Z*shift
  knee=bend(hip,ankle,Z+.19*d*Y,.45,.432)
  tube(hip,knee,[(-.13,.089),(.08,.123),(.24,.116),(.55,.103),(.75,.087),(.85,.093),(.95,.084),(1.07,.071)],15)
  tube(hip+.22*(knee-hip),hip+.36*(knee-hip),[(0,.123),(1,.12)],20)
  oval(hip+.295*(knee-hip)+d*.112*Y,.031,.013,.024,21)
  ln(hip+.285*(knee-hip)+d*.105*Y,.092*U+.168*d*Y,.021,15)
  oval(knee,.09,.082,.084,22)
  tube(knee,ankle,[(-.08,.068),(.08,.084),(.235,.092),(.39,.085),(.72,.061),(.8,.067),(.84,.057),(.89,.065),(1,.051)],15)
  tilt=lift*(.24+.32*d)
  toe=cos(tilt)*Z+sin(tilt)*X
  sole=-X*cos(tilt)+Z*sin(tilt)
  oval(ankle+.063*toe+.033*sole,.083,.061,.14,22,toe)
  oval(ankle+.061*toe+.107*sole,.024,.065,.149,15,toe)
  ln(ankle+.139*toe,ankle+.06*X,.038,22)
  oval(ankle+.055*Y*d,.041,.018,.046,15)
 # Natural two-hand rappel. The guiding hand follows the tensioned line.
 for d in (-1,1):
  sh=shoulder+d*.193*Y+.02*d*sin(phase)*F
  if d<0:
   grip=belay+unit(actual-belay)*(.392+.039*sin(phase+.2))
   elbow=bend(sh,grip,-Y-.74*Z-.21*X,.307,.308)
  else:
   grip=.211*X+.239*Y+Z*(-.048+.036*sin(phase))
   elbow=bend(sh,grip,X+.49*Y,.311,.322)
  oval(sh,.098,.091,.095,jacket,U)
  tube(sh,elbow,[(-.08,.081),(.19,.095),(.37,.088),(.57,.085),(.68,.077),(.75,.082),(.89,.072),(1.07,.068)],jacket)
  tube(sh+.21*(elbow-sh),sh+.318*(elbow-sh),[(0,.097),(1,.094)],20)
  oval(elbow,.074,.071,.071,jacket)
  tube(elbow,grip,[(-.03,.069),(.18,.078),(.32,.08),(.44,.07),(.68,.053),(.74,.058),(.84,.05),(.89,.046)],jacket)
  ln(elbow+.771*(grip-elbow),grip,.05,15)
  oval(grip,.061,.049,.073,22)
  oval(grip+.027*Z+.04*Y,.037,.026,.037,15)
  if d>0:brake=grip
 for i in range(2):
  offset=i*(-.046*Y+.018*X)
  mat=23 if i==0 else 24
  if approach<1:
   tail=actual+offset
   for k in range(1,13):
    f=k/12
    tip=actual+offset-f*36*Z+(brake-actual+Z*actual[2])*ease(approach*1.35)*min(f*10,1)
    ln(tail,tip,.011,mat);tail=tip
   # The two lines follow the outer edge until the athlete is underneath the anchor.
   last=actual+offset
   for k in range(1,13):
    f=k/12
    angle=(1-f)*(anchorA-a)
    q=np.array([cos(angle)*(8.35*(1-f)+radius*f)-radius,(-1 if not left else 1)*sin(angle)*8.35,(1-f)*(40.18-alt)])+belay*f+offset
    ln(last,q,.012,mat);last=q
  else:ln(actual+offset,belay+offset,.012,mat)
  prev=belay+offset
  for q in [belay-.032*X+.16*Y-.068*Z, brake,brake-.27*Z+.009*X]:
   ln(prev,q+offset,.011,mat);prev=q+offset
  if approach<1:continue
  for k in range(1,17):
   f=k/16.
   q=brake+offset-Z*(.27+2*k)+(.25*sin(2.4*sec-7*f)*X+.2*sin(2.8*sec-5*f)*Y)*min(1,f*4)
   ln(prev,q,.011,mat);prev=q
 return m.finish(origin,basis)
