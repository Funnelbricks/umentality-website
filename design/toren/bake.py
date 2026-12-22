"""Rekent het licht op de toren uit met Cycles.
python bake.py proef 48     -> /tmp/w/proef.png
python bake.py bak 64       -> /tmp/w/licht.npy en /tmp/w/geo.npz"""
import bpy,sys,time,numpy as np
import model as M
from model import *
mode=sys.argv[1];spp=int(sys.argv[2]);D=60;AT=4096;PH=1024
charts=M.build();ltri,lside=M.logo()
# atlas
info=[]
for i,(P,uv,mask,mat,dens,win) in enumerate(charts):
    f=uv.reshape(-1,2);lo=f.min(0);ex=np.maximum(f.max(0)-lo,1e-6);px=np.maximum(np.ceil(ex*D*dens),2).astype(int)
    rot=px[0]<px[1];info.append((i,lo,ex,px[::-1] if rot else px,rot))
info.sort(key=lambda q:-q[3][1]);x=y=h=0;G=2;place={}
for i,lo,ex,px,rot in info:
    w,hh=px+2*G
    if x+w>AT:x=0;y+=h;h=0
    if y//PH!=(y+hh-1)//PH:x=0;y=(y//PH+1)*PH;h=0
    place[i]=(x+G,y+G,lo,ex,px,rot);x+=w;h=max(h,hh)
PAGES=(y+h+PH-1)//PH;AH=PAGES*PH;print('atlas',AT,'x',AH,flush=True)
V=[];F=[];FP=[];UA=[];UM=[];MI=[];WI=[];base=0
for i,(P,uv,mask,mat,dens,win) in enumerate(charts):
    n,m=P.shape[:2];x,y,lo,ex,px,rot=place[i];q=(uv-lo)/ex
    if rot:q=q[...,::-1]
    a=(q*(px-1)+.5+[x,y])/[AT,AH]
    V.append(P.reshape(-1,3));UA.append(a.reshape(-1,2));UM.append(uv.reshape(-1,2));WI.append(np.full(n*m,win))
    I,J=np.mgrid[:n-1,:m-1]
    if mask is not None:I,J=I[mask],J[mask]
    I,J=I.ravel(),J.ravel();k=base+I*m+J
    F.append(np.stack([k,k+m,k+m+1,k+1],1));MI.append(np.full(len(k),mat+(16 if mat==GLASS and win>=1000 else 0)));FP.append(np.full(len(k),y//PH));base+=n*m
V=np.vstack(V);F=np.vstack(F);UA=np.vstack(UA);UM=np.vstack(UM);MI=np.concatenate(MI);WI=np.concatenate(WI);FP=np.concatenate(FP)
# waakzaam: driehoekige punten van de parasols mogen samenvallen
bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,V,F):
    me=bpy.data.meshes.new(name);me.from_pydata(V.tolist(),[],F.tolist());ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);return ob
obs=[]
for p in range(PAGES):
    f=F[FP==p];use,inv=np.unique(f,return_inverse=True);inv=inv.reshape(-1,4)
    ob=mesh(f'toren{p}',V[use],inv);me=ob.data;me.shade_smooth();loops=f.ravel()
    q=UA[loops]*[1,PAGES]-[0,p]
    for nm,U in(('atlas',q),('meter',UM[loops])):
        l=me.uv_layers.new(name=nm);l.data.foreach_set('uv',U.astype('f').ravel())
    obs.append((ob,use,MI[FP==p]))
sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.max_bounces=4;cy.diffuse_bounces=3;cy.glossy_bounces=1
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
bake=[bpy.data.images.new(f'licht{p}',AT,PH,float_buffer=True,alpha=False) for p in range(PAGES)];targets=[]
class T:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.o=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,k,**p):
        q=s.t.nodes.new('ShaderNode'+k)
        for a,b in p.items():
            if a.startswith('i_'):q.inputs[a[2:].replace('_',' ')].default_value=b
            else:setattr(q,a,b)
        return q
    def l(s,a,b):s.t.links.new(a,b)
def finish(t,shader):
    t.l(shader,t.o.inputs[0]);im=t.n('TexImage');im.image=bake[0];targets.append(im);t.t.nodes.active=im;return t.m
