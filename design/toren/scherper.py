"""Vergroot een foto vier keer en maakt hem scherper, op de eigen computer (pip install torch spandrel).
python scherper.py model.safetensors invoer.png uitvoer.png [x0 y0 x1 y1]
Modellen: 4xNomosWebPhoto_RealPLKSR (snel) en 4xNomosWebPhoto_atd (mooist) van Philip Hofmann, CC BY 4.0,
https://github.com/Phhofm/models/releases"""
import sys,time,numpy as np,cv2,torch
from spandrel import ModelLoader
torch.set_num_threads(2);torch.set_grad_enabled(False)
m=ModelLoader(device='cpu').load_from_file(sys.argv[1]);m.eval()
im=cv2.imread(sys.argv[2])[:,:,::-1]
if len(sys.argv)>4:
    x0,y0,x1,y1=map(int,sys.argv[4:8]);im=im[y0:y1,x0:x1]
S=m.scale;H,W=im.shape[:2];T=192;P=24
out=np.zeros((H*S,W*S,3),'f4');wt=np.zeros((H*S,W*S,1),'f4');t0=time.time()
ys=list(range(0,max(H-T,0)+1,T-2*P));xs=list(range(0,max(W-T,0)+1,T-2*P))
if ys[-1]+T<H:ys.append(H-T)
if xs[-1]+T<W:xs.append(W-T)
n=0
for y in ys:
    for x in xs:
        p=im[y:y+T,x:x+T].astype('f4')/255;h,w=p.shape[:2]
        o=m(torch.from_numpy(p.transpose(2,0,1).copy())[None]).clamp(0,1)[0].numpy().transpose(1,2,0)
        ry=np.minimum(np.arange(h*S)+1,np.arange(h*S)[::-1]+1)/(P*S);rx=np.minimum(np.arange(w*S)+1,np.arange(w*S)[::-1]+1)/(P*S)
        a=(np.clip(ry,.001,1)[:,None]*np.clip(rx,.001,1)[None])[...,None].astype('f4')
        out[y*S:(y+h)*S,x*S:(x+w)*S]+=o*a;wt[y*S:(y+h)*S,x*S:(x+w)*S]+=a;n+=1
    print(n,'van',len(ys)*len(xs),round(time.time()-t0),'s',flush=True)
cv2.imwrite(sys.argv[3],np.round(np.clip(out/wt,0,1)*255).astype('u1')[:,:,::-1])
