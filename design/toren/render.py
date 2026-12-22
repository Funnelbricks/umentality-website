"""Tekent de animatie met het berekende licht. Vanuit de hoofdmap, na bake.py.
python design/toren/render.py 0 100 200   -> losse beelden in /tmp/w
python design/toren/render.py             -> /tmp/tower-hq.mp4 (18 s, sluit aan op zichzelf)"""
import sys,time,subprocess,cv2,numpy as np,moderngl as gl
from math import *
sys.path[:0]=['design','design/toren']
import rappel
from model import rad,tan,HT
import model,foto
cv2.setNumThreads(2)
W,H=1920,1440;S=1.5;N=432
ctx=gl.create_standalone_context(backend='egl')
size=(int(W*S),int(H*S));fb=ctx.simple_framebuffer(size,components=3);fb.use()
g=np.load('/tmp/w/geo.npz');L=np.load('/tmp/w/licht.npy').astype('f4')
light=ctx.texture((L.shape[1],L.shape[0]),3,L.astype('f2').tobytes(),dtype='f2',alignment=2);light.build_mipmaps();light.anisotropy=16;light.use(0)
s=cv2.imread('design/sky.jpg');sky=ctx.texture((s.shape[1],s.shape[0]),3,np.ascontiguousarray(s[::-1,:,::-1]).tobytes());sky.build_mipmaps();sky.repeat_x=sky.repeat_y=False;sky.use(1)
TONE="""
vec3 tone(vec3 c){c*=1.32;c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float l=dot(c,vec3(.3,.6,.1));return clamp(mix(vec3(l),c,.94),0.,1.);}
"""
GRADE="""
vec3 grade(vec3 c){                 // zonnige foto naar een donkere, bewolkte namiddag
 float l=dot(c,vec3(.25,.65,.10));
 float blue=smoothstep(.0,.10,c.b-c.r);c=mix(c,vec3(l)*vec3(.80,.90,1.),blue*.75);   // blauwe lucht in de ruiten wordt grijs
 c=mix(vec3(l),c,.70)*vec3(1.03,.985,.90);
 l=dot(c,vec3(.25,.65,.10));
 float g=.155*pow(l/.20,1.55);g=g/(1.+max(g-.10,0.)*1.9);       // steen donkerder, lichte ruiten en beton niet uitgebeten
 return c*(g/max(l,1e-4))*vec3(.56,.53,.485);}
"""
bg=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,.99999,1.);}""",fragment_shader="""#version 330
in vec2 uv;out vec4 col;uniform sampler2D sky;uniform vec2 pan;uniform float t;
float n(vec2 p){return sin(p.x*3.1+sin(p.y*2.3+t))*sin(p.y*2.7+cos(p.x*1.9-t));}
void main(){vec2 p=uv*vec2(.86,.93)+vec2(.075,.015)+pan;
float up=smoothstep(.30,.6,p.y);p+=up*.0055*vec2(n(p*2.3),n(p*2.9+4.));   // wolken bewegen traag, bomen niet
float a=texture(sky,p).g;float b=.86*a+.13*smoothstep(.03,.34,a);
vec3 c=mix(vec3(.80,.87,.94),vec3(1.03,.98,.90),smoothstep(.3,.95,a)*(1.-smoothstep(.2,.8,uv.y)));
col=vec4(mix(vec3(.022,.026,.026),b*c,smoothstep(.02,.062,p.y)),1.);}""")
back=ctx.vertex_array(bg,[])
VS="""
uniform vec3 cam,side,up,forward;uniform float f;
vec4 proj(vec3 p){vec3 d=p-cam;float w=dot(d,forward);return vec4(dot(d,side)*f*.75+w*.184,dot(d,up)*f,w*1.001-1.,w);}
"""
st=ctx.program(vertex_shader="#version 330\nin vec3 pos,norm;in vec2 a,m;in float mat,win;out vec3 v,n;out vec2 ta,tm;flat out int k;flat out float w;"+VS+"void main(){v=pos;n=norm;ta=a;tm=m;k=int(mat+.5);w=win;gl_Position=proj(pos);}",
fragment_shader="#version 330\nin vec3 v,n;in vec2 ta,tm;flat in int k;flat in float w;out vec4 col;uniform sampler2D light,sky;uniform vec3 cam;uniform float t;"+TONE+GRADE+"""
float h(float x){return fract(sin(x*12.9898)*43758.5453);}
void main(){
 vec3 c=texture(light,ta).rgb;vec3 e=normalize(cam-v);vec3 nn=normalize(n);
 if(k==4||k==20){                     // glas: spiegelende lucht, erachter een warme kamer
  vec3 r=reflect(-e,nn+.012*vec3(h(w),h(w+3.),h(w+7.))-.006);
  vec2 q=vec2(.5+.30*r.x+.1*h(w),.40+.55*max(r.z,0.));
  float s=texture(sky,q,1.).g;float fr=.09+.9*pow(1.-max(dot(e,nn),0.),4.);
  c=vec3(.010,.012,.014);
  if(k==20){float a=.45+.75*h(w*1.7);vec3 warm=vec3(1.,.43,.12)*a*.8;
   float lamp=exp(-7.*length((tm-vec2(.3+.4*h(w+1.),.86))*vec2(1.,.8)));
   float cur=1.-.45*smoothstep(.32,.5,abs(tm.x-.5));
   c=warm*(.42+.42*tm.y+1.1*lamp)*cur;}
  c+=pow(s,2.2)*1.7*vec3(.8,.93,1.1)*fr*.95;
 }
 else if(k==15)c=vec3(1.9,1.05,.42);
 if(k!=4&&k!=20&&k!=15){if(k<2){float l0=dot(c,vec3(.3,.6,.1));c=mix(vec3(l0),c,.80)*vec3(.93,1.,1.02);}if(k==2)c*=.80;c*=.88+.3*max(dot(nn,vec3(.85,-.52,0.)),0.);c=grade(c);c*=mix(.70,1.,smoothstep(3.,17.,v.z));}
 col=vec4(tone(c),1.);}""")
tri=np.vstack([g['F'][:,[0,1,2]],g['F'][:,[0,2,3]]]);mi=np.concatenate([g['MI']]*2)
flat=tri.ravel();data=np.hstack([g['V'][flat],g['N'][flat],g['UA'][flat],g['UM'][flat],np.repeat(mi,3)[:,None],g['WI'][flat][:,None]]).astype('f4')
st['light'].value=0;st['sky'].value=1;bg['sky'].value=1
static=ctx.vertex_array(st,[(ctx.buffer(data.tobytes()),'3f 3f 2f 2f 1f 1f','pos','norm','a','m','mat','win')],mode=gl.TRIANGLES)
dy=ctx.program(vertex_shader="#version 330\nin vec3 pos,norm;in vec2 tc;in float mat;out vec3 v,n;out vec2 uv;flat out int m;"+VS+"void main(){v=pos;n=norm;uv=tc;m=int(mat+.5);gl_Position=proj(pos);}",
fragment_shader="#version 330\nin vec3 v,n;in vec2 uv;flat in int m;out vec4 col;uniform vec3 cam;uniform float pulse;"+TONE+"""
void main(){
 vec3 nn=normalize(n),e=normalize(cam-v);if(dot(nn,e)<0.)nn=-nn;
 if(m==1){float q=.80+.14*smoothstep(27.5,33.5,v.z);col=vec4(vec3(.69,.95,.13)*q,1.);return;}
 if(m==2){col=vec4(vec3(.13,.17,.05)*pulse,1.);return;}
 vec3 key=normalize(vec3(-.775,-.484,.407)),rim=normalize(vec3(.765,.407,.5));
 vec3 E=vec3(.62,.78,1.)*.24*(.6+.4*nn.z)+vec3(1.,.74,.50)*1.18*max(dot(nn,key),0.)+vec3(.62,.78,1.)*.64*max(dot(nn,rim),0.);
 vec3 b;
 if(m==14){
  float x=(uv.x-.52)*2.-.095*(.5-uv.y),y=(uv.y-.45)*1.1;
  float dd=(y>.095?abs(length(vec2(x,y-.095))-.235):abs(abs(x)-.235));
  bool logo=dd<.071&&y>-.265&&(x<0.||abs(y+.37*x+.031)>.014);
  E+=vec3(.62,.78,1.)*.30;                       // doek laat licht door
  b=logo?vec3(.012,.016,.014):vec3(.27,.62,.02);
 }else{
  b=vec3(.03,.036,.046);
  if(m==16)b=vec3(.10,.13,.155);if(m==17)b=vec3(.60,.33,.21);if(m==18)b=vec3(.02,.03,.035);
  if(m==19)b=vec3(.50,.95,.012);if(m==20)b=vec3(.38,.68,.02);if(m==21)b=vec3(.5,.55,.57);
  if(m==22)b=vec3(.04,.044,.05);if(m==23)b=vec3(.20,.21,.21);if(m==24)b=vec3(.44,.66,.05);if(m==25)b=vec3(.05,.06,.07);
 }
 float sp=pow(max(dot(reflect(-e,nn),key),0.),16.)*((m==18||m==19||m==21)?.5:.05);
 col=vec4(tone(b*E+sp),1.);}""")
# --- de gevel: de foto zelf, geprojecteerd vanaf het berekende standpunt van de fotograaf
u1=foto.unpack(np.load('/tmp/w/cam1.npy'));c1=u1['c'];ph=float(u1['ph'])
im=cv2.imread('/tmp/w/foto1.png')[:,:,::-1];ph_h,ph_w=im.shape[:2]
im=cv2.resize(im,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);b=cv2.GaussianBlur(im,(0,0),3.2);im=cv2.addWeighted(im,1.55,b,-.55,0)
ft=ctx.texture((im.shape[1],im.shape[0]),3,np.ascontiguousarray(im[::-1]).tobytes(),alignment=1);ft.build_mipmaps();ft.anisotropy=16;ft.repeat_x=ft.repeat_y=False;ft.use(2)
# logo-masker, uitgerold langs de kop: 24 x 14 m rond hoek 0,122 en hoogte 30,5
MW,MH,MS=1200,700,50.
lt=g['ltri'].reshape(-1,3);aa=np.arctan2(lt[:,0],-lt[:,1]);LA=.122
pp=np.stack([((aa-LA)*model.R)*MS+MW/2,MH/2-(lt[:,2]-30.5)*MS],1).reshape(-1,3,2)
ms=np.zeros((MH,MW),np.uint8)
for q in pp:cv2.fillConvexPoly(ms,np.round(q*16).astype('i4'),255,cv2.LINE_AA,4)
hal=.55*cv2.GaussianBlur(ms.astype('f'),(0,0),18)+.6*cv2.GaussianBlur(ms.astype('f'),(0,0),70)
sha=cv2.GaussianBlur(cv2.warpAffine(ms,np.float32([[1,0,-6],[0,1,26]]),(MW,MH)),(0,0),5)
lm=ctx.texture((MW,MH),3,np.ascontiguousarray(np.dstack([ms,np.clip(hal,0,255).astype('u1'),sha])[::-1]).tobytes(),alignment=1);lm.build_mipmaps();lm.repeat_x=lm.repeat_y=False;lm.use(3)
M1=foto.rodr(c1[3:6])@foto.B
tw=ctx.program(vertex_shader="#version 330\nin vec3 pos;out vec3 v;"+VS+"void main(){v=pos;gl_Position=proj(pos);}",
fragment_shader="#version 330\nin vec3 v;out vec4 col;uniform sampler2D foto,logo;uniform mat3 M1;uniform vec3 C1;uniform vec4 K;uniform float ph;uniform vec3 rider[2];uniform vec3 cam;"+TONE+GRADE+"""
vec3 pic(vec3 p){vec3 q=M1*(p-C1);vec2 u=vec2(K.x*q.x/q.z+K.y,K.x*q.y/q.z+K.z);return texture(foto,vec2((u.x+.5)/694.,1.-(u.y+.5)/1041.)).rgb;}
vec3 rot(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){
 if(abs(v.z-22.3)<.003){col=vec4(.055,.05,.047,1.);return;}   // onderkant van de raamband
 float a=atan(v.x,-v.y);const float S=.5235988;
 // binnen het beeld van de foto direct, daarbuiten hetzelfde gevelvak een zijde verder (de toren herhaalt per 30 graden)
 float lo=-.80,hi=v.z<18.?1.02:.955;
 vec3 V=v;V.z=min(v.z,36.18);
 vec3 c=pic(V);
 float wl=smoothstep(lo+.03,lo-.03,a),wr=smoothstep(hi-.03,hi+.03,a);
 if(wl>0.)c=mix(c,pic(rot(V,S)),wl);
 if(wr>0.)c=mix(c,pic(rot(V,-S)),wr);
 if(a<lo-S-.05)c=pic(rot(V,2.*S));if(a>hi+S+.05)c=pic(rot(V,-2.*S));
 float lum=dot(c,vec3(.3,.6,.1));
 float brick=smoothstep(.03,.10,c.r-c.b)*smoothstep(.75,.6,lum);
 // fijne voegen, alleen waar de camera ze kan zien
 vec2 m=vec2(a*7.65,v.z)/vec2(.225,.0667);m.x+=.5*mod(floor(m.y),2.);vec2 fw=fwidth(m);
 float vis=clamp(1.25-fw.y*1.1,0.,1.);vec2 d=min(fract(m),1.-fract(m));
 float joint=1.-smoothstep(.04,.04+max(fw.y,.12),min(d.x*3.4,d.y));
 float rnd=hs(floor(m));
 c*=1.+brick*vis*(.20*(rnd-.5)-.13*(joint-.35));
 c=grade(pow(c,vec3(2.2)));
 vec2 L=vec2((a-.122)*7.65*50./1200.+.5,(v.z-30.5)*50./700.+.5);
 if(v.z>24.8&&abs(a-.122)<1.5){vec3 lg=texture(logo,L).rgb;c*=1.-.62*lg.b;c+=pow(lg.g,1.4)*vec3(.40,.95,.05)*(.012+.75*c.r);}
 for(int i=0;i<2;i++){vec3 q=v-rider[i];q.xy+=.0;float r=length(q*vec3(1.,1.,.62)+vec3(0.,0.,.35));c*=1.-.5*exp(-r*r*2.6);}
 vec3 n=normalize(vec3(v.xy,0.)),e=normalize(cam-v);
 c*=mix(.62,1.,smoothstep(.0,.55,dot(n,e)))*(.70+.52*smoothstep(-.75,.75,dot(n,vec3(.85,-.52,0.))));            // randen vallen weg, zoals bij bewolkt licht
 c*=mix(.70,1.,smoothstep(3.,17.,v.z));
 col=vec4(tone(c),1.);}""")
tw['foto'].value=2;tw['logo'].value=3;tw['M1'].write(M1.T.astype('f4').tobytes());tw['C1'].value=tuple(map(float,c1[6:9]));tw['K'].value=(float(c1[0]),float(c1[1]),float(c1[2]),0.);
if 'ph' in tw:tw['ph'].value=ph
def gevel():
    q=[];R=model.R
    def strip(prof,n,A):
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            for a,b in zip(A[:-1],A[1:]):
                p=[rad(a)*r0+[0,0,z0],rad(b)*r0+[0,0,z0],rad(b)*r1+[0,0,z1],rad(a)*r1+[0,0,z1]];q.extend([p[0],p[1],p[2],p[0],p[2],p[3]])
    zr=u1['zr'];corner=ph+radians(30)*np.arange(-6,7)
    zs=np.r_[0:22.45:24j]
    strip([(float(u1['ap'])/cos(radians(15)),z) for z in zs],0,corner)
    strip([(R+.06,22.305),(R+.06,22.5),(R+.06,zr[1]),(R-.10,zr[1]+.02),(R-.10,24.3),(R+.05,24.32),(R+.05,24.83),(R,24.86)]+[(R,z) for z in np.linspace(25.5,35.5,8)]+[(R+.1,35.6),(R+.1,35.76),(R,35.78),(R,36.3),(R+.12,36.33),(R+.12,36.54)],0,np.linspace(-pi*.75,pi*.75,220))
    strip([(7.0,22.3),(R+.06,22.3)],0,np.linspace(-pi*.75,pi*.75,220))
    return np.array(q,'f4')
wall=ctx.vertex_array(tw,[(ctx.buffer(gevel().tobytes()),'3f','pos')])
def vao(a,fmt='3f 3f 2f 1f'):
    b=ctx.buffer(np.asarray(a,'f4').tobytes());return ctx.vertex_array(dy,[(b,fmt,'pos','norm','tc','mat')]),b
def flatten(P,mat):     # driehoeken/vierhoeken naar punten met normaal
    P=np.asarray(P);
    if P.shape[1]==4:P=np.vstack([P[:,[0,1,2]],P[:,[0,2,3]]])
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    q=np.zeros((len(P)*3,9));q[:,:3]=P.reshape(-1,3);q[:,3:6]=np.repeat(n,3,0);q[:,8]=mat;return q
logo,_=vao(np.vstack([flatten(g['ltri'],1),flatten(g['lside'],2)]))
def flag(t):
    """Vlag van 3,9 bij 2,3 meter; golven lopen van de mast naar buiten."""
    n=36;m=12;s,h=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1),indexing='ij')
    ph=11*tau*t
    x=.07+3.8*s*(1-.035*np.sin(ph*.45+2)*0);y=s**.8*(.30*np.sin(8.2*s-ph+1.1*h)+.13*np.sin(15*s-2*ph+2.3*h));z=HT+11.6-2.1*h-.30*s**1.5+.10*s*np.sin(7*s-ph+h)
    P=np.stack([x,y,z],-1);du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);nn=np.cross(du,dv);nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    A=np.concatenate([P,nn,s[...,None],h[...,None],np.full((n+1,m+1,1),14.)],-1)
    q=[A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]];return np.stack(q,2).reshape(-1,9)
RID=(-1.13,.56)
def frame(i):
    t=i/N;a=t*tau
    ca=.21+.15*sin(a);D=43.5+2.5*cos(a);ez=6.+2.6*sin(a+.9)
    cam=rad(ca)*D+np.array([0,0,ez]);aim=np.array([0,0,24.6+.4*cos(a)]);fw=aim-cam;fw/=np.linalg.norm(fw)
    si=np.cross(fw,[0,0,1]);si/=np.linalg.norm(si);up=np.cross(si,fw);f=1/tan_(radians(25.5))
    for p in(st,dy,tw):
        for k,v in(('cam',cam),('side',si),('up',up),('forward',fw)):p[k].value=tuple(map(float,v))
        p['f'].value=f
    dy['pulse'].value=1.
    ctx.enable(gl.DEPTH_TEST);fb.clear()
    hor=.5+.5*f*(-fw[2])/sqrt(1-fw[2]**2);bg['pan'].value=(.17*(ca-.21),.075-.93*hor-.015);bg['t'].value=a;back.render(vertices=3)
    riders=[rappel.athlete(q,t*18) for q in RID]
    pos=[]
    for m in riders:
        b=m[(m[:,8]==15)|(m[:,8]==22)][:,:3];pos.append(b.mean(0) if len(b) else np.array([0,0,-99.]))
    tw['rider'].write(np.array(pos,'f4').tobytes())
    wall.render();static.render();logo.render()
    parts=[flag(t)]+riders
    o,b=vao(np.vstack(parts));o.render();o.release();b.release()
    im=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape(size[1],size[0],3)[::-1]
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
    # zachte gloed rond reclame en verlichte ramen
    sm=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA)
    lime=cv2.subtract(sm[:,:,1],cv2.add(sm[:,:,2],60));lime=cv2.merge([cv2.convertScaleAbs(lime,alpha=.66),lime,cv2.convertScaleAbs(lime,alpha=.03)])
    wm=cv2.subtract(sm[:,:,0],cv2.add(sm[:,:,1],38));wm=cv2.merge([wm,cv2.convertScaleAbs(wm,alpha=.55),cv2.convertScaleAbs(wm,alpha=.2)])
    glow=cv2.add(cv2.addWeighted(cv2.GaussianBlur(lime,(0,0),4),.16,cv2.GaussianBlur(lime,(0,0),19),.20,0),cv2.convertScaleAbs(cv2.GaussianBlur(wm,(0,0),5),alpha=.4))
    return cv2.add(im,cv2.resize(glow,(W,H),interpolation=cv2.INTER_LINEAR))
def tan_(x):return sin(x)/cos(x)
if __name__=='__main__':
    t0=time.time()
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1:]):cv2.imwrite(f'/tmp/w/f{i}.png',frame(i)[:,:,::-1]);print(i,round(time.time()-t0,1))
    else:
        p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -s {W}x{H} -pix_fmt rgb24 -r 24 -i - -an -c:v libx264 -preset veryfast -crf 10 -pix_fmt yuv444p /tmp/tower-hq.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(N):
            im=frame(i);p.stdin.write(im.tobytes())
            if i==0:cv2.imwrite('site/watertoren.webp',im[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,84])
            if i%48==0:print(i,round(time.time()-t0),flush=True)
        p.stdin.close();assert p.wait()==0
