"""Render from root, with local source films specified in the README."""
import cv2 as cv,numpy as np,subprocess as sp,sys,glob,os
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
cv.setNumThreads(2)
lime=(10,255,186)
mode=sys.argv[1]
test='proof' in sys.argv
uhd='4k' in sys.argv          # 2160 beeldlijnen in plaats van 1440 (hero) of 1080 (film)
hero=mode=='hero'
W,H=((2880,2160) if uhd else (1920,1440)) if hero else ((3840,2160) if uhd else (1920,1080))
SC=W/1280 if not hero else W/1920*1.5   # schaal van titels en verschuivingen
clips=[]
def shot(end,source,time,x=.5,y=.5,scale=1,speed=1,push=.04):
 clips.append((round(end*24),source,time,x,y,scale,speed,push))
if hero:
 shot(5.5,'T',0,push=0)
 shot(6.5,'S',4.53,.54,.371,.607,1,.028)
 shot(7.5,'S',25,.388,.369,.61,.72,.035)
 shot(8.5,'S',33.15,.62,.44,.735,.97,-.04)
 shot(9.25,'S',36.91,.677,.48,.812,.94)
 shot(10,'S',61.45,.64,.525,.77,.96)
 shot(11.5,'V',45.12,.496,.5,1,1.05,0)
 shot(13,'V',83.56,.469,.50,.992,1.22,-.024)
 shot(18,'T',13,push=0)
else:
 shot(2.5,'T',0,.579,.447,1,1,.038)
 shot(4,'S',4.38,.535,.372,.61,1.58,-.035)
 shot(5,'S',24.98,.377,.371,.61,.75,.035)
 shot(5.5,'S',48.76,.655,.506,.568,1.12)
 shot(6,'S',47.79,.627,.373,.61,1.23)
 shot(7,'S',33.14,.616,.37,.605,1.26)
 shot(8,'S',61.41,.648,.575,.568,.784,-.04)
 shot(9,'S',36.9,.65,.387,.58,.827,.035)
 shot(10,'S',38.9,.635,.48,.594,.78)
 shot(11,'S',59.46,.63,.373,.609,.8)
 shot(12,'S',54.54,.522,.362,.61,.748)
 shot(13.5,'V',44.98,.5,.5,1,1.17,.028)
 shot(15,'V',48.05,.5,.5,1,1.025,.016)
 shot(16.5,'V',40.52,.5,.5,1,1.06,0)
 shot(18,'V',31.60,.5,.5,1,1.1,-.016)
 shot(19,'S',10.27,.45,.37,.604,.825,.02)
 shot(20,'S',55.5,.659,.435,.566,.75)
 shot(21,'S',15.74,.44,.367,.606,.986)
 shot(22,'S',50.66,.645,.367,.605,.766)
 shot(23,'S',60.49,.491,.37,.61,.726)
 shot(24,'S',14.24,.57,.373,.605,.8)
 shot(26,'V',83.35,.49,.5,.996,1.22,-.012)
 shot(28,'T',15.71,.587,.415,.98,1,.035)
 shot(30,'B',0)
root='design/film/'
v={'V':glob.glob('/tmp/real/vs*mp4'),'S':glob.glob('/tmp/real/sport*mp4'),'T':['/tmp/toren-4k.mkv']}
caps={k:cv.VideoCapture(p[0],cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,3]) for k,p in v.items() if p}
Y,X=np.mgrid[0:H,0:W].astype('f')
X/=W;Y/=H
tilt=X+.148*Y
vign=np.clip(1.05-.96*((X-.52)**2+(Y-.48)**2),.42,1)
if hero:vign*=.99-.61*np.maximum(0,(.58-X)/.58)**1.1-.27*np.maximum(0,(Y-.72)/.28)
vign=np.round(255*vign).astype(np.uint8)
vig=cv.merge([vign]*3)
L=np.arange(256,dtype='f')/255
def lut(p):
 return np.clip(np.round(255*np.stack((p*1.018+.009,p*1.012+.006,p*.984+.006),axis=1)),0,255).astype(np.uint8)[None]
tables={s:lut((L-.42)*c+.406) for s,c in [('S',1.008),('V',1.18)]}
masks={}
def stamp(txt,size,color,x,y,align='left',face='anton'):
 key=(txt,size,color,x,y,align,face)
 if key in masks:return masks[key]
 size,x,y=round(size*SC),round(x*SC),round(y*SC)
 f=ImageFont.truetype('/tmp/'+face+'.ttf',size)
 box=f.getbbox(txt)
 w,h=box[2]-box[0],box[3]-box[1]
 k=SC/1.5
 img=Image.new('L',(w+round(24*k),h+round(10*k)))
 ImageDraw.Draw(img).text((8*k-box[0],4*k-box[1]),txt,font=f,fill=255)
 skew=-.123 if face=='anton' else 0
 a=cv.warpAffine(np.array(img),np.float32([[1,skew,(-skew*h)+x-(w/2 if align=='center' else 0)],[0,1,y]]),(W,H))
 masks[key]=(a,color);return masks[key]
def put(img,key,trans=0,fade=1):
 a,c=key
 if trans:a=cv.warpAffine(a,np.float32([[1,0,trans],[0,1,0]]),(W,H))
 if fade<1:a=cv.convertScaleAbs(a,alpha=fade)
 idx=a>0
 k=a[idx,None].astype('f')/255
 img[idx]=img[idx]*(1-k)+np.asarray(c)*k
