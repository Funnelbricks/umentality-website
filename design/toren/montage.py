"""Zet de toren in de openingsvideo en de film, in 4K. Sportbeelden, titels en muziek blijven gelijk.
Vanuit de hoofdmap, na render.py: python design/toren/montage.py hero|film <bestaande video> <uitvoer.mkv>
De sportbeelden komen uit de bestaande video en worden vergroot; titels en strepen worden opnieuw in 4K getekend."""
import sys,cv2 as cv,numpy as np,subprocess as sp
mode,old,out=sys.argv[1:4];sys.argv=['cut.py',mode,'4k'];sys.path.insert(0,'design/film')
import cut as c
W,H=c.W,c.H;total=432 if c.hero else 720
o=cv.VideoCapture(old);cap=cv.VideoCapture('/tmp/toren-4k.mkv')
rng=np.random.default_rng(5);tegel=[cv.merge([cv.GaussianBlur(rng.normal(0,1,(H+256,W+256)).astype('f4'),(0,0),.7)]*3) for _ in range(1)]
g=tegel[0];g/=g.std();plus=np.clip(np.round(g*1),0,8).astype('u1');korrel={k:(np.clip(np.round(g*k),0,20).astype('u1'),np.clip(np.round(-g*k),0,20).astype('u1')) for k in(1.0,2.2)}
def film(im,k):
    a,b=korrel[k];y,x=rng.integers(0,256,2);return cv.subtract(cv.add(im,a[y:y+H,x:x+W]),b[y:y+H,x:x+W])
p=sp.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset ultrafast -crf 8 -pix_fmt yuv420p {out}'.split(),stdin=sp.PIPE)
start=0;FX,FY=.592,.26        # het punt waar de camera naartoe kruipt: het logo
for end,src,ts,x,y,scale,speed,push in c.clips:
    if src=='T':cap.set(cv.CAP_PROP_POS_FRAMES,round(ts*24))
    for n in range(start,end):
        ok,im=o.read();assert ok,n
        if src=='T':
            ok,raw=cap.read();assert ok,n
            if c.hero:im=raw[:,568:568+W].copy()
            else:
                z=1-abs(push)*(n-start)/(end-start);hh,ww=H*z,W*z;M=np.float32([[1/z,0,-(W-ww)*FX/z],[0,1/z,-(H-hh)*FY/z]])
                im=cv.warpAffine(raw,M,(W,H),flags=cv.INTER_CUBIC) if z<1 else raw;im=c.textfx(im,n)
            im=film(im,1.0)
        elif src=='B':im=c.textfx(np.full((H,W,3),7,np.uint8),n)
        else:
            im=cv.resize(im,(W,H),interpolation=cv.INTER_LANCZOS4);b=cv.GaussianBlur(im,(0,0),1.7);im=film(cv.addWeighted(im,1.55,b,-.55,0),2.2)
            if not c.hero:im=c.textfx(im,n,donker=False)
        for tr in([132,312] if c.hero else [60,288,432,624]):c.wipe(im,n,tr,11 if c.hero else 8)
        assert im.shape==(H,W,3);p.stdin.write(im.tobytes())
    start=end;print(mode,end,flush=True)
p.stdin.close();assert p.wait()==0 and start==total