def plain(name,col,var=.25,scale=6.,bump=0,emit=None):
    t=T(name)
    if emit:
        e=t.n('Emission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=emit;return finish(t,e.outputs[0])
    g=t.n('NewGeometry');no=t.n('TexNoise',i_Scale=scale,i_Detail=6.);t.l(g.outputs['Position'],no.inputs['Vector'])
    r=t.n('MapRange');r.inputs[1].default_value=.3;r.inputs[2].default_value=.7;r.inputs[3].default_value=1-var;r.inputs[4].default_value=1+var;t.l(no.outputs[0],r.inputs[0])
    mu=t.n('VectorMath',operation='SCALE');mu.inputs[0].default_value=col;t.l(r.outputs[0],mu.inputs['Scale'])
    b=t.n('BsdfDiffuse');t.l(mu.outputs[0],b.inputs[0])
    if bump:
        bu=t.n('Bump');bu.inputs['Distance'].default_value=bump;t.l(no.outputs[0],bu.inputs['Height']);t.l(bu.outputs[0],b.inputs['Normal'])
    return finish(t,b.outputs[0])
def brick(name,head):
    t=T(name);uv=t.n('UVMap',uv_map='meter');br=t.n('TexBrick',offset=.5);t.l(uv.outputs[0],br.inputs['Vector'])
    for k,v in{'Scale':1.,'Mortar Size':.0065,'Mortar Smooth':.35,'Bias':0.,'Brick Width':.225,'Row Height':.0667}.items():br.inputs[k].default_value=v
    br.inputs['Color1'].default_value=(.085,.045,.035,1);br.inputs['Color2'].default_value=(.215,.108,.082,1);br.inputs['Mortar'].default_value=(.19,.155,.13,1)
    g=t.n('NewGeometry')
    mp=t.n('Mapping');mp.inputs['Scale'].default_value=(.55,.55,.09);t.l(g.outputs['Position'],mp.inputs[0])
    a=t.n('TexNoise',i_Scale=1.,i_Detail=7.);t.l(mp.outputs[0],a.inputs['Vector'])
    b=t.n('TexNoise',i_Scale=.33,i_Detail=5.);t.l(g.outputs['Position'],b.inputs['Vector'])
    s=t.n('Math',operation='ADD');t.l(a.outputs[0],s.inputs[0]);t.l(b.outputs[0],s.inputs[1])
    r=t.n('MapRange');[setattr(r.inputs[i],'default_value',v) for i,v in((1,.72),(2,1.28),(3,.55),(4,1.35))];t.l(s.outputs[0],r.inputs[0])
    sep=t.n('SeparateXYZ');t.l(uv.outputs[0],sep.inputs[0])
    w=t.n('Math',operation='MODULO');w.inputs[1].default_value=.2668;t.l(sep.outputs[1],w.inputs[0])
    c=t.n('Math',operation='LESS_THAN');c.inputs[1].default_value=.0667;t.l(w.outputs[0],c.inputs[0])
    d=t.n('MapRange');d.inputs[3].default_value=1.;d.inputs[4].default_value=.62 if head else .9;t.l(c.outputs[0],d.inputs[0])
    m=t.n('Math',operation='MULTIPLY');t.l(r.outputs[0],m.inputs[0]);t.l(d.outputs[0],m.inputs[1])
    mu=t.n('VectorMath',operation='SCALE');t.l(br.outputs[0],mu.inputs[0]);t.l(m.outputs[0],mu.inputs['Scale'])
    bs=t.n('BsdfDiffuse');t.l(mu.outputs[0],bs.inputs[0])
    hh=t.n('Math',operation='ADD');t.l(br.outputs[1],hh.inputs[0])
    k=t.n('Math',operation='MULTIPLY');k.inputs[1].default_value=2.2 if head else .3;t.l(c.outputs[0],k.inputs[0]);t.l(k.outputs[0],hh.inputs[1])
    bu=t.n('Bump',invert=True);bu.inputs['Distance'].default_value=.012;t.l(hh.outputs[0],bu.inputs['Height']);t.l(bu.outputs[0],bs.inputs['Normal'])
    return finish(t,bs.outputs[0])
def photo_brick(name):   # echt metselwerk uit de foto, gespiegeld herhaald
    t=T(name);uv=t.n('UVMap',uv_map='meter');m=t.n('Mapping');m.inputs['Scale'].default_value=(1/3.9,1/6.4,1);t.l(uv.outputs[0],m.inputs[0])
    im=t.n('TexImage',extension='MIRROR');im.image=bpy.data.images.load('/tmp/w/steen.png');t.l(m.outputs[0],im.inputs[0])
    b=t.n('BsdfDiffuse');t.l(im.outputs[0],b.inputs[0]);return finish(t,b.outputs[0])
warm=(1.,.56,.24)
mats=[photo_brick('baksteen'),photo_brick('kop'),plain('beton',(.42,.385,.33),.22,1.3),plain('kozijn',(.16,.21,.18),.08),plain('glas',(.01,.012,.014),0),plain('metaal',(.03,.032,.035),.1),
 plain('zonnescherm',(.010,.070,.048),.12,2.),plain('dak',(.05,.05,.05)),plain('gras',(.028,.042,.018),.5,1.1),plain('pad',(.17,.15,.125),.25,2.5),plain('haag',(.02,.045,.014),.75,9.,.09),
 plain('paneel',(.16,.165,.15),.1),plain('parasol',(.10,.014,.012),.1),plain('x',(0,0,0)),plain('y',(0,0,0)),plain('lamp',warm,emit=9.)]
lit=plain('raam aan',warm,emit=1.15)
for ob,_,mi in obs:
    for m in mats+[lit]:ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',np.where(mi>=16,16,mi).astype('i'))
# lichtreclame
lo=mesh('logo',ltri.reshape(-1,3),np.arange(len(ltri)*3).reshape(-1,3));lo.data.materials.append(plain('lime',(.40,1.,.006),emit=1.2))
ls=mesh('logorand',lside.reshape(-1,3),np.arange(len(lside)*4).reshape(-1,4));ls.data.materials.append(plain('limerand',(.40,1.,.006),emit=.8))
import math
q=[M.rad(a) for a in np.linspace(0,tau,97)];mesh('schaduw',np.array([p*7.6+M.Z*z for p in q for z in(0,36.)]),np.array([[2*i,2*i+2,2*i+3,2*i+1] for i in range(96)]))
def sun(az,el,s,c,ang):
    l=bpy.data.lights.new('z','SUN');l.energy=s;l.color=c;l.angle=math.radians(ang);o=bpy.data.objects.new('z',l);bpy.context.collection.objects.link(o)
    a,e=math.radians(az),math.radians(el);import mathutils
    d=mathutils.Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sun(8,42,2.3,(1.,.97,.92),1.5)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.72,.84,1.,1);bg.inputs[1].default_value=.42
