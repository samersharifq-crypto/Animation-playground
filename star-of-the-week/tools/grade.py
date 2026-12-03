import numpy as np
W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))/np.sqrt(2)
t=np.clip((r-0.42)/0.58,0,1)
GAIN=(1+0.42*t**1.6)[...,None]
LUT=None
def lut():
    x=np.arange(256*4)/(255*4.0)
    y=np.power(x,0.72)*1.10
    # soft shoulder
    y=np.where(y>0.85,0.85+(1-np.exp(-(y-0.85)/0.15))*0.15,y)
    return np.clip(y*255,0,255).astype(np.uint8)
L=lut()
def grade(f):
    x=f.astype(np.float32)*GAIN
    idx=np.clip(x*4,0,1023).astype(np.int32)
    o=L[idx].astype(np.float32)
    # slight saturation restore
    g=o.mean(2,keepdims=True); o=g+(o-g)*1.12
    return np.clip(o,0,255).astype(np.uint8)
