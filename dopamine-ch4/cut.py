import numpy as np, sys
from PIL import Image
from scipy import ndimage
def cut(src, out, crop=True):
    a=np.asarray(Image.open(src).convert('RGB')).astype(int)
    bgish=(a.min(2)>222)&((a.max(2)-a.min(2))<9)
    lab,n=ndimage.label(bgish)
    edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(edge))
    fg=~bg
    fg=ndimage.binary_opening(fg,iterations=2)
    lab2,n2=ndimage.label(fg); sz=ndimage.sum(fg,lab2,range(1,n2+1))
    fg=np.isin(lab2,np.where(sz>3000)[0]+1)
    fg=ndimage.binary_fill_holes(fg)
    alpha=ndimage.gaussian_filter(fg.astype(float),0.8)
    rgba=np.dstack([a,(alpha*255).astype(int)]).astype(np.uint8)
    im=Image.fromarray(rgba,'RGBA')
    if crop: im=im.crop(im.getbbox())
    im.save(out); print(out, im.size, n2)
cut('delilah.png','c_delilah.png')
cut('clouds.png','c_clouds.png')
