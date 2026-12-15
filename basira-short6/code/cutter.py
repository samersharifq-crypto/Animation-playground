# Short 6: white-sheet cutter with PIL only (no rembg/scipy): flood the paper from the border, split the rest into
# pieces (top row then bottom row, right->left is NOT used: left->right), big enclosed white gaps become see-through.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC="/mnt/project-files/basira/short6/src/"; OUT="/mnt/project-files/basira/short6/code/cut/"
def flood_bg(pale):
    """pale: bool array. returns bool array of pale pixels connected to the border"""
    H,W=pale.shape; L=Image.fromarray(np.pad(pale,1,constant_values=True).astype(np.uint8)*200).copy()
    ImageDraw.floodfill(L,(0,0),100,thresh=0); return (np.asarray(L)==100)[1:-1,1:-1]
def mx(m,r): return np.asarray(Image.fromarray(m.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(2*r+1)))>127
def mn(m,r): return np.asarray(Image.fromarray(m.astype(np.uint8)*255).filter(ImageFilter.MinFilter(2*r+1)))>127
def components(m, min_px):
    L=Image.fromarray(m.astype(np.uint8)*255); a=np.asarray(L).copy(); comps=[]; lab=10
    Lw=L.copy()
    while True:
        arr=np.asarray(Lw)
        idx=np.flatnonzero(arr==255)
        if len(idx)==0 or lab>250: break
        y,x=divmod(idx[0],arr.shape[1]); ImageDraw.floodfill(Lw,(int(x),int(y)),lab,thresh=0)
        c=np.asarray(Lw)==lab
        if c.sum()>=min_px: comps.append(c)
        lab+=1
    return comps
def cut_sheet(name, thr=228, sat=24, barrier=False, merge=14, min_frac=0.004, hole_frac=0.002):
    if name in ("L6_lab_objects","C8_objects","M6_mouse","M6_oldmouse_fix","MH6_mouse_heads","SC6_scientist"): hole_frac=1.0
    if name in ("L6_lab_objects","MH6_mouse_heads","SC6_scientist","M6_oldmouse_fix"): barrier=True
    im=Image.open(SRC+name+".jpg").convert("RGB"); rgb=np.asarray(im); H,W=rgb.shape[:2]; f=rgb.astype(np.int16)
    pale=(f.min(2)>thr)&((f.max(2)-f.min(2))<sat)
    if barrier:   # white objects (lab coat, watch face, pale fur): only paper-white floods, and never across an edge
        L=im.convert("L").filter(ImageFilter.GaussianBlur(1.2)); e=np.asarray(L.filter(ImageFilter.FIND_EDGES))>5; e[:4]=False; e[-4:]=False; e[:,:4]=False; e[:,-4:]=False
        pale=(f.min(2)>243)&((f.max(2)-f.min(2))<12)&~mx(e,1)
    bg=flood_bg(pale)
    shadow=(f.min(2)>165)&(not barrier)&((f.max(2)-f.min(2))<14)              # grey floor shadow next to the paper
    bg=bg|(flood_bg(pale|shadow)&shadow)
    fg=~bg; fg=mn(mx(fg,2),2); fg=mx(mn(fg,2),2)
    fg[int(H*0.88):,int(W*0.92):]=False                          # Gemini ✦
    holes=pale&fg&~mx(~pale,3)                                   # enclosed white paper (between arm and body)
    for c in components(holes, hole_frac*H*W): fg&=~c
    grp=mx(fg,merge)
    if name=="MH6_mouse_heads":
        for k in (1,2): grp[:,k*W//3-30:k*W//3+30]=False; fg[:,k*W//3-30:k*W//3+30]=False
    comps=components(grp, min_frac*H*W)
    items=[]
    for c in comps:
        m=c&fg; ys,xs=np.where(m); items.append(((ys.min()+ys.max())/2,(xs.min()+xs.max())/2,m))
    rows=sorted(items,key=lambda p:p[0]); # group by rows: a new row when the centre jumps > H/4
    out=[];cur=[]
    for it in rows:
        if cur and it[0]-cur[0][0]>H*0.25: out+=sorted(cur,key=lambda p:p[1]); cur=[]
        cur.append(it)
    out+=sorted(cur,key=lambda p:p[1]); res=[]
    for j,(_,_,m) in enumerate(out):
        al=np.asarray(Image.fromarray(m.astype(np.uint8)*255).filter(ImageFilter.GaussianBlur(1.0)))
        ys,xs=np.where(al>10); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        Image.fromarray(np.dstack([rgb,al])[y0:y1,x0:x1],"RGBA").save(OUT+f"{name}_{j}.png"); res.append((f"{name}_{j}",x1-x0,y1-y0,int((x0+x1)/2),int((y0+y1)/2)))
    return res
if __name__=="__main__":
    for n in sys.argv[1:]:
        for r in cut_sheet(n): print(*r)
