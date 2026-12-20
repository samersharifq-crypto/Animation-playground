# Join Short 2 scenes with torn-paper transitions: python3 sh2_join.py  -> s2join/NNNNN.png
import os, numpy as np
from PIL import Image
import anim as A
from sh2 import NF
seq=[(f's2fr{s}',NF[s]) for s in range(1,10)]+[('fr8',52),('fr9b',36)]   # logo, then the sponsor card
os.makedirs('s2join',exist_ok=True); n=0; prev=None
for d,k in seq:
    for i in range(k):
        im=Image.open(f'{d}/{i:04d}.png').convert('RGBA')
        if prev is not None and i<6: im=A.tear(prev,im,(i+1)/6,n)
        im.convert('RGB').save(f's2join/{n:05d}.png'); n+=1
    prev=Image.open(f'{d}/{k-1:04d}.png').convert('RGBA')
print(n,'frames')
