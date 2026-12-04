# B7 red -> orange recolor (v1 source). Usage: python3 b7fix.py SRC OUT
import sys
from PIL import Image, ImageFilter; import numpy as np
from scipy import ndimage as nd
im=Image.open(sys.argv[1]).convert('RGB'); W,H=im.size
hsv=np.asarray(im.convert('HSV')).astype(int); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
red=((h<9)|(h>244))&(s>135)&(v>35)&(v<235)
red=nd.binary_opening(red,iterations=2)
lab,n=nd.label(red); sz=nd.sum(red,lab,range(1,n+1))
keep=np.isin(lab,1+np.where(sz>400)[0])
sx,sy=W/391,H/700
keep[int(72*sy):int(165*sy), int(232*sx):int(292*sx)]=False   # coral planet poster stays as is
keep=nd.binary_dilation(keep,iterations=3)
soft=np.asarray(Image.fromarray((keep*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float)/255
hsv2=hsv.astype(float); hsv2[...,0]=np.where(keep,17,h); hsv2[...,1]=np.where(keep,s*0.85,s)
o=np.asarray(Image.fromarray(hsv2.astype('uint8'),'HSV').convert('RGB')).astype(float)
a=np.asarray(im).astype(float)
Image.fromarray((o*soft[...,None]+a*(1-soft[...,None])).astype('uint8')).save(sys.argv[2],quality=95)
