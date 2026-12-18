import numpy as np
from PIL import Image
def mus(a): 
    r,g,b=a[...,0].astype(int),a[...,1].astype(int),a[...,2].astype(int)
    return (r>150)&(g>110)&(b<90)&(r-b>80)&(a[...,3]>40)
def collar(a,cx):
    m=mus(a); ys,xs=np.where(m&(np.abs(np.arange(a.shape[1])[None,:]-cx)<25)); return ys.min()
def width(a,y):
    xs=np.where(mus(a)[y])[0]; return xs.max()-xs.min()
ref=np.asarray(Image.open('bodyc1.png')); wref=width(ref,420+260); print('ref width',wref)
for i in (1,2,3):
    im=Image.open(f'seat{i}.png'); a=np.asarray(im)
    m=mus(a); ys,xs=np.where(m); top=ys.min()
    cx=xs[ys<top+40].mean()          # neckline centre
    cy=collar(a,cx)
    # shoulder width: use a row below the arms for pose with hands? use row cy+ (260/1.0 scaled) iteratively
    s=1.0
    for _ in range(3):
        w=width(a,int(cy+260/s)); s=wref/w
    s=1485/(a.shape[0]-cy) if i>0 else s
    im2=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(1300,2176)); X=int(650-cx*s); Y=int(420-cy*s); c.paste(im2,(X,Y),im2)
    c.save(f'seatc{i}.png'); print(i,cx,cy,s,im2.size, Y+im2.height)
