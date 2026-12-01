import sys; sys.path.insert(0,'.')
import part_1 as P, basira_engine as E
from PIL import Image
ts=[float(x) for x in sys.argv[2:]]
for t in ts: E.frame(int(round(t*12)), P.SCENES, P.LABELS, P.DUR, P.post)
ims=[Image.open(f"{P.PROJ}/frames/{int(round(t*12)):05d}.png").resize((360,640)) for t in ts]
cols=4; rows=(len(ims)+cols-1)//cols
c=Image.new("RGB",(360*cols,640*rows))
for i,im in enumerate(ims): c.paste(im,((i%cols)*360,(i//cols)*640))
c.save(P.PROJ+"/../"+sys.argv[1])
