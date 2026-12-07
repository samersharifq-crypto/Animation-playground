# Short 1, second batch (Gemini, cinematic prompts): rembg isnet matte, then split each sheet into pieces.
# -> cut/<name>.png (single) or cut/<name>_<i>.png (sheet pieces, sorted by row then right-to-left reading order = x)
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from rembg import remove, new_session
U="../src/"
SHEETS={  # name: (upload id, pieces expected, row height for sorting)
 "S1sci":("284156d7",4,600), "S1mhead":("4e53e825",4,600), "S1mouse":("add036c6",6,600), "S1shead":("9c6c8c01",6,600),
 "S1key":("a3be9881",1,0), "S1food":("fdbfd7fc",1,0), "S1race":("0bc16d75",5,0), "S1bell":("6579c6cf",1,0), "S1spoon":("4d5a112c",1,0)}
S=new_session("isnet-general-use")
def matte(i):
    im=Image.open(U+i+"-image.jpg").convert("RGB"); W,H=im.size
    a=np.array(remove(im,session=S,only_mask=True)).astype(np.float32)
    a[int(H*0.93):,int(W*0.93):]=0                       # Gemini ✦ watermark
    return np.asarray(im),a
def save(rgb,al,box,path):
    y0,y1,x0,x1=box; out=np.dstack([rgb,al.astype(np.uint8)])[y0:y1,x0:x1]
    Image.fromarray(out,"RGBA").save(path)
for name,(i,n,rowh) in SHEETS.items():
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    rgb,a=matte(i); m=ndimage.binary_closing(a>60,iterations=6)
    if n==1:
        lab,k=ndimage.label(m); s=ndimage.sum(m,lab,range(1,k+1)); keep=np.isin(lab,np.where(s>0.02*s.max())[0]+1)
        al=a*ndimage.binary_dilation(keep,iterations=4); ys,xs=np.where(al>8)
        save(rgb,al,(ys.min(),ys.max()+1,xs.min(),xs.max()+1),f"cut/{name}.png"); print(name,xs.max()-xs.min(),ys.max()-ys.min()); continue
    lab,k=ndimage.label(ndimage.binary_dilation(m,iterations=12)); s=ndimage.sum(m,lab,range(1,k+1))
    big=sorted(np.argsort(s)[::-1][:n]+1)
    info=[]
    for b in big:
        ys,xs=np.where(lab==b); info.append((round(ys.mean()/rowh) if rowh else 0,xs.mean(),b,(ys.min(),ys.max()+1,xs.min(),xs.max()+1)))
    for j,(r,x,b,box) in enumerate(sorted(info)):
        al=a*(lab==b); save(rgb,al,box,f"cut/{name}_{j}.png"); print(f"{name}_{j}",box[3]-box[2],box[1]-box[0])
