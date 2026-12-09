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
}
WKEY={"S4P4_0","S4P4_1","S4P4_2","S4P4_4","S4P4_5"}   # pale furniture on the white sheet
CLEAR={"S4P4_4":[(0,0,462,668)]}                       # the side table's legs from pose 1 (display px)
NOSHADOW={"S4P4_0","S4P4_2","S4P4_4","S4P4_5"}          # pale furniture legs/sheets look like floor shadow: keep them
DARK={"S4M1_1":[(1580,200,2000,300)],"S4M1_3":[(1600,975,2000,1055)]}   # metal tube to the sheet edge: everything darker than the paper
for name,(i,boxes) in SHEETS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    im=Image.open(U+i+"-image.jpg").convert("RGB"); W,H=im.size; rgb=np.asarray(im); k=W/2000
    for j,b in enumerate(boxes):
        x0,y0,x1,y1=[min(int(v*k),W if n%2==0 else H) for n,v in enumerate(b)]
        m=np.zeros(rgb.shape[:2],np.float32)
        m[y0:y1,x0:x1]=np.array(remove(im.crop((x0,y0,x1,y1)),session=S,only_mask=True)).astype(np.float32)
        nm=f"{name}_{j}"
        if nm in WKEY: wk=np.zeros_like(m); wk[y0:y1,x0:x1]=white_key(rgb[y0:y1,x0:x1]); m=np.maximum(m,wk)
        for c in DARK.get(nm,[]):
            cx0,cy0,cx1,cy1=[int(v*k) for v in c]; dk=(255-rgb[cy0:cy1,cx0:cx1].min(2))>28
            dk=ndimage.binary_opening(ndimage.binary_fill_holes(ndimage.binary_closing(dk,iterations=3)),iterations=1)
            m[cy0:cy1,cx0:cx1]=np.maximum(m[cy0:cy1,cx0:cx1],ndimage.gaussian_filter(dk*255.,1))
        for c in CLEAR.get(nm,[]): cx0,cy0,cx1,cy1=[int(v*k) for v in c]; m[cy0:cy1,cx0:cx1]=0
        m[int(H*0.93):,int(W*0.93):]=0                 # Gemini ✦
        save(rgb,solid(keep_big(m)),f"cut/{nm}.png",floor_shadow=nm in WKEY-NOSHADOW)

# ---- batch 2: background plates (Gemini ✦ cropped: bottom 4 %, re-fit 9:16) ----
BG={"5db7f108":"s4_darkroom","1ee479c0":"s4_sofa","46ffb516":"s4_haze","11e6efb9":"s4_hall1900","f174989c":"s4_lab1900",
    "8bc8ec10":"s4_kennel","9411418d":"s4_floor","3185b79f":"s4_hall1990","66f38ea2":"s4_lab1990",
    "243da12b":"s4_office","e23e71d3":"s4_corridor","ef17cbe4":"s4_ice","80774279":"s4_metro","3ae39774":"s4_casino",
    "48a87e46":"s4_bedcold","99a837b4":"s4_bluehaze","030582e1":"s4_monkeylab"}
if len(sys.argv)>1 and sys.argv[1]=="bg":
    for i,n in BG.items():
        im=Image.open(U+i+"-image.jpg").convert("RGB"); w,h=im.size; h2=int(h*0.96); w2=int(h2*9/16)
        im.crop(((w-w2)//2,0,(w-w2)//2+w2,h2)).resize((1080,1920),Image.LANCZOS).save(f"bg/{n}.jpg",quality=93); print("bg",n)
