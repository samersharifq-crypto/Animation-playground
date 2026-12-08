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
def fuzz_clean(rgb,al,edge_eyes=False):
    # rembg keeps white specks around felt fur: keep only what is dark or coloured, plus what lies inside it (button eyes)
    f=np.asarray(rgb,np.float32); lum=f.mean(2); sat=f.max(2)-f.min(2)
    dark=ndimage.binary_closing((lum<115)|(sat>40),iterations=3); filled=ndimage.binary_fill_holes(dark)
    lab,k=ndimage.label(filled&~dark); keep=dark.copy()
    for c in range(1,k+1):   # white inside the felt: button eyes surround a pupil, stitches are thin; gaps between bodies are neither
        comp=lab==c
        if ndimage.binary_fill_holes(comp).sum()>comp.sum()*1.02 or comp.sum()<1000: keep|=comp
    if not edge_eyes: return al*ndimage.gaussian_filter(ndimage.binary_dilation(keep,iterations=2)*1.,1)
    big=ndimage.binary_opening((al>200)&~dark&~keep,iterations=4); lab,k=ndimage.label(big)   # eyes on the edge of the silhouette: big ROUND white blobs
    for c,sl in enumerate(ndimage.find_objects(lab),1):
        h,w=sl[0].stop-sl[0].start,sl[1].stop-sl[1].start; a=(lab[sl]==c).sum()
        if a>1500 and 0.65<w/h<1.55 and a/(w*h)>0.68: keep|=ndimage.binary_dilation(lab==c,iterations=4)&(al>120)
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
    if (len(sys.argv)>1 and name not in sys.argv[1:]) or __name__!="__main__": continue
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

# ---- batch 2: backgrounds, candy, foreground sheet; the old seesaw without its sticker border ----
def debord(path,out):
    """remove a white sticker border: near-white pixels connected to the transparent outside"""
    a=np.array(Image.open(path).convert("RGBA")).astype(np.float32); f=a[...,:3]; al=a[...,3]
    white=((f.min(2)>200)&(f.max(2)-f.min(2)<25))|(al<40)
    lab,k=ndimage.label(white); edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    border=np.isin(lab,list(edge)); border=ndimage.binary_dilation(border,iterations=3)&(f.min(2)>150)|border
    al=al*~border
    lab,k=ndimage.label(white&~border)   # white paper seen through the frame (inside the triangle): big enclosed white areas
    for c in range(1,k+1):
        if (lab==c).sum()>2000: al[lab==c]=0
    al=ndimage.gaussian_filter(al,0.8)
    ys,xs=np.where(al>8); a[...,3]=al
    Image.fromarray(a.astype(np.uint8)[ys.min():ys.max()+1,xs.min():xs.max()+1],"RGBA").save(out); print(out)
