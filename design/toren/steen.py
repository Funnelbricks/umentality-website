"""Haalt een vlak stuk metselwerk recht uit de foto, voor de delen die de foto niet laat zien."""
import cv2,numpy as np
from math import radians
import foto as F
u=F.unpack(np.load('/tmp/w/cam1.npy'));im=cv2.imread('/tmp/w/foto1.png')
W,H=780,1280;a,z=np.meshgrid(np.linspace(radians(-6),radians(-6)+3.9/F.R,W),np.linspace(33.6,27.2,H))
q=F.proj((F.R*F.rad(a)+z[...,None]*[0,0,1.]).reshape(-1,3),u['c']).astype('f')
o=cv2.remap(im,q[:,0].reshape(H,W),q[:,1].reshape(H,W),cv2.INTER_LANCZOS4)
lo=cv2.GaussianBlur(o.astype('f'),(0,0),120);o=np.clip(o*(o.mean((0,1))/lo)**.8,0,255).astype('u1');cv2.imwrite('/tmp/w/steen.png',o)
