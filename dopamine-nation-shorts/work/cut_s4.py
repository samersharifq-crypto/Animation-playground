# Short 4, Gemini sheets (reference-2 look): rembg isnet matte per piece, boxes in display coords (sheet width -> 2000).
# python3 cut_s4.py [S4P4 S4H2 ...]  -> cut/<name>_<i>.png, i = prompt number - 1
import sys, numpy as np
from PIL import Image
from scipy import ndimage
from cut_s2 import S, remove, keep_big, solid, white_key, save
U="../src/"
def grid(cols,rows,W=2000,H=1500): return [(c*W//cols,r*H//rows,(c+1)*W//cols,(r+1)*H//rows) for r in range(rows) for c in range(cols)]
SHEETS={
 "S4P4":("976da4d2",[(80,50,470,660),(560,95,970,590),(1045,105,1465,595),(1655,35,1880,665),
                     (325,590,675,1095),(750,735,1325,995),(1355,520,1705,1090)]),   # 2000x1125
 "S4H2":("ed82edb7",grid(2,2)), "S4M1":("0ecefcd6",grid(2,2)), "S4C2":("51ff8bdc",grid(3,2)),
 "S4D1":("07acf057",[(30,300,690,610),(690,170,1375,690),(1375,160,1985,710),(240,760,840,1460),(1140,790,1700,1460)]),
 # batch 4 (portrait sheets are in 1500-wide display coords: third item)
 "S4P6":("8a46603e",[(80,290,970,1410),(1260,120,1850,1420)]),
 "S4C3":("9ed2492c",[(110,125,680,830),(755,225,1425,730),(105,960,680,1380),(925,830,1255,1325),(450,1445,1050,1890)],1500),
 "S4A1":("ba950f7a",[(320,0,1195,635),(475,710,965,1310),(310,1380,1195,2000)],1500),
 "S4C4":("d2ecd823",[(345,110,1175,1205),(80,1395,700,1795),(800,1330,1430,1850)],1500),
 "S4G4":("23d6f5c9",[(30,0,770,830),(735,140,1500,850),(50,1290,710,1740),(800,1300,1450,1740)],1500),
 "S4F2":("d6c95625",[(75,150,676,545),(825,125,1426,545),(90,815,660,1205),(890,780,1380,1235),(455,1465,1046,1831)],1500),
}
PANEL={"S4F2_1","S4F2_4"}       # opaque photo panels: plain crop, blurred in the engine anyway
FUZZ={"S4G4_0","S4G4_1","S4G4_2","S4G4_3"}                 # felt creatures alone: white specks out (S4G4_0 rope and _2 phone are not dark)
HOLE={"S4C3_0"}
SPECK={"S4G4_0","S4G4_2"}                # felt with rope / phone: drop only small whitish specks on the outline
EYES={"S4G4_0":[(303,546,37,39),(546,498,38,35)],"S4G4_2":[(472,1766,34,44)]}   # edge button eyes merged with the paper: measured ellipses (sheet px)
FULL={"S4C3_1","S4A1_2"}                 # cream pages / grey bucket: everything darker than the paper in the box                          # empty picture frame: white paper inside it is transparent
WKEY={"S4P4_0","S4P4_1","S4P4_2","S4P4_4","S4P4_5","S4P6_0","S4F2_0"}   # pale furniture on the white sheet
CLEAR={"S4P4_4":[(0,0,462,668)]}                       # the side table's legs from pose 1 (display px)
NOSHADOW={"S4P4_0","S4P4_2","S4P4_4","S4P4_5","S4P6_0","S4F2_0"}          # pale furniture legs/sheets look like floor shadow: keep them
DARK={"S4M1_1":[(1580,200,2000,300)],"S4M1_3":[(1600,975,2000,1055)]}   # metal tube to the sheet edge: everything darker than the paper
from cut_s2 import fuzz_clean
for name,(i,boxes,*dw) in SHEETS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    im=Image.open(U+i+"-image.jpg").convert("RGB"); W,H=im.size; rgb=np.asarray(im); k=W/(dw[0] if dw else 2000)
    for j,b in enumerate(boxes):
        x0,y0,x1,y1=[min(int(v*k),W if n%2==0 else H) for n,v in enumerate(b)]
        nm=f"{name}_{j}"
        if nm in PANEL:   # trim the white margin, keep the photo rectangle
            c=rgb[y0:y1,x0:x1]; ys,xs=np.where(c.min(2)<235); c=c[ys.min()+2:ys.max()-1,xs.min()+2:xs.max()-1]
            Image.fromarray(np.dstack([c,np.full(c.shape[:2],255,np.uint8)]),"RGBA").save(f"cut/{nm}.png"); print(f"cut/{nm}.png",c.shape[1],c.shape[0]); continue
        m=np.zeros(rgb.shape[:2],np.float32)
        m[y0:y1,x0:x1]=np.array(remove(im.crop((x0,y0,x1,y1)),session=S,only_mask=True)).astype(np.float32)
        nm=f"{name}_{j}"
        if nm in WKEY: wk=np.zeros_like(m); wk[y0:y1,x0:x1]=white_key(rgb[y0:y1,x0:x1]); m=np.maximum(m,wk)
        for c in DARK.get(nm,[])+([b] if nm in FULL else []):
            cx0,cy0,cx1,cy1=[int(v*k) for v in c]; dk=(255-rgb[cy0:cy1,cx0:cx1].min(2))>28
            dk=ndimage.binary_opening(ndimage.binary_fill_holes(ndimage.binary_closing(dk,iterations=3)),iterations=1)
            m[cy0:cy1,cx0:cx1]=np.maximum(m[cy0:cy1,cx0:cx1],ndimage.gaussian_filter(dk*255.,1))
        for c in CLEAR.get(nm,[]): cx0,cy0,cx1,cy1=[int(v*k) for v in c]; m[cy0:cy1,cx0:cx1]=0
        m[int(H*0.93):,int(W*0.93):]=0                 # Gemini ✦
        al=solid(keep_big(m))
        if nm in FUZZ:
            a0=al; al=fuzz_clean(rgb,al,edge_eyes=True)
            # button eyes on the outline: round white blobs next to the felt, not touching the paper around the piece
            wh=np.zeros(al.shape,bool); wh[y0+3:y1-3,x0+3:x1-3]=rgb[y0+3:y1-3,x0+3:x1-3].min(2)>196
            lab,n=ndimage.label(ndimage.binary_opening(wh,iterations=2)); felt=ndimage.binary_dilation(rgb.max(2)<70,iterations=6)
            for c,sl in enumerate(ndimage.find_objects(lab),1):
                comp=lab==c; h,w=sl[0].stop-sl[0].start,sl[1].stop-sl[1].start; a=comp[sl].sum()
                if 1200<a<40000 and 0.6<w/h<1.7 and a/(w*h)>0.6 and (comp&felt).sum()>0.15*a:
                    al=np.maximum(al,ndimage.binary_dilation(comp,iterations=3)*255.)
            yy,xx=np.mgrid[:H,:W]
            for cx,cy,rx,ry in EYES.get(nm,[]): al=np.maximum(al,ndimage.gaussian_filter((((xx-cx)/rx)**2+((yy-cy)/ry)**2<1)*255.,1))
            if nm=="S4G4_2": py=int(1545*k); px=int(265*k); al[py:,px:]=a0[py:,px:]   # the phone is grey, not felt: keep rembg's matte for it
        if nm in SPECK:
            f=rgb.astype(np.float32); pale=(f.min(2)>150)&((f.max(2)-f.min(2))<30)&(al>0)
            rim=(al>0)&~ndimage.binary_erosion(al>128,iterations=18); lab,n=ndimage.label(pale&rim)
            sz=ndimage.sum(np.ones_like(al),lab,range(1,n+1)); small=np.isin(lab,np.where(sz<1500)[0]+1)
            al=al*~ndimage.binary_dilation(small,iterations=1)
        if nm in HOLE:   # paper seen through the frame: near-white areas not touching the frame wood
            wh=ndimage.binary_dilation((rgb.min(2)>212)&(al>0),iterations=3); lab,n=ndimage.label(wh); big=[c for c in range(1,n+1) if (lab==c).sum()>5000]
            al=al*~np.isin(lab,big); al=ndimage.gaussian_filter(al,0.7)
        save(rgb,al,f"cut/{nm}.png",floor_shadow=nm in WKEY-NOSHADOW)

# ---- batch 2: background plates (Gemini ✦ cropped: bottom 4 %, re-fit 9:16) ----
BG={"5db7f108":"s4_darkroom","1ee479c0":"s4_sofa","46ffb516":"s4_haze","11e6efb9":"s4_hall1900","f174989c":"s4_lab1900",
    "8bc8ec10":"s4_kennel","9411418d":"s4_floor","3185b79f":"s4_hall1990","66f38ea2":"s4_lab1990",
    "243da12b":"s4_office","e23e71d3":"s4_corridor","ef17cbe4":"s4_ice","80774279":"s4_metro","3ae39774":"s4_casino",
    "48a87e46":"s4_bedcold","99a837b4":"s4_bluehaze","030582e1":"s4_monkeylab","0b0522f7":"s4_monkeylab2"}
if len(sys.argv)>1 and sys.argv[1]=="bg":
    for i,n in BG.items():
        im=Image.open(U+i+"-image.jpg").convert("RGB"); w,h=im.size; h2=int(h*0.96); w2=int(h2*9/16)
        im.crop(((w-w2)//2,0,(w-w2)//2+w2,h2)).resize((1080,1920),Image.LANCZOS).save(f"bg/{n}.jpg",quality=93); print("bg",n)
