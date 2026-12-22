# Short 4: cut the vidIQ characters and split the Gemini sheets into pieces.
# python3 prep_sh4.py  (reads assets/src/sh4, writes assets/cut/sh4)
import os, numpy as np
from PIL import Image
from scipy import ndimage
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'prep3.py')).read()
exec(src[:src.index('for n in')])  # only cutfg()
S='assets/src/sh4/'; O='assets/cut/sh4/'; os.makedirs(O,exist_ok=True)
cutfg(S+'sh4_finger.jpeg').save(O+'finger.png')
# the doctor's white coat is nearly the sheet's white: only pure white joined to the edges counts as background
def cutwhite(path,thr=246):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    bg=(a.min(2)>thr)&((a.max(2)-a.min(2))<10); lab,n=ndimage.label(bg)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fg=~np.isin(lab,list(edge)); fg=ndimage.binary_opening(fg,iterations=2)
    l2,n2=ndimage.label(fg); sz=ndimage.sum(fg,l2,range(1,n2+1)); fg=ndimage.binary_fill_holes(l2==(np.argmax(sz)+1))
    al=ndimage.gaussian_filter(fg.astype(float),0.8)
    im=Image.fromarray(np.dstack([a,(al*255).astype(int)]).astype(np.uint8),'RGBA'); return im.crop(im.getbbox())
cutwhite(S+'sh4_doctor.jpeg').save(O+'doctor.png')
for n in ['g_cal','g_brain','g_tunnel']: cutfg(S+n+'.jpg').save(O+n[2:]+'.png')
def split(path,name,minpx=3000,grp=3,rowgap=120):
    A=np.asarray(cutfg(path,keep_largest=False,crop=False)); m=A[...,3]>40
    g=ndimage.binary_dilation(m,iterations=grp) if grp>3 else ndimage.binary_closing(m,iterations=3)
    lab,k=ndimage.label(g); out=[]
    for i in range(1,k+1):
        ys,xs=np.where((lab==i)&m)
        if len(xs)<minpx: continue
        sub=A.copy(); sub[lab!=i,3]=0
        out.append(((ys.min()+ys.max())/2,(xs.min()+xs.max())/2,Image.fromarray(sub,'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))))
    rows=sorted(out,key=lambda q:q[0]); res=[]; band=[]
    for q in rows:  # group into rows, then left to right
        if band and q[0]-band[0][0]>rowgap: res+=sorted(band,key=lambda z:z[1]); band=[]
        band.append(q)
    res+=sorted(band,key=lambda z:z[1])
    for j,q in enumerate(res): q[2].save(f'{O}{name}{j}.png')
    print(name,len(res),[q[2].size for q in res])
split(S+'sh4_men_sad.jpeg','sad',minpx=20000,rowgap=300)
split(S+'sh4_men_happy.jpeg','happy',minpx=20000,rowgap=300)
split(S+'g_beds.jpg','bed',minpx=20000)
split(S+'g_clouds.jpg','cloud',minpx=20000,grp=30,rowgap=200)
split(S+'g_suns.jpg','sun',minpx=20000,grp=6,rowgap=400)
split(S+'g_bottles.jpg','bot',minpx=8000,grp=6,rowgap=400)
split(S+'g_seesaw.jpg','saw',minpx=8000,grp=4,rowgap=200)
split(S+'g_dust.jpg','dust',minpx=3000)
# the two amber pill bottles came out as one piece: split at the empty column between them
im=Image.open(O+'bot3.png'); a=np.asarray(im)[...,3]>40; cols=a.sum(0); mid=im.width//2
gap=mid-60+int(np.argmin(cols[mid-60:mid+60]))
for j,(x0,x1) in enumerate(((0,gap),(gap,im.width))):
    p=im.crop((x0,0,x1,im.height)); p.crop(p.getbbox()).save(f'{O}pill{j}.png')
# calendar grid: find the dark printed lines
c=np.asarray(Image.open(O+'cal.png').convert('L')).astype(int)
dark=c<110; print('cal',c.shape,'cols',[i for i in range(1,c.shape[1]) if dark[:,i].sum()>c.shape[0]*0.4 and not dark[:,i-1].sum()>c.shape[0]*0.4],
 'rows',[i for i in range(1,c.shape[0]) if dark[i].sum()>c.shape[1]*0.5 and not dark[i-1].sum()>c.shape[1]*0.5])
# the felt creatures from the earlier short (a phone screenshot of the sheet): black felt balls, cut by colour
def cutcreatures():
    sh=Image.open(S+'creatures_screen.png').convert('RGB').crop((0,871,1206,1549))
    a=np.asarray(sh).astype(int); sat=a.max(2)-a.min(2)
    bg=(a.min(2)>120)&(sat<25)                     # white paper and its soft grey shadows
    lab,n=ndimage.label(bg); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fg=~np.isin(lab,list(edge)); fg=ndimage.binary_opening(fg,iterations=1)
    # white left inside the outline is background (between the ladder rungs) unless the black felt wraps it (the eyes)
    felt=ndimage.binary_fill_holes(ndimage.binary_closing(a.max(2)<90,iterations=2))
    cand,cn=ndimage.label(bg&~felt&fg); dark=a.max(2)<90
    for i in range(1,cn+1):
        h=cand==i; ys,xs=np.where(h); bh,bw=np.ptp(ys)+1,np.ptp(xs)+1
        eye=h.sum()<2200 and 0.65<bw/bh<1.5 and h.sum()/(bw*bh)>0.55   # eyes on the edge of the body are small and round
        if not eye: fg[h]=False
    g=ndimage.binary_dilation(fg,iterations=12); l2,k=ndimage.label(g); out=[]
    for i in range(1,k+1):
        m=fg&(l2==i)
        if m.sum()<3000: continue
        ys,xs=np.where(m); al=ndimage.gaussian_filter(m.astype(float),0.7)
        p=Image.fromarray(np.dstack([a,(al*255).astype(int)]).astype(np.uint8),'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
        out.append(((ys.min()+ys.max())/2,(xs.min()+xs.max())/2,p))
    out.sort(key=lambda q:(q[0]>339,q[1]))     # two rows of two
    for j,q in enumerate(out): q[2].save(f'{O}fuzz{j}.png')
    print('fuzz',[q[2].size for q in out])
cutcreatures()
# the climber's eye touches the open gap beside the ladder, so the cut above loses it: put it back by hand,
# and clear the white left between the rungs
f1=Image.open(O+'fuzz1.png'); A1=np.asarray(f1).copy(); rgb=A1[...,:3].astype(int)
white=(rgb.min(2)>185)&((rgb.max(2)-rgb.min(2))<30)
yy,xx=np.mgrid[:A1.shape[0],:A1.shape[1]]; ex,ey=104,70
eye=white&(np.hypot(xx-ex,yy-ey)<19)
A1[eye,3]=255; A1[white&~eye&(xx<150),3]=0
Image.fromarray(A1,'RGBA').save(O+'fuzz1.png')
