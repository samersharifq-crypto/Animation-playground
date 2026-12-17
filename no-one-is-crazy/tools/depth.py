# Depth maps for the 2.5D camera: Depth Anything V2 Small (ONNX) on each scene.
# usage: python3 depth.py model.onnx web/S1.jpg ... -> web/depth/S1.png (near = white)
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter
sess = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider'])
inp = sess.get_inputs()[0].name
mean, std = np.array([.485, .456, .406]), np.array([.229, .224, .225])
for f in sys.argv[2:]:
    im = Image.open(f).convert('RGB')
    x = (np.asarray(im.resize((518, 924), Image.BICUBIC)) / 255. - mean) / std
    d = sess.run(None, {inp: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    lo, hi = np.percentile(d, 1), np.percentile(d, 99.5)
    d = np.clip((d - lo) / (hi - lo), 0, 1)
    out = Image.fromarray((d * 255).astype('uint8')).resize((540, 960), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    out.save(os.path.join(os.path.dirname(f), 'depth', os.path.basename(f).replace('.jpg', '.png')))
    print(os.path.basename(f), end=' ', flush=True)