BG={"196455a1":"s2_park","45b89e8a":"s2_parknight","0912aa3e":"s2_stage","63b30c5f":"s2_stagecold","e8cfa338":"s2_hole"}
GRID={"S2C1":("c1c72179",1,3),"S2F":("8276e0c7",4,2)}   # name: (upload, rows, cols)
if __name__=="__main__" and "batch2" in sys.argv:
    for i,n in BG.items():   # crop the Gemini ✦ off the bottom-right: drop the bottom 4 % and re-fit 9:16
        im=Image.open(U+i+"-image.jpg").convert("RGB"); w,h=im.size; h2=int(h*0.96); w2=int(h2*9/16)
        im.crop(((w-w2)//2,0,(w-w2)//2+w2,h2)).resize((1080,1920),Image.LANCZOS).save(f"bg/{n}.jpg",quality=93); print("bg",n)
    for name,(i,R,C) in GRID.items():
        im=Image.open(U+i+"-image.jpg").convert("RGB"); W_,H_=im.size; rgb=np.asarray(im)
        for j in range(R*C):
            r,c=divmod(j,C); x0,x1,y0,y1=c*W_//C,(c+1)*W_//C,r*H_//R,(r+1)*H_//R
            m=np.zeros(rgb.shape[:2],np.float32); m[y0:y1,x0:x1]=np.array(remove(im.crop((x0,y0,x1,y1)),session=S,only_mask=True))
            al=keep_big(m) if f"{name}_{j}" in ("S2F_3",) else solid(keep_big(m))   # leaves: keep the gaps between them
            save(rgb,al,f"cut/{name}_{j}.png")
    debord("cut/seesaw_plank.png","cut/S2plank.png"); debord("cut/seesaw_base.png","cut/S2base.png")

BG3={"0789b1f6":"s2_paper","95b32f74":"s2_optician","fc001b9b":"s2_woodwall","a039bec9":"s2_haze","e81f7298":"s2_street",
     "8063dbe3":"s2_lecture","f0c8e469":"s2_workbench","900a1045":"s2_sweetshop","458bb59e":"s2_bedroom"}
if __name__=="__main__" and "batch3" in sys.argv:
    for i,n in BG3.items():
        im=Image.open(U+i+"-image.jpg").convert("RGB"); w,h=im.size; h2=int(h*0.96); w2=int(h2*9/16)
        im.crop(((w-w2)//2,0,(w-w2)//2+w2,h2)).resize((1080,1920),Image.LANCZOS).save(f"bg/{n}.jpg",quality=93); print("bg",n)

# ---- batch 4: last plates, eye panels, researcher, more gremlins, props, frames, friends ----
BG4={"758effc4":"s2_door","b2aaada2":"s2_party","f2e0e2dd":"s2_tvroom","a45c91ce":"s2_counter","269c5be3":"s2_office",
     "01b486bb":"s2_sunrise","01418bfc":"s2_station","6fe66f13":"s2_library","ed21b2ed":"s2_reading"}
def boxes(name,i,bx):   # bx in 1000-wide display coords -> matte each box alone
    im=Image.open(U+i+"-image.jpg").convert("RGB"); W_,H_=im.size; rgb=np.asarray(im); k=W_/1000; out=[]
    for x0,y0,x1,y1 in bx:
        x0,y0,x1,y1=[int(v*k) for v in (x0,y0,x1,y1)]; m=np.zeros(rgb.shape[:2],np.float32)
        m[y0:y1,x0:x1]=np.array(remove(im.crop((x0,y0,x1,y1)),session=S,only_mask=True)); out.append((m,(x0,y0,x1,y1)))
    return rgb,out
A4=[a for a in sys.argv[1:] if a!="batch4"]; on=lambda p: not A4 or p in A4   # e.g. batch4 g3 c4
if __name__=="__main__" and "batch4" in sys.argv:
    for i,n in (BG4.items() if on('bg') else []):
        im=Image.open(U+i+"-image.jpg").convert("RGB"); w,h=im.size; h2=int(h*0.96); w2=int(h2*9/16)
        im.crop(((w-w2)//2,0,(w-w2)//2+w2,h2)).resize((1080,1920),Image.LANCZOS).save(f"bg/{n}.jpg",quality=93); print("bg",n)
    # eye: two photo panels -> opaque rectangles (tight box of non-white, inset 4 px)
    if on('eye'):
        rgb=np.asarray(Image.open(U+"d1184177-image.jpg").convert("RGB")); W_=rgb.shape[1]
        for j,(a,b) in enumerate(((0,W_//2),(W_//2,W_))):
            nw=rgb[:,a:b].min(2)<235; ys=np.where(nw.mean(1)>0.3)[0]; xs=np.where(nw.mean(0)>0.3)[0]
            Image.fromarray(rgb[ys.min()+4:ys.max()-3,a+xs.min()+4:a+xs.max()-3]).save(f"cut/S2eye_{j}.png"); print("eye",j)
    # researcher P5: typing at desk / pointing / thinking
    if on('p5'):
        rgb,ms=boxes("S2P5","7c0e1b4c",[(20,20,385,555),(385,20,735,555),(735,20,990,555)])
        for j,(m,(x0,y0,x1,y1)) in enumerate(ms):
            wk=np.zeros_like(m); wk[y0:y1,x0:x1]=white_key(rgb[y0:y1,x0:x1])
            save(rgb,solid(keep_big(np.maximum(m,wk) if j==0 else m)),f"cut/S2P5_{j}.png",floor_shadow=True)
    EYES={0:[(414,316,29,41)]}   # sheet px
    EYES_CUT={5:[(356,119,48,47)]}   # px in the saved cut
    # gremlins G3: push box / laugh+point / green-foil cape / sitting on ledge / suitcase / wave
    if on('g3'):
        rgb,ms=boxes("S2G3","aeebf949",[(0,20,333,270),(333,20,666,270),(666,20,1000,270),(0,290,333,540),(333,290,666,540),(666,290,1000,540)])
        for j,(m,(x0,y0,x1,y1)) in enumerate(ms):
            al=solid(keep_big(m)); fc=fuzz_clean(rgb,al,edge_eyes=True)
            for ex,ey,rx,ry in EYES.get(j,[]):   # eyes on the silhouette edge, measured on the sheet: put them back as solid ellipses
                yy,xx=np.ogrid[:fc.shape[0],:fc.shape[1]]; e=((xx-ex)/rx)**2+((yy-ey)/ry)**2
                fc=np.maximum(fc,np.clip((1.04-e)*25,0,1)*255)
            if j==0: bx=int(125*rgb.shape[1]/1000); fc[:,:bx]=np.maximum(fc[:,:bx],al[:,:bx]*(rgb[:,:bx].min(2)<215))   # keep the cardboard box, not the paper beside it
            save(rgb,fc,f"cut/S2G3_{j}.png")
            if j in EYES_CUT:
                c=np.array(Image.open(f"cut/S2G3_{j}.png")); yy,xx=np.ogrid[:c.shape[0],:c.shape[1]]
                for ex,ey,rx,ry in EYES_CUT[j]: c[...,3]=np.maximum(c[...,3],np.clip((1.04-((xx-ex)/rx)**2-((yy-ey)/ry)**2)*25,0,1)*255).astype(np.uint8)
                Image.fromarray(c,"RGBA").save(f"cut/S2G3_{j}.png")
    # props C2: TV / spirit level / typed paper / sand / suitcases / brain chart on easel
    if on('c2'):
        rgb,ms=boxes("S2C2","52f0e642",[(0,20,333,270),(333,20,666,270),(666,20,1000,270),(0,290,333,540),(333,290,666,540),(666,290,1000,555)])
        for j,(m,(x0,y0,x1,y1)) in enumerate(ms):
            if j in (1,2): wk=np.zeros_like(m); wk[y0:y1,x0:x1]=white_key(rgb[y0:y1,x0:x1]); m=np.maximum(m,wk)
            save(rgb,keep_big(m,0.002) if j==3 else solid(keep_big(m)),f"cut/S2C2_{j}.png",floor_shadow=j in (4,5))   # not the TV: its chrome trim reads as shadow
    # gold frames C3: then clear the white canvas inside
    if on('c3'):
        rgb,ms=boxes("S2C3","2aca0320",[(40,40,500,520),(500,40,980,520)])
        for j,(m,_) in enumerate(ms):
            save(rgb,keep_big(m),f"cut/S2C3_{j}.png"); debord(f"cut/S2C3_{j}.png",f"cut/S2C3_{j}.png")
    # friends C4: people only, the doorway stays out (the plate has its own door)
    if on('c4'):
        im=Image.open(U+"23fe31fe-image.jpg").convert("RGB"); rgb=np.asarray(im)
        m=np.array(remove(im,session=new_session("u2net_human_seg"),only_mask=True)).astype(np.float32)
        m=ndimage.binary_opening(m>200,iterations=6); m=keep_big(m*255.,0.05)   # the dark doorway leaks in at low alpha: hard cut
        save(rgb,ndimage.gaussian_filter((m>128)*255.,1.2),"cut/S2C4.png")
