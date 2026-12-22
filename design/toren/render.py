"""Tekent de Watertoren in 4K (3840 x 2160, 24 beelden per seconde, 18 seconden, sluit op zichzelf aan).
python design/toren/render.py 0 100 200   -> losse beelden in /tmp/w
python design/toren/render.py             -> /tmp/toren-4k.mkv"""
import sys,time,subprocess,cv2,numpy as np,moderngl as gl
from math import *
sys.path[:0]=['design','design/toren']
import rappel,gevel as G,uitbouw as U,scene as S
from scene import rad
cv2.setNumThreads(2)
W,H,SS,N=3840,2160,2,432
RID=(-1.13,.56)
ctx=gl.create_standalone_context(backend='egl')
size=(W*SS,H*SS);fb=ctx.framebuffer(ctx.renderbuffer(size,3),ctx.depth_renderbuffer(size));fb.use()
def tex(a,unit,dtype='f1',mip=True,rep=False):
    a=np.ascontiguousarray(a[::-1]);c=1 if a.ndim==2 else a.shape[2]
    t=ctx.texture((a.shape[1],a.shape[0]),c,a.tobytes(),alignment=1,dtype=dtype)
    if mip:t.build_mipmaps();t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);t.anisotropy=8
    else:t.filter=(gl.LINEAR,gl.LINEAR)
    t.repeat_x=t.repeat_y=rep;t.use(unit);return t
wolk=tex(cv2.imread('/tmp/w/wolk.png',-1).astype('f4').__truediv__(51000).astype('f2'),0,'f2');bomen=tex(cv2.imread('/tmp/w/bomen.png')[:,:,:2],1)
gevel=tex(np.load('/tmp/w/gevel.npy')[:,:,::-1],2,'f2')
VS="""
uniform vec3 cam,side,up,forward;uniform float f;
vec4 proj(vec3 p){vec3 d=p-cam;float w=dot(d,forward);return vec4(dot(d,side)*f*.5625+w*.184,dot(d,up)*f,w*1.0005-1.,w);}
"""
TONE="""
vec3 tone(vec3 c){c*=1.32;c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float l=dot(c,vec3(.3,.6,.1));return clamp(mix(vec3(l),c,.96),0.,1.);}
float korrel(){vec3 q=fract(vec3(gl_FragCoord.xyx)*.1031);q+=dot(q,q.yzx+33.33);return (fract((q.x+q.y)*q.z)-.5)/255.;}
"""
GRADE="""
vec3 grade(vec3 c){                 // zonnige foto naar een donkere, bewolkte namiddag
 float l=dot(c,vec3(.25,.65,.10));
 float blue=smoothstep(.0,.10,c.b-c.r);c=mix(c,vec3(l)*vec3(.80,.90,1.),blue*.75);   // blauwe lucht in de ruiten wordt grijs
 c=mix(vec3(l),c,.74-.30*smoothstep(.30,.60,l))*vec3(1.02,.985,.91);
 l=dot(c,vec3(.25,.65,.10));
 float g=.150*pow(l/.20,1.48);g=g/(1.+max(g-.10,0.)*2.3);       // steen donkerder, lichte ruiten en beton niet uitgebeten
 return c*(g/max(l,1e-4))*vec3(.505,.470,.425);}
"""
bg=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,.99999,1.);}""",fragment_shader="""#version 330
in vec2 uv;out vec4 col;uniform sampler2D wolk,bomen;uniform vec2 pan;uniform float t;
"""+TONE+"""
vec2 T(vec2 p){return vec2((p.x+.08)/1.16,p.y);}
float w(vec2 p,float k){       // elke laag schuift een klein stukje door; twee lagen wisselen elkaar onzichtbaar af
 float d=k-.5;vec2 q=p+vec2(-.055,.012)*d*(.55+.75*p.y);q+=.006*d*vec2(sin(p.y*17.+2.),cos(p.x*13.));return texture(wolk,T(q)).r;}
