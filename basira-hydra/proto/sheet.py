"""لوحة معاينة: python3 sheet.py frames_dir out.png t1 t2 ..."""
import sys
from PIL import Image
d, o, ts = sys.argv[1], sys.argv[2], sys.argv[3:]
c = Image.new("RGB", (4 * 450, (len(ts) + 3) // 4 * 800))
for i, t in enumerate(ts): c.paste(Image.open(f"{d}/{round(float(t) * 12):05d}.png").resize((450, 800)), (i % 4 * 450, i // 4 * 800))
c.save(o)
