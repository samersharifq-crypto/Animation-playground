"""endcard.py - Short 6 ending: the بصيرة mark, the two scientists standing on the letter, then the mouse
runs out from behind the letter toward the camera.
Inputs: endcard/icon_src.png (the user's square mark), endcard/scientists_raw.png (cut from shot04),
endcard/mouse/fNNN.png (run cycle cut from shot02, 24 fps).
usage: python3 code/endcard.py SECONDS   -> endcard/endcard.mp4 (1080x1920, 30 fps, no audio)"""
import glob, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H, FPS = 1080, 1920, 30
ICON_Y = 560                 # top of the 1080x1080 mark in the frame
SCALE = 1080 / 1600
BAR_TOP = ICON_Y + int(836 * SCALE)    # the letter's horizontal stroke, top edge
BAR_BOTTOM = ICON_Y + int(960 * SCALE)
SCI_IN, MOUSE_IN, MOUSE_RUN = 0.25, 1.3, 2.3   # seconds into the card
LOGO_IN, LOGO_FADE, LOGO_HOLD = MOUSE_IN + MOUSE_RUN + 0.15, 0.7, 3.2  # then the full logo (endcard/banner_src.png)
MIN_DUR = LOGO_IN + LOGO_FADE + LOGO_HOLD


def clean_alpha(im, green=False):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3] / 255
    if green:  # the park bench seen between the legs (cut-out coordinates, shot04 crop)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        v = np.maximum(np.maximum(r, g), b)
        skin_or_cloth = ((r > 150) & (r > g + 15)) | (r > g + 35)
        box = np.zeros_like(al, bool); box[562:676, 126:175] = True
        al[box & ~skin_or_cloth] = 0
        box = np.zeros_like(al, bool); box[505:562, 150:175] = True
        al[box & (v < 125) & ~skin_or_cloth] = 0
    al = np.clip((al - 0.35) / 0.4, 0, 1)
    out = a.copy(); out[..., 3] = al * 255
    img = Image.fromarray(out.astype(np.uint8), "RGBA")
    # keep only the biggest blob (drops shadow haze)
    from scipy import ndimage
    lab, n = ndimage.label(al > 0.1)
    if green: n = 0  # keep both figures
    if n > 1:
        keep = 1 + np.argmax(ndimage.sum(np.ones_like(al), lab, range(1, n + 1)))
        m = ndimage.binary_dilation(lab == keep, iterations=3)
        out[..., 3] *= m
        img = Image.fromarray(out.astype(np.uint8), "RGBA")
    return img.crop(img.getbbox())


def sponsor(img, bg_col):
    """Official sponsor under the full logo: label, the CHARTEX mark (white made into the cream), link."""
    from PIL import ImageDraw, ImageFont, ImageChops
    ink = (24, 32, 43); grey = (110, 108, 102)
    d = ImageDraw.Draw(img)
    d.line([(390, 1150), (690, 1150)], fill=(205, 198, 186), width=2)
    f = ImageFont.truetype("font/NotoKufiArabic-VF.ttf", 34)
    f.set_variation_by_axes([600])
    d.text((W // 2, 1205), "الراعي الرسمي", font=f, fill=ink, anchor="mm", direction="rtl", language="ar")
    sp = Image.open("endcard/sponsor_chartex.jpg").convert("RGB").crop((395, 222, 1180, 1131))
    sw = 250; sp = sp.resize((sw, int(sp.height * sw / sp.width)), Image.LANCZOS)
    tile = Image.new("RGB", sp.size, bg_col)
    sp = ImageChops.multiply(sp, tile)  # white paper -> cream, black stays black
    img.paste(sp, ((W - sw) // 2, 1260))
    fl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
    d.text((W // 2, 1260 + sp.height + 45), "chartex.sa", font=fl, fill=grey, anchor="mm")


def ease_out_back(t):
    c = 1.70158; t -= 1
    return 1 + (c + 1) * t ** 3 + c * t ** 2


def main(dur):
    icon = Image.open("endcard/icon_src.png").convert("RGB").resize((1080, 1080), Image.LANCZOS)
    bg_col = icon.getpixel((5, 5))
    base = Image.new("RGB", (W, H), bg_col); base.paste(icon, (0, ICON_Y))
    base = base.convert("RGBA")
    # the dark letter as its own layer, to sit in front of the mouse
    arr = np.asarray(base).copy()
    dark = (arr[..., :3].sum(2) < 200); dark[BAR_BOTTOM + 6:] = False
    letter = arr.copy(); letter[..., 3] = (dark * 255).astype(np.uint8)
    letter = Image.fromarray(letter, "RGBA").filter(ImageFilter.GaussianBlur(0.6))

    sci = clean_alpha(Image.open("endcard/scientists_raw.png"), green=True)
    sh = 520; sci = sci.resize((int(sci.width * sh / sci.height), sh), Image.LANCZOS)
    sci_x = 500 - sci.width // 2
    mice = [clean_alpha(Image.open(p)) for p in sorted(glob.glob("endcard/mouse/f*.png"))]

    # the full logo: mark + wordmark + tagline, cut from the user's banner and centred
    ban = Image.open("endcard/banner_src.png").convert("RGB").crop((1800, 1100, 3310, 1800))
    lw = 960; ban = ban.resize((lw, int(ban.height * lw / ban.width)), Image.LANCZOS)
    logo = Image.new("RGB", (W, H), bg_col); logo.paste(ban, ((W - lw) // 2, 820 - ban.height // 2))
    sponsor(logo, bg_col)

    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                          "-preset", "medium", "-pix_fmt", "yuv420p", "endcard/endcard.mp4"], stdin=subprocess.PIPE)
    for f in range(int(dur * FPS)):
        t = f / FPS
        fr = base.copy()
        # mouse: from behind the letter, running at the camera and out past the bottom
        u = (t - MOUSE_IN) / MOUSE_RUN
        if 0 <= u <= 1:
            m = mice[int((t - MOUSE_IN) * 24) % len(mice)]
            k = u ** 1.6
            s = 0.32 + 1.9 * k
            mw, mh = int(m.width * s), int(m.height * s)
            cx = 420 - 40 * k
            top = BAR_TOP - 40 + (H + 80 - BAR_TOP) * k
            fr.alpha_composite(m.resize((mw, mh), Image.LANCZOS), (int(cx - mw / 2), int(top)))
        fr.alpha_composite(letter)
        # scientists drop onto the letter, then hop when the mouse appears
        if t >= SCI_IN:
            v = min(1, (t - SCI_IN) / 0.45)
            y = BAR_TOP - sci.height + 4 - (1 - ease_out_back(v)) * 90
            h = t - (MOUSE_IN + 0.35)
            if 0 <= h <= 0.35: y -= 22 * np.sin(np.pi * h / 0.35)
            s2 = sci.copy()
            if v < 1: s2.putalpha(s2.getchannel("A").point(lambda a: int(a * min(1, v * 2.5))))
            fr.alpha_composite(s2, (sci_x, int(y)))
        fr = fr.convert("RGB")
        if t >= LOGO_IN:
            w = min(1, (t - LOGO_IN) / LOGO_FADE); w = w * w * (3 - 2 * w)
            fr = Image.blend(fr, logo, w)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print("endcard/endcard.mp4", dur)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 5.3)
