# Short 2, Gemini sheets in the reference-2 look: rembg isnet matte, then split each 3x2 sheet on its grid.
# -> cut/<name>_<i>.png, i = prompt number - 1 (row by row, left to right). Single images -> cut/<name>.png
import sys, numpy as np
from PIL import Image
from scipy import ndimage
from rembg import remove, new_session
U="../src/"
BOX={"S2G2":[(60,40,640,690),(620,330,1360,660),(1400,40,1940,630),(60,780,680,1240),(700,830,1200,1250),(1300,660,1960,1300)]}  # display 2000x1333 coords
SHEETS={"S2A":("236f3cde",1), "S2P1":("c0de0ee5",6), "S2P2":("b13bd122",6), "S2H":("2f7876e7",6), "S2G2":("85c55287",6)}
S=new_session("isnet-general-use")
def keep_big(al, frac=0.03):
    m=ndimage.binary_closing(al>60,iterations=4); lab,k=ndimage.label(m)
    if k==0: return al
    s=ndimage.sum(m,lab,range(1,k+1)); keep=np.isin(lab,np.where(s>frac*s.max())[0]+1)
    return al*ndimage.binary_dilation(keep,iterations=4)
def solid(al, er=4):
    core=ndimage.binary_erosion(ndimage.binary_fill_holes(al>110),iterations=er)
    return np.maximum(al,core*255.)
def white_key(rgb):
    # pale furniture on a white sheet: rembg drops it, so add everything clearly darker than the paper
    f=np.asarray(rgb,np.float32); d=255-f.min(2); sat=f.max(2)-f.min(2)
    m=ndimage.binary_fill_holes(ndimage.binary_closing(((d>22)&(sat>=9))|(d>90),iterations=3))   # grey floor shadow (no saturation) stays out
    m=ndimage.binary_opening(m,iterations=2); return ndimage.gaussian_filter(m*255.,1.2)
def fuzz_clean(rgb,al):
    # rembg keeps white specks around felt fur: keep only what is dark or coloured, plus what lies inside it (button eyes)
    f=np.asarray(rgb,np.float32); lum=f.mean(2); sat=f.max(2)-f.min(2)
    dark=ndimage.binary_closing((lum<115)|(sat>40),iterations=3); filled=ndimage.binary_fill_holes(dark)
    lab,k=ndimage.label(filled&~dark); keep=dark.copy()
    for c in range(1,k+1):   # white inside the felt: button eyes surround a pupil, stitches are thin; gaps between bodies are neither
        comp=lab==c
        if ndimage.binary_fill_holes(comp).sum()>comp.sum()*1.02 or comp.sum()<1000: keep|=comp
    return al*ndimage.gaussian_filter(ndimage.binary_dilation(keep,iterations=2)*1.,1)
FLOOR={"S2P2_2":0.07}   # barber chair: its cream base sits low, keep it
WKEY={"S2P1_1","S2P2_2","S2P1_5"}; FUZZ={"S2G2"}
CLEAR={"S2P2_4":(1475,0,9999,1040)}   # the shelf Gemini drew above his hand (sheet px x0,y0,x1,y1)
def save(rgb,al,path,floor_shadow=False):
    ys,xs=np.where(al>8); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    out=np.dstack([rgb,al.astype(np.uint8)])[y0:y1,x0:x1].copy()
    if floor_shadow:   # grey floor shadow under furniture -> real shadow: black, alpha from its darkness (bottom 18% only)
        f=out[...,:3].astype(np.float32); lum=f.mean(2); sat=f.max(2)-f.min(2); h=out.shape[0]
        band=FLOOR.get(path.split('/')[-1][:-4],0.18)
        sh=(sat<20)&(lum>140); sh[:int(h*(1-band))]=False
        sh=ndimage.binary_dilation(sh,iterations=2)&(lum>120); out[...,3]=np.where(sh,0,out[...,3]).astype(np.uint8)   # the engine draws its own soft shadow
    Image.fromarray(out,"RGBA").save(path); print(path,x1-x0,y1-y0)
for name,(i,n) in SHEETS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    im=Image.open(U+i+"-image.jpg").convert("RGB"); W,H=im.size; rgb=np.asarray(im)
    a=np.array(remove(im,session=S,only_mask=True)).astype(np.float32)
    a[int(H*0.93):,int(W*0.93):]=0                       # Gemini ✦ watermark
    if n==1: save(rgb,solid(keep_big(a)),f"cut/{name}.png"); continue
    for j in range(6):
        r,c=divmod(j,3); m=np.zeros_like(a); y0,y1=r*H//2,(r+1)*H//2; x0,x1=c*W//3,(c+1)*W//3
        if name in BOX: k=W/2000; x0,y0,x1,y1=[int(v*k) for v in BOX[name][j]]
        m[y0:y1,x0:x1]=np.array(remove(im.crop((x0,y0,x1,y1)),session=S,only_mask=True)).astype(np.float32)   # matte each cell alone: the whole-sheet matte drops small pieces
        nm=f"{name}_{j}"
        if nm in WKEY: wk=np.zeros_like(a); wk[y0:y1,x0:x1]=white_key(rgb[y0:y1,x0:x1]); m=np.maximum(m,wk)
        if nm in CLEAR: cx0,cy0,cx1,cy1=CLEAR[nm]; m[cy0:cy1,cx0:cx1]=0
        al=solid(keep_big(m))
        if name in FUZZ: al=fuzz_clean(rgb,al)
        save(rgb,al,f"cut/{nm}.png",floor_shadow=nm in WKEY)