void main(){vec2 p=uv*vec2(.93,.755)+vec2(.035,0.)+pan;
 float k0=fract(t),k1=fract(t+.5),m=.5-.5*cos(6.2831853*k0);
 float a=mix(w(p,k1),w(p,k0),m);a=.5+(a-.5)*1.0;
 float b=.86*a+.13*smoothstep(.03,.34,a);b=pow(b,1.06)*1.02;
 vec3 c=mix(vec3(.80,.87,.94),vec3(1.03,.98,.90),smoothstep(.3,.95,a)*(1.-smoothstep(.2,.8,uv.y)));
 c*=b;vec2 bm=texture(bomen,T(p)).rg;float A=max(bm.r,1.-smoothstep(.012,.050,p.y));
 vec3 boom=mix(vec3(.020,.024,.024),vec3(.030,.036,.034),smoothstep(.02,.34,p.y))+vec3(.10,.125,.095)*bm.g*smoothstep(.02,.12,p.y);
 col=vec4(mix(c,boom,A)+korrel(),1.);}""")
back=ctx.vertex_array(bg,[])
muur=ctx.program(vertex_shader="#version 330\nin vec3 pos;in vec2 uv;out vec3 v;out vec2 q;"+VS+"void main(){v=pos;q=uv;gl_Position=proj(pos);}",
fragment_shader="#version 330\nin vec3 v;in vec2 q;out vec4 col;uniform sampler2D gevel,logo;uniform vec3 rider[2];uniform vec3 cam,nor;uniform float kop,helder;"+TONE+GRADE+"""
void main(){
 vec3 c=texture(gevel,q).rgb*helder;c=grade(c);
 float a=atan(v.x,-v.y);
 if(kop>.5){
  vec2 L=vec2((a-.122)*7.65*100./2400.+.5,(v.z-30.5)*100./1400.+.5);
  if(v.z>24.8&&abs(a-.122)<1.5){vec3 lg=texture(logo,L).rgb;c*=1.-.66*lg.b;c+=pow(lg.g,1.5)*vec3(.38,.95,.05)*(.010+.85*c.r);}
 }
 for(int i=0;i<2;i++){vec3 d=v-rider[i];float r=length(d*vec3(1.,1.,.62)+vec3(0.,0.,.35));c*=1.-.55*exp(-r*r*2.4);}
 vec3 n=kop>.5?normalize(vec3(v.xy,0.)):nor,e=normalize(cam-v);
 if(kop>.5)c*=mix(.60,1.,smoothstep(.0,.55,dot(n,e)));                 // randen vallen weg, zoals bij bewolkt licht
 c*=.60+.68*smoothstep(-.80,.95,dot(n,vec3(.85,-.52,0.)));
 c*=mix(.70,1.,smoothstep(3.,17.,v.z));
 col=vec4(tone(c)+korrel(),1.);}""")
los=ctx.program(vertex_shader="#version 330\nin vec3 pos,norm;in vec2 tc;in float mat;out vec3 v,n;out vec2 uv;flat out int m;"+VS+"void main(){v=pos;n=norm;uv=tc;m=int(mat+.5);gl_Position=proj(pos);}",
fragment_shader="#version 330\nin vec3 v,n;in vec2 uv;flat in int m;out vec4 col;uniform sampler2D logo;uniform vec3 cam;"+TONE+GRADE+"""
float hs(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float ns(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
void main(){
 vec3 nn=normalize(n),e=normalize(cam-v);if(dot(nn,e)<0.)nn=-nn;
 vec3 key=normalize(vec3(-.30,-.80,.62)),rim=normalize(vec3(.80,.10,.45));
 if(m==5){                             // voorkant van de lichtbak: melkglas, naar de rand iets donkerder
  float a=atan(v.x,-v.y);vec2 L=vec2((a-.122)*7.65*100./2400.+.5,(v.z-30.5)*100./1400.+.5);float d=texture(logo,L).a*.32;
  float q=.78+.17*smoothstep(27.8,33.2,v.z);q*=.80+.20*smoothstep(.0,.16,d);q*=1.-.10*exp(-pow((d-.02)/.014,2.));q*=.985+.03*ns(v*3.);
  vec3 c=vec3(.69,.95,.13)*q;c=mix(c,vec3(.80,1.,.35),.16*smoothstep(.10,.34,d));col=vec4(c+korrel(),1.);return;}
 if(m==6){col=vec4(tone(vec3(.030,.038,.022)*(.55+.9*max(dot(nn,rim),0.)+.5*max(dot(nn,key),0.))+vec3(.02,.045,.002))+korrel(),1.);return;}
 if(m==1){                             // verweerd beton
  float g=.80+.17*ns(v*3.1)+.16*ns(v*11.)+.10*ns(v*47.)+.07*ns(v*130.);g*=1.-.26*smoothstep(.50,.80,ns(vec3(v.xy*7.,v.z*.8)));
  float l=.30+.62*max(dot(nn,key),0.)+.36*max(dot(nn,rim),0.);if(nn.z<-.5)l=.10;
  vec3 c=vec3(.66,.585,.47)*g*l;col=vec4(tone(grade(c)*1.0)+korrel(),1.);return;}
 if(m==2){col=vec4(tone(vec3(.010,.010,.011)*(.7+.6*ns(v*5.)))+korrel(),1.);return;}
 vec3 E=vec3(.62,.78,1.)*.24*(.6+.4*nn.z)+vec3(1.,.80,.62)*1.05*max(dot(nn,key),0.)+vec3(.70,.84,1.)*.80*max(dot(nn,rim),0.);
 vec3 b=vec3(.03,.036,.046);float glans=.05;
 if(m==3){b=vec3(.030,.033,.036);glans=.22;}
 if(m==4){b=vec3(.52,.53,.52);glans=.10;}
 if(m==14){
  float x=(uv.x-.52)*2.-.095*(.5-uv.y),y=(uv.y-.45)*1.1;
  float dd=(y>.095?abs(length(vec2(x,y-.095))-.235):abs(abs(x)-.235));
  float fw=fwidth(dd)+1e-5,in1=1.-smoothstep(.071-fw,.071+fw,dd);in1*=smoothstep(-.265-fw,-.265+fw,y);float sn=smoothstep(.014-fw,.014+fw,abs(y+.37*x+.031));in1*=x<0.?1.:sn;
  E+=vec3(.62,.78,1.)*.30;             // doek laat licht door
  float weef=1.+.05*(ns(vec3(uv*vec2(520.,300.),1.))-.5);float zoom=1.-.12*(smoothstep(.965,.97,uv.x)+smoothstep(.975,.98,uv.y)+smoothstep(.025,.02,uv.y)+smoothstep(.028,.022,uv.x));
  b=mix(vec3(.27,.62,.02)*weef*zoom,vec3(.012,.016,.014),in1);
 }
 if(m>=15){
  if(m==16)b=vec3(.10,.13,.155);if(m==17)b=vec3(.60,.33,.21);if(m==18)b=vec3(.02,.03,.035);
  if(m==19)b=vec3(.50,.95,.012);if(m==20)b=vec3(.38,.68,.02);if(m==21)b=vec3(.5,.55,.57);
  if(m==22)b=vec3(.04,.044,.05);if(m==23)b=vec3(.20,.21,.21);if(m==24)b=vec3(.44,.66,.05);if(m==25)b=vec3(.05,.06,.07);
  if(m==15||m==16||m==25)b*=.86+.28*ns(v*60.);
  E*=1.12;if(m==18||m==19||m==21)glans=.5;
 }
 float sp=pow(max(dot(reflect(-e,nn),key),0.),18.)*glans;
 col=vec4(tone(b*E+sp)+korrel(),1.);}""")
bg['wolk'].value=0;bg['bomen'].value=1;muur['gevel'].value=2;muur['logo'].value=3;los['logo'].value=3
# --- gevel
def vlakmaas(P,Q):
    a=P[:-1,:-1],Q[:-1,:-1];b=P[1:,:-1],Q[1:,:-1];c=P[1:,1:],Q[1:,1:];d=P[:-1,1:],Q[:-1,1:]
    return np.concatenate([np.concatenate([p.reshape(-1,3),q.reshape(-1,2)],1)[:,None] for p,q in(a,b,c,a,c,d)],1).reshape(-1,5).astype('f4')
def gevelmaas():
    o=[]
    for j in range(len(G.LEN)):
        k=G.PROFIEL[j][0],G.PROFIEL[j+1][0];l0,l1=G.CUM[j]+1e-6,G.CUM[j+1]-1e-6;n=max(2,int((l1-l0)/3)+2)
        for v in range(int(G.S0),ceil(G.S1)):
            s=np.linspace(v+1e-6,min(v+1,G.S1)-1e-6,13 if 'C' in k else 5);s2,l2=np.meshgrid(s,np.linspace(l0,l1,n),indexing='ij')
            o.append(vlakmaas(G.punt(s2,l2),np.stack([(s2-G.S0)/(G.S1-G.S0),l2/G.TOT],-1)))
    return np.vstack(o)
def muurvao(d):return ctx.vertex_array(muur,[(ctx.buffer(d.astype('f4').tobytes()),'3f 2f','pos','uv')])
hoofd=muurvao(gevelmaas());bouw=[]
T=np.load('/tmp/w/uitbouw.npz');n_,t_=rad(U.AS),S.tan_(U.AS)
for naam,(P3,Q,tri) in U.vlakken().items():
    i=np.array(tri).ravel();nor={'voor':n_,'console':n_}.get(naam,-t_)
    bouw.append((muurvao(np.hstack([P3[i],Q[i]])),tex(T[naam][:,:,::-1],4,'f2'),nor,{'voor':1.02}.get(naam,1.)))
gevel.use(2)
def vao(a):
    b=ctx.buffer(np.asarray(a,'f4').tobytes());return ctx.vertex_array(los,[(b,'3f 3f 2f 1f','pos','norm','tc','mat')]),b
lv,driehoek=S.logo();logov,_=vao(lv);vastv,_=vao(S.vast())
# logo-masker, uitgerold langs de kop: 24 x 14 m; rood = vorm, groen = gloed, blauw = schaduw, alfa = afstand tot de rand
MW,MH,MS=2400,1400,100.;lt=driehoek.reshape(-1,3);aa=np.arctan2(lt[:,0],-lt[:,1])
pp=np.stack([((aa-.122)*G.R)*MS+MW/2,MH/2-(lt[:,2]-30.5)*MS],1).reshape(-1,3,2);ms=np.zeros((MH,MW),np.uint8)
for q in pp:cv2.fillConvexPoly(ms,np.round(q*16).astype('i4'),255,cv2.LINE_AA,4)
ms=cv2.morphologyEx(ms,cv2.MORPH_CLOSE,np.ones((3,3),'u1'));fm=ms.astype('f4');hal=.55*cv2.GaussianBlur(fm,(0,0),34)+.6*cv2.GaussianBlur(fm,(0,0),140)
sha=.6*cv2.GaussianBlur(cv2.warpAffine(ms,np.float32([[1,0,-12],[0,1,46]]),(MW,MH)),(0,0),8)+.4*cv2.GaussianBlur(cv2.warpAffine(ms,np.float32([[1,0,-8],[0,1,30]]),(MW,MH)),(0,0),22)
dist=np.clip(cv2.distanceTransform((ms>127).astype('u1'),cv2.DIST_L2,5)/MS/.32,0,1)*255
tex(np.dstack([ms,np.clip(hal,0,255).astype('u1'),np.clip(sha,0,255).astype('u1'),dist.astype('u1')]),3)
def camera(i):
    a=i/N*tau;ca=.21+.15*sin(a);D=43.5+2.5*cos(a);ez=6.+2.6*sin(a+.9)
    cam=rad(ca)*D+np.array([0,0,ez]);fw=np.array([0,0,24.6+.4*cos(a)])-cam;fw/=np.linalg.norm(fw)
    si=np.cross(fw,[0,0,1]);si/=np.linalg.norm(si);return cam,si,np.cross(si,fw),fw,1/(sin(radians(25.5))/cos(radians(25.5))),ca
def frame(i):
    t=i/N;cam,si,up,fw,f,ca=camera(i)
    for p in(muur,los):
        for k,v in(('cam',cam),('side',si),('up',up),('forward',fw)):p[k].value=tuple(map(float,v))
        p['f'].value=f
    ctx.enable(gl.DEPTH_TEST);fb.clear();hor=.5+.5*f*(-fw[2])/sqrt(1-fw[2]**2)
    bg['pan'].value=(.19*(ca-.21),.060-.755*hor);bg['t'].value=t;back.render(vertices=3)
    riders=[rappel.athlete(q,t*18) for q in RID];pos=[]
    for m in riders:
        b=m[(m[:,8]==15)|(m[:,8]==22)][:,:3];pos.append(b.mean(0) if len(b) else np.array([0,0,-99.]))
    muur['rider'].write(np.array(pos,'f4').tobytes());muur['kop'].value=1.;muur['helder'].value=1.;muur['gevel'].value=2;hoofd.render()
    muur['kop'].value=0.;muur['gevel'].value=4
    for v,x,nor,h in bouw:x.use(4);muur['nor'].value=tuple(map(float,nor));muur['helder'].value=h;v.render()
    vastv.render();logov.render();o,b=vao(np.vstack([S.vlag(t)]+riders));o.render();o.release();b.release()
    im=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape(size[1],size[0],3)[::-1]
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
    # zachte gloed rond de reclame
    sm=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA);l=cv2.subtract(sm[:,:,1],cv2.add(sm[:,:,2],70));l=cv2.merge([cv2.convertScaleAbs(l,alpha=.66),l,cv2.convertScaleAbs(l,alpha=.05)])
    gl_=cv2.addWeighted(cv2.GaussianBlur(l,(0,0),4),.12,cv2.GaussianBlur(l,(0,0),19),.18,0);im=cv2.add(im,cv2.resize(gl_,(W,H),interpolation=cv2.INTER_LINEAR))
    b=cv2.GaussianBlur(im,(0,0),1.1);return cv2.addWeighted(im,1.35,b,-.35,0)       # licht aanscherpen na het verkleinen
if __name__=='__main__':
    t0=time.time()
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1:]):cv2.imwrite(f'/tmp/w/k{i}.png',frame(i)[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]);print(i,round(time.time()-t0,1),flush=True)
    else:
        p=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -s {W}x{H} -pix_fmt rgb24 -r 24 -i - -an -vf scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd -c:v libx264 -preset ultrafast -crf 6 -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 /tmp/toren-4k.mkv'.split(),stdin=subprocess.PIPE)
        for i in range(N):
            p.stdin.write(frame(i).tobytes())
            if i%24==0:print(i,round(time.time()-t0),flush=True)
        p.stdin.close();assert p.wait()==0
