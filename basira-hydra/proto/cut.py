"""قصّ القطع بنموذج BiRefNet: python3 cut.py model.onnx out_dir صور...
يقصّ كل قطعة من الورقة على حدة بدقتها الكاملة، وينظّف حافتها من لون الخلفية."""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage as nd
o = ort.SessionOptions(); o.intra_op_num_threads = 4; o.enable_cpu_mem_arena = False
def matte(s, im):
    x = np.asarray(im.resize((1024, 1024), Image.LANCZOS)).astype(np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    y = s.run(None, {s.get_inputs()[0].name: x})[-1].squeeze(); y = 1 / (1 + np.exp(-y)) if y.min() < 0 or y.max() > 1 else y
    return np.asarray(Image.fromarray(y.astype(np.float32)).resize(im.size, Image.BICUBIC)).clip(0, 1)
def clean(rgb, a):
    """لون الحافة يؤخذ من داخل القطعة حتى لا يبقى خيط أبيض."""
    a = np.clip((a - .35) / .5, 0, 1); core = nd.binary_erosion(a > .98, iterations=2)
    if core.any(): i = nd.distance_transform_edt(~core, return_distances=False, return_indices=True); near = rgb[i[0], i[1]]; rgb = np.where(((a > .02) & ~core & (nd.distance_transform_edt(~core) < 5))[..., None], near, rgb)
    return np.dstack([rgb, (a * 255).astype(np.uint8)]).astype(np.uint8)
def run(s, p, out):
    im = Image.open(p).convert("RGB"); W, H = im.size; m = matte(s, im) > .3
    L, n = nd.label(nd.binary_dilation(m, iterations=9)); bx = [(b[1].start, b[0].start, b[1].stop, b[0].stop, i) for i, b in enumerate(nd.find_objects(L), 1) if (m & (L == i))[b].sum() > .0012 * W * H]
    d = f"{out}/{os.path.basename(p)[:-4]}"; os.makedirs(d, exist_ok=True); bx.sort(key=lambda b: (round((b[1] + b[3]) / 2 / (H / 5)), b[0])); full = Image.new("RGBA", im.size)
    for k, (x0, y0, x1, y1, i) in enumerate(bx, 1):
        g = 40; c = (max(0, x0 - g), max(0, y0 - g), min(W, x1 + g), min(H, y1 + g)); q = im.crop(c); a = matte(s, q)
        near = nd.binary_dilation(L[c[1]:c[3], c[0]:c[2]] == i, iterations=12); other = (L[c[1]:c[3], c[0]:c[2]] > 0) & (L[c[1]:c[3], c[0]:c[2]] != i); a = a * near * ~other
        r = Image.fromarray(clean(np.asarray(q), a)); b = r.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()
        if b: full.alpha_composite(r, c[:2]); r.crop(b).save(f"{d}/{k}.png")
    full.save(f"{d}/all.png"); print(os.path.basename(p), len(bx), flush=True)
if __name__ == "__main__":
    s = ort.InferenceSession(sys.argv[1], o, providers=["CPUExecutionProvider"])
    for p in sys.argv[3:]: run(s, p, sys.argv[2])