def grade(im,src):
 if src=='T':return im
 mono=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
 img=cv.LUT(cv.cvtColor(mono,cv.COLOR_GRAY2BGR),tables[src])
 im=cv.addWeighted(img,.96 if hero else .79,im,.04 if hero else .21,0)
 # Preserve detail after scaling down from the original camera frame.
 soft=cv.GaussianBlur(im,(0,0),1.25)
 im=cv.addWeighted(im,1.31 if src=='S' else 1.24,soft,-.31 if src=='S' else -.24,0)
 return cv.multiply(im,vig,scale=1/255)
def wipe(img,n,start,d=11):
 k=(n-start+d//2)/d
 if k<0 or k>1:return
 p=1.77*k-.25
 for a,size,clr in [(0,.154,lime),(-.193,.032,(15,18,18)),(-.211,.011,lime),(.181,.012,lime)]:
  cut=np.abs(tilt-(p+a))<size*.5
  img[cut]=clr
def textfx(im,n,donker=True):
 t=n/24
 for start,end,top,bottom,x,y,sz in [(0.23,2.4,'WATERTOREN','VLAARDINGEN',65,440,83),(4,5.46,'FYSIEK','STERK.',782,266,131),(12,13.43,'MENTAAL','FIT.',720,260,116),(24,25.9,'','SAMEN.',390,56,138)]:
  if start<=t<end:
   dark=np.clip(1.1-np.abs(X-(.03 if x<300 else .94)) *1.8,0,1) if top else np.clip(1.1-Y*2.15,0,1)
   shade=cv.convertScaleAbs(255*(1.-.72*dark))
   if donker:im=cv.multiply(im,cv.merge([shade]*3),scale=1/255)
   for i,txt in enumerate([top,bottom] if top else [bottom]):
    dt=t-start-i*.083
    if not txt or dt<0:continue
    shift=-int(231*SC/1.5*max(0,1-dt/.22)**3)
    vis=min(1.,dt*13,(end-t)*12)
    put(im,stamp(txt,sz,(249,249,244) if txt==top else lime,x,y+int(sz*1.065)*i),shift,vis)
 if t>=28:
  base=stamp('UMENTALITY',141,(255,255,250),605,233,'center')
  put(im,base,-int(92*SC/1.5*max(0,1-(t-28)*6)**3),min(1,(30-t)*4))
  put(im,stamp('FYSIEK STERK.   MENTAAL FIT.',35,lime,632,432,'center','font7'),0,max(0,min((t-28.16)*6,1,(30-t)*4)))
  put(im,stamp('SPORTterras    /    sHARINGtheSWIMming',22,(177,177,177),632,609,'center','font4'),0,max(0,min((t-28.23)*6,1,(30-t)*4)))
 return im
def main():
 output='dist/'+('hero.mp4' if hero else 'umentality-film.mp4')
 if not test:
  cmd=f'ffmpeg -loglevel error -y -f rawvideo -vcodec rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - '.split()
  if not hero:cmd+='-i /tmp/score.wav -af volume=-4.5dB -c:a aac -b:a 160k'.split()
  br=8800 if hero else 5750
  cmd+=f'-vf scale=out_color_matrix=bt709 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset medium -crf 17 -maxrate {br}k -bufsize {br*2}k -threads 5 -pix_fmt yuv420p -g 48 -movflags +faststart {output}'.split()
  proc=sp.Popen(cmd,stdin=sp.PIPE)
 start=0; proof=[]
 for end,src,ts,x,y,scale,speed,push in clips:
  if src!='B':
   cap=caps[src];rate=cap.get(5)
   first=round(ts*rate)
   cap.set(1,first)
   prev=-1
  for j in ([int(.53*(end-start))] if test else range(end-start)):
   n=j+start
   if src=='B':im=np.full((H,W,3),7,np.uint8)
   else:
    read=round(j*speed*rate/24)
    if read!=prev:
     for it in range(prev+1,read):cap.grab()
     ok,raw=cap.read(); assert ok,(src,ts,n,read)
     prev=read
    zh,zw=raw.shape[:2]
    zoom=scale*(1-abs(push)*(j/(end-start) if push>=0 else 1-j/(end-start)))
    hh=round(min(zh,zw*H/W)*zoom);ww=round(hh*W/H)
    x0=max(0,min(zw-ww,round(x*zw-ww/2)));y0=max(0,min(zh-hh,round(y*zh-hh/2)))
    if src=='S':y0=max(round(.057*zh),min(round(.94*zh)-hh,y0))
    region=raw[y0:y0+hh,x0:x0+ww]
    im=cv.resize(region,(W,H),interpolation=cv.INTER_LANCZOS4 if ww<W else cv.INTER_AREA) if ww!=W or hh!=H else region.copy()
    im=grade(im,src)
   if not hero:im=textfx(im,n)
   for tr in ([132,312] if hero else [60,288,432,624]):wipe(im,n,tr,11 if hero else 8)
   if test:proof.append(cv.resize(im,(300,round(H*300/W))))
   else:proc.stdin.write(im.tobytes())
  print(mode,end/24,flush=True)
  start=end
 if test:
  while len(proof)%4:proof.append(np.zeros_like(proof[0]))
  cv.imwrite('/tmp/'+mode+'proof.jpg',np.vstack([np.hstack(proof[i:i+4]) for i in range(0,len(proof),4)]),[cv.IMWRITE_JPEG_QUALITY,94])
 else:
  proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':main()