t0=time.time()
if mode=='proef':
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(co);sc.camera=co
    import mathutils
    e=mathutils.Vector((0,-54,5));co.location=e;co.rotation_euler=(mathutils.Vector((0,0,25))-e).to_track_quat('-Z','Y').to_euler()
    cam.sensor_fit='VERTICAL';cam.angle=math.radians(50);sc.render.resolution_x=1000;sc.render.resolution_y=1200;cy.use_denoising=True
    sc.render.filepath='/tmp/w/proef.png';bpy.ops.render.render(write_still=True)
else:
    sc.render.bake.margin=3;out=np.zeros((AH,AT,3),'f2');NO=np.zeros((len(V),3),'f')
    for p,(ob,use,_) in enumerate(obs):
        for q in bpy.context.selected_objects:q.select_set(False)
        bpy.context.view_layer.objects.active=ob;ob.select_set(True);me=ob.data
        me.uv_layers.active=me.uv_layers['atlas'];me.uv_layers['atlas'].active_render=True
        for im in targets:im.image=bake[p]
        bpy.ops.object.bake(type='COMBINED',use_clear=True)
        px=np.empty(AT*PH*4,'f');bake[p].pixels.foreach_get(px);out[p*PH:(p+1)*PH]=px.reshape(PH,AT,4)[...,:3]
        no=np.empty(len(use)*3,'f');me.vertices.foreach_get('normal',no);NO[use]=no.reshape(-1,3)
        print('deel',p+1,'van',PAGES,round(time.time()-t0),'s',flush=True)
    np.save('/tmp/w/licht.npy',out)
    np.savez('/tmp/w/geo.npz',V=V.astype('f'),F=F,MI=MI,UA=UA.astype('f'),UM=UM.astype('f'),WI=WI,N=NO,ltri=ltri,lside=lside)
print('klaar in',round(time.time()-t0),'s',flush=True)
