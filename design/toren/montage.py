"""Zet de nieuwe toren in de openingsvideo en de film. Sportbeelden, titels en muziek blijven gelijk.
Vanuit de hoofdmap, na render.py: python design/toren/montage.py hero|film <bestaande video> <uitvoer.mkv>"""
import sys,os,cv2 as cv,subprocess as sp
mode,old,out=sys.argv[1:4];sys.argv=['cut.py',mode];sys.path.insert(0,'design/film')
os.makedirs('/tmp/real',exist_ok=True)
for n in('vs.mp4','sport.mp4'):
    if not os.path.exists('/tmp/real/'+n):os.symlink('/tmp/tower-hq.mp4','/tmp/real/'+n)
import cut as c
W,H=c.W,c.H;total=432 if c.hero else 720
o=cv.VideoCapture(old);T=[]
cap=cv.VideoCapture('/tmp/tower-hq.mp4')
p=sp.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset veryfast -crf 9 -pix_fmt yuv420p {out}'.split(),stdin=sp.PIPE)
start=0;n=0
for end,src,ts,x,y,scale,speed,push in c.clips:
    if src=='T':cap.set(1,round(ts*24))
    for n in range(start,end):
        ok,im=o.read();assert ok,n
        if src=='T':
            ok,raw=cap.read();assert ok
            j=n-start;zoom=scale*(1-abs(push)*(j/(end-start)));zh,zw=raw.shape[:2]
            hh=round(min(zh,zw*H/W)*zoom);ww=round(hh*W/H)
            x0=max(0,min(zw-ww,round(x*zw-ww/2)));y0=max(0,min(zh-hh,round(y*zh-hh/2)))
            im=cv.resize(raw[y0:y0+hh,x0:x0+ww],(W,H),interpolation=cv.INTER_CUBIC) if (ww,hh)!=(W,H) else raw[y0:y0+hh,x0:x0+ww].copy()
            if not c.hero:im=c.textfx(im,n)
            for tr in([132,312] if c.hero else [60,288,432,624]):c.wipe(im,n,tr,11 if c.hero else 8)
        p.stdin.write(im.tobytes())
    start=end
p.stdin.close();assert p.wait()==0 and start==total
