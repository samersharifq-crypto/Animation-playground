# Join Short 3 scenes with torn-paper transitions: python3 sh3_join.py  -> s3join/NNNNN.png
import os, numpy as np
from PIL import Image
import anim as A
from sh3 import DURS
seq=[(f's3fr{s}',int(round(DURS[s]*12))) for s in range(1,9)]+[('fr8',52),('fr9b',36)]   # logo, then the sponsor card
os.makedirs('s3join',exist_ok=True); n=0; prev=None
for d,k in seq:
    for i in range(k):
        im=Image.open(f'{d}/{i:04d}.png').convert('RGBA')
        if prev is not None and i<6: im=A.tear(prev,im,(i+1)/6,n)
        im.convert('RGB').save(f's3join/{n:05d}.png'); n+=1
    prev=Image.open(f'{d}/{k-1:04d}.png').convert('RGBA')
print(n,'frames')
