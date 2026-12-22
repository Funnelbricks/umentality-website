"""Loop for Umentality. Run from repository root with Python, ModernGL EGL, numpy, opencv, ffmpeg."""
import moderngl as gl,numpy as np, cv2,subprocess,sys,time
from math import *
cv2.setNumThreads(2)
W,H=1920,1440
S=1.5
ctx=gl.create_standalone_context(backend='egl')
fb=ctx.simple_framebuffer((int(W*S),int(H*S)),components=3)
fb.use()
sky=cv2.imread('design/sky.jpg')
tex=ctx.texture((sky.shape[1],sky.shape[0]),3,np.ascontiguousarray(sky[::-1,:,::-1]).tobytes());tex.use(0);tex.build_mipmaps()
bg=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,.999,1.);}
""",fragment_shader="""#version 330
in vec2 uv;out vec4 col;uniform sampler2D sky;uniform float t;
void main(){
vec2 p=uv*vec2(.883,.96)+vec2(.075+.049*sin(t),.012+.011*cos(t));
float a=texture(sky,p).g;
col=vec4(vec3(.94,.978,1.)*a*.97+.205*smoothstep(.03,.34,a),1);
}""")
back=ctx.vertex_array(bg,[])
prog=ctx.program(vertex_shader="""#version 330
in vec3 pos; in vec3 norm;in vec2 tc;in float mat;
out vec3 v,n;out vec2 uv;flat out int m;
uniform vec3 cam,side,up,forward; uniform float zoom;
void main(){
v=pos;n=norm;uv=tc;m=int(mat+.5);
vec3 dir=pos-cam;float w=dot(dir,forward);
gl_Position=vec4(dot(dir,side)*1.5*zoom+w*.184,dot(dir,up)*2.*zoom,w*1.001-1.,w);
}
""",fragment_shader="""#version 330
in vec3 v,n;in vec2 uv;flat in int m;out vec4 col;
uniform vec3 cam; uniform sampler2D surface;
float hash(vec2 p) {vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
void main(){
vec3 nn=normalize(n);vec3 eye=normalize(cam-v);
float edge=pow(1.-abs(dot(eye,nn)),3.);
float a=atan(v.x,-v.y);float z=v.z;
vec2 c=uv;
vec3 f=texture(surface,c*vec2(.124,.17)).rgb;
float dir=dot(nn,vec3(.86,-.25,.44));
float li=clamp(.24+dir*.56+edge*.45+nn.z*.26,.08,1.6);
float spec=pow(max(0.,dot(reflect(-eye,nn),normalize(vec3(.86,.43,.33)))),9.);
float l=.025;float neon=0.;
float shine=0.;
if(m==1||m==2){
 vec2 b=c*vec2(3.92,10.);
 b.x+=.5*mod(floor(b.y),2.);
 float rnd=hash(floor(b));
 vec2 d=min(fract(b),1.-fract(b));
 float joint=1.-smoothstep(.043,.13,min(d.x*2.7,d.y));
 float streak=texture(surface,c*vec2(.75,.018)).g;
 float patina=texture(surface,c*vec2(.06,.046)).b;
 float grain=f.r-.5;
 float diffuse=.105+.092*rnd+.15*grain+.105*joint+.18*(patina-.5)+.1*(streak-.5);
 l=diffuse*(.24+.9*li+.12*spec)+.045*edge+.022*spec;
 l*=.66+.34*smoothstep(.0,.48,abs(z-38.25));
 l*=.48+.52*smoothstep(0.,.42,abs(z-24.6));
 if(m==1){
 float led=exp(-abs(z-38.36)*3.)+.7*exp(-abs(z-24.75)*3.);
 vec2 k=vec2((a+.035)*7.65,z-31.65); k.x-=.19*k.y;
 float distU = k.y<-.24 ? abs(length(k+vec2(0.,.24))-1.61):abs(abs(k.x)-1.61);
 distU=max(distU,k.y-2.27);
 float distLogo=max(distU-.51,-k.x-2.2);
 if(k.x>.5)distLogo=max(distLogo,.122-abs(k.y-.47*k.x-.51));
 float br=step(0.,-distLogo);
 float rad=exp(-abs(distLogo)*2.4);
 neon=led*(.28+grain*.19)+rad*(.29+grain*.42)+br*.68;
 shine=br*.16;
 if(br>.5)l=.06;
 }
 if(m==2)l*=.77;
}
if(m==3)l=(.33+f.r*.23+.17*(f.g-.5))*li;
if(m==4)l=.035+.10*li+.10*spec+.045*edge;
if(m==5)l=.016+.04*li+.04*spec+.025*edge;
if(m==6){
 float w=hash(floor(uv));
 float r=texture(surface,vec2(uv.x*.19,.043*uv.y)).g;
 l=.014+.013*dir+.05*r+.15*spec+.15*edge;
 if(w>.81)l=.32+.32*r;
 else if(w<.45)l*=.36;
}
if(m==7){l=.04;neon=1.1;shine=.45;}
if(m==8){l=.026+.06*li;neon=.46+.64*li;shine=.08;}
if(m==9)l=.064+.11*li+.06*edge;
if(m==10)l=.012+(.072+.04*(f.r-.5))*li+.13*edge+.08*spec;
if(m==11)l=.17+.25*li;
if(m==12){l=.08;neon=.67+.32*li;}
if(m==13)l=.065+.24*li;
if(m==14){
  float x=(uv.x-.52)*2.-.095*(.5-uv.y);
  float y=(uv.y-.45)*1.1;
  float dd=(y>.095 ? abs(length(vec2(x,y-.095))-.235):abs(abs(x)-.235));
  bool logo=dd<.071&&y>-.265&&(x<0.||abs(y+.37*x+.031)>.014);
  l=.024+.053*li; neon=logo?0.:.45+.69*li;
}
if(m>=15){
  float key=clamp(dot(nn,normalize(vec3(-.32,-.64,.8))),0.,1.);
  float rim=pow(1.-clamp(abs(dot(eye,nn)),0.,1.),2.);
  float light=.27+.39*key+.21*max(0.,nn.z)+.37*rim;
  float fold=.022*sin(48.*uv.x+5.*sin(uv.y*13.+uv.x*11.))+.024*(hash(floor(uv*95.))-.5);
  vec3 b=vec3(.118,.133,.154);
  if(m==16)b=vec3(.33,.365,.391);
  if(m==17)b=vec3(.94,.609,.425);
  if(m==18)b=vec3(.055,.078,.09);
  if(m==19)b=vec3(.75,1.,.026)*1.24;
  if(m==20)b=vec3(.66,.875,.062);
  if(m==21)b=vec3(.74,.795,.809);
  if(m==22)b=vec3(.18,.19,.202);
  if(m==23)b=vec3(.182,.207,.213);
  if(m==24)b=vec3(.78,.93,.133);
  if(m==25)b=vec3(.24,.262,.275);
  float glint=(m==18||m==19||m==21)?.26:.064;
  if(m==15||m==16||m==25)b+=fold;
  vec3 result=b*light+vec3(.75,.875,1.)*(glint*spec+.133*rim);
  if(m==19)result+=vec3(.2,.24,.05)*smoothstep(.2,.83,nn.z);
  col=vec4(result,1.);return;
}
col=vec4(l*vec3(.942,.964,1.)+neon*vec3(.57,1.,.008)+shine*vec3(.15,.16,.37),1.);
}""")
rng=np.random.default_rng(42)
def noise(n):
 return cv2.resize(rng.standard_normal((n,n)),(1024,1024),interpolation=cv2.INTER_CUBIC)
noiseTex=np.stack([noise(1024),noise(72)*.66+noise(280)*.32+noise(674)*.24,noise(12)*.55+noise(40)*.3+noise(256)*.3],-1)
st=ctx.texture((1024,1024),3,np.clip(noiseTex*54+128,0,255).astype('uint8').tobytes());st.build_mipmaps();st.use(1);prog['surface']=1
def vao(arr):
 return ctx.vertex_array(prog,[(ctx.buffer(np.asarray(arr,'f4').tobytes()),'3f 3f 2f 1f','pos','norm','tc','mat')])
def vec(a):return np.array([sin(a),-cos(a),0])
Z=np.array([0.,0.,1.])
def loc(a,r,z):return r*vec(a)+Z*z
def norm(v):return v/np.linalg.norm(v)
verts=[]
def quad(p,q,r,s,n,m,uvs=((0,0),(1,0),(1,1),(0,1)),nx=None):
 a=(*p,*n,*uvs[0],m);b=(*q,*(n if nx is None else nx),*uvs[1],m);c=(*r,*(n if nx is None else nx),*uvs[2],m);d=(*s,*n,*uvs[3],m)
 verts.extend([a,b,c,a,c,d])
def wall(radius,bot,top,mat,start=-pi,end=pi,steps=160,offset=0):
 for j in range(steps):
  a=start+(end-start)*j/steps;b=start+(end-start)*(j+1)/steps
  quad(loc(a,radius,bot),loc(b,radius,bot),loc(b,radius,top),loc(a,radius,top),vec(a),mat,[(a*radius,bot),(b*radius,bot),(b*radius,top),(a*radius,top)] if mat!=6 else [(offset+.1,.1),(offset+.9,.1),(offset+.9,.9),(offset+.1,.9)],vec(b))
def ring(r,z,h,m,inside=0):
 wall(r,z,z+h,m)
 for i in range(144):
  a=tau*i/144;b=tau*(i+1)/144
  quad(loc(a,inside,z),loc(b,inside,z),loc(b,r,z),loc(a,r,z),-Z,m)
def block(a,r,z,w,d,h,m):
 x=vec(a+pi/2)*w/2;y=vec(a)*d/2;b=loc(a,r,z);u=Z*h/2
 for i,j,k in ((x,y,u),(y,u,x),(u,x,y)):
  for l in (1,-1):
   t=b+k*l;quad(t-i-j,t+i-j,t+i+j,t-i+j,norm(k)*l,m)
def rod(p,q,r,m,r2=None,k=7):
 u=norm(q-p);i=norm(np.cross(u,Z if abs(u[2])<.98 else [0,1,0]));j=np.cross(u,i);r2=r if r2 is None else r2
 for b in range(k):
  a=tau*b/k;c=tau*(b+1)/k;v=cos(a)*i+sin(a)*j;w=cos(c)*i+sin(c)*j
  quad(p+r*v,p+r*w,q+r2*w,q+r2*v,v,m,nx=w)
def ball(p,r,m):
 for i in range(6):
  a=pi*(i/6-.5);b=a+pi/6
  rod(p+Z*r*sin(a),p+Z*r*sin(b),r*cos(a),m,r*cos(b),10)
R=7.65
wall(R,24.5,39,1)
wall(7.5,3,22.64,1)
for z,r,h,m in [(38.96,7.77,.12,4),(38.4,7.72,.085,3),(38.32,7.71,.077,7),(38.25,7.75,.072,4),(24.8,7.69,.06,7),(24.51,7.81,.28,3),(24.4,7.74,.11,4),(22.58,7.79,.24,3),(22.46,7.66,.14,4),(22.38,7.64,.065,7)]:ring(r,z,h,m,7.26)
wall(7.35,22.79,24.51,5)
for i in range(68):
 a=tau*i/68
 wall(7.49,22.87,24.37,6,a-.043,a+.043,4,i)
 block(a+.046,7.56,23.61,.092,.225,1.66,3)
 block(a,7.566,23.61,.033,.08,1.57,4)
 block(a,7.57,23.92,.687,.12,.038,4)
for i in range(17):
 a=tau*i/17
 block(a+.185,7.49,13,.36,.25,18.86,2)
 block(a+.185,7.54,22.22,.42,.3,.38,3)
 for z in [8,13.2,18.4]:
  block(a,7.51,z,1.12,.15,2.4,5)
  block(a,7.62,z+1.23,1.34,.3,.1,3)
  block(a,7.62,z-1.23,1.34,.32,.13,3)
  for s in [-1,0,1]:block(a,7.62+s*0,z+s*0,.046,.09,2.4,4) if not s else block(a+s*.074,7.603,z,.057,.12,2.4,3)
  block(a,7.6,z+.5,1.1,.08,.07,3)
# stair tower
a=.79
block(a,7.51,16,3.54,1.63,28,2)
for z in [13.3,18.2,23.3,28.2]:
 block(a,8.35,z,1.61,.09,2.23,5)
 for s in [-1,1]:
  block(a,8.44,z+s*1.11,1.97,.27,.12,3)
  block(a+.10*s,8.41,z,.086,.14,2.28,3)
 block(a,8.44,z,.055,.1,2.21,4)
 block(a,8.44,z+.5,1.67,.1,.06,4)
block(a,7.55,29.99,4.14,2.51,.3,3)
block(a,7.55,30.19,4.23,2.64,.14,4)
# railings and lantern
for r,z in [(7.52,39.13),(7.52,39.66),(7.52,40.13),(7.49,40.16),(2.14,41.05),(2.14,41.81)]:
 wall(r,z,z+.034,4)
for i in range(40):
 a=tau*i/40
 block(a,7.52,39.59,.055,.065,1.15,4)
 for j in range(1,6):block(a+tau*j/240,7.52,39.61,.015,.013,.97,5)
for i in range(16):
 a=tau*i/16
 wall(2.07,39,41,6,a-.19,a+.19,5,i)
 block(a+.196,2.08,40.2,.115,.14,2.03,4)
 block(a,2.14,41.45,.036,.055,1.,4)
ring(2.44,40.94,.18,4);ring(2.31,41.11,.07,3)
rod(Z*41,Z*46.61,.048,4);ball(Z*46.61,.09,11)
for a in [1.34,-1.34]:
 block(a,7.68,39.61,.14,.86,1.21,4)
 rod(loc(a,7.4,40.18),loc(a,8.38,40.18),.062,11)
 rod(loc(a,7.72,38.52),loc(a,8.33,40.1),.061,4)
static=vao(verts);verts=[]
from rappel import athlete
def frame(i):
 global verts
 t=i/432;angle=t*tau
 camA=.151*sin(angle)
 dist=36.4+2.35*cos(angle)
 elev=26.2+2.2*sin(angle+.65)
 pitch=atan((39-elev)/(dist-R))-atan((.211+.024*cos(angle)) /1.31)
 forward=-vec(camA)*cos(pitch)+Z*sin(pitch)
 side=vec(camA+pi/2);up=np.cross(side,forward)
 prog['cam'].value=tuple(loc(camA,dist,elev));prog['up'].value=tuple(up);prog['side'].value=tuple(side);prog['forward'].value=tuple(forward);prog['zoom'].value=1.31
 ctx.enable(gl.DEPTH_TEST);fb.clear()
 bg['t'].value=angle;back.render(vertices=3);static.render()
 riders=[athlete(a,t*18) for a in [-1.34,1.34]]
 # A rippling pennant on the mast
 def flag(s,h):
  return np.array([3.44*s,.33*sin(11*s-angle*11)*s+.24*sin(5*s-angle*5+h)*s,46.42-1.74*h-.26*s+.19*s*sin(10*s-angle*7+h*1.1)])
 for b in range(28):
  s=b/28;e=(b+1)/28
  for h in range(4):
   f=h*.25;g=f+.25
   quad(flag(s,f),flag(e,f),flag(e,g),flag(s,g),norm(np.cross(flag(e,f)-flag(s,f),flag(s,g)-flag(s,f))),14,[(s,f),(e,f),(e,g),(s,g)])
 body=vao(np.vstack([verts,*riders]));body.render();body.release();verts=[]
 img=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape(int(H*S),int(W*S),3)[::-1]
 img=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
 sm=cv2.resize(img,(W//4,H//4))
 glow=cv2.subtract(sm[:,:,1],sm[:,:,2])
 halo=cv2.addWeighted(cv2.GaussianBlur(glow,(15,15),2),.36,cv2.GaussianBlur(glow,(51,51),9),.34,0)
 halo=cv2.resize(halo,(W,H))
 img=cv2.add(img,cv2.merge([cv2.convertScaleAbs(halo,alpha=.58),halo,cv2.convertScaleAbs(halo,alpha=.042)]))
 return img
if __name__=='__main__':
 start=time.time()
 if len(sys.argv)>1:
  for i in map(int,sys.argv[1:]):
   im=frame(i)
   cv2.imwrite('/tmp/v%d.jpg'%i,im[:,:,::-1])
   print(i,time.time()-start)
 else:
  proc=subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -vcodec rawvideo -s 1920x1440 -pix_fmt rgb24 -r 24 -i - -an -vcodec libx264 -threads 4 -movflags +faststart -preset veryfast -crf 10 -pix_fmt yuv444p /tmp/tower-hq.mp4'.split(),stdin=subprocess.PIPE)
  for i in range(432):
   im=frame(i)
   if i==0:cv2.imwrite('dist/watertoren.webp',im[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,96])
   proc.stdin.write(im.tobytes())
   if i%48==0:print(i,time.time()-start,flush=True)
  proc.stdin.close();proc.wait()
