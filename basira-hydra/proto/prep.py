"""تجهيز الأصول: python3 prep.py models_dir cut_dir out_dir
١) خريطة عمق لكل مشهد كامل حتى تتحرّك طبقاته. ٢) تكبير نظيف للقطع الصغيرة. النتيجة webp تُحفظ في proto/pieces و proto/depth."""
import sys, os, glob, numpy as np, onnxruntime as ort, cv2
from PIL import Image
from scipy import ndimage as nd
M, C, O = sys.argv[1:4]; D = os.path.dirname(os.path.abspath(__file__)); I = D + "/../images"
os.makedirs(O + "/depth", exist_ok=True); os.makedirs(O + "/pieces", exist_ok=True)
o = ort.SessionOptions(); o.intra_op_num_threads = 2
PLATES = "19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 50".split()
s = ort.InferenceSession(M + "/depth.onnx", o)
for n in PLATES:
    q = f"{O}/depth/{n}.png"
    if os.path.exists(q): continue
    im = cv2.imread(glob.glob(f"{I}/{n}-*.jpg")[0])[..., ::-1]; h, w = im.shape[:2]
    x = cv2.resize(im, (518, 924), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {"pixel_values": x})[0].squeeze(); d = (d - np.percentile(d, 1)) / (np.percentile(d, 99) - np.percentile(d, 1))
    d = cv2.dilate(d.clip(0, 1).astype(np.float32), np.ones((7, 7))); d = cv2.GaussianBlur(d, (0, 0), 6)       # الحافة الأمامية تتحرّك كاملة
    cv2.imwrite(q, (d * 255).astype(np.uint8))
print("depth", flush=True)
s = ort.InferenceSession(M + "/sr.onnx", o)
UP = {"05-V1": 2.2, "07-V3": 2.9, "09-Y2": 2.0, "11-Y4": 1.9, "15-M1": 1.8, "18-W2": 1.7, "06-V2": 1.4, "13-H3": 2.0}
for d in sorted(glob.glob(C + "/*")):
    k = os.path.basename(d); u = UP.get(k, 1)
    for f in glob.glob(d + "/[0-9]*.png"):
        q = f"{O}/pieces/{k[:2]}_{os.path.basename(f)[:-4]}.webp"
        if os.path.exists(q): continue
        a = np.asarray(Image.open(f)); rgb, al = a[..., :3], a[..., 3]
        i = nd.distance_transform_edt(al < 200, return_distances=False, return_indices=True); rgb = rgb[i[0], i[1]]
        if u > 1:
            z = s.run(None, {"input": (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0).clip(0, 1); wh = (int(rgb.shape[1] * u), int(rgb.shape[0] * u))
            rgb = (cv2.resize(z, wh, interpolation=cv2.INTER_AREA) * 255).astype(np.uint8); al = cv2.resize(al, wh, interpolation=cv2.INTER_CUBIC)
        Image.fromarray(np.dstack([rgb, al])).save(q, quality=92, method=2)
    print(k, flush=True)
