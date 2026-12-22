# Join Short 4 scenes with torn-paper transitions: python3 sh4_join.py  -> s4join/NNNNN.png
# The logo card (with the book's safety line fixed at the bottom), then the CHARTEX sponsor card.
import os, numpy as np
from PIL import Image
import anim as A
from sh4 import NF
from sh2 import lab_paper, put
WARN=lab_paper('الكحول والمهدّئات: لا تتوقف فجأة بلا طبيب',(196,60,40),(255,255,255),941,size=50,pad=22)
seq=[(f's4fr{s}',NF[s]) for s in range(1,10)]+[('fr8',52),('fr9b',36)]   # logo, then the sponsor card
os.makedirs('s4join',exist_ok=True); n=0; prev=None
for d,k in seq:
    for i in range(k):
        im=Image.open(f'{d}/{i:04d}.png').convert('RGBA')
        if d=='fr8': put(im,WARN,540,1700,i,942,rot=-1,px=1)
        if prev is not None and i<6: im=A.tear(prev,im,(i+1)/6,n)
        im.convert('RGB').save(f's4join/{n:05d}.png'); n+=1
    prev=Image.open(f'{d}/{k-1:04d}.png').convert('RGBA')
    if d=='fr8': put(prev,WARN,540,1700,k-1,942,rot=-1,px=1)
print(n,'frames')
