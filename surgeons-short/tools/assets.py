import os, sys, shutil
os.environ["BASIRA_W"], os.environ["BASIRA_H"] = "1080", "1920"
sys.path.insert(0, ".")
import basira_engine as E
U = "/root/.claude/uploads/bbba97d4-ed57-5e1a-824f-fe6fe2199bb3/"
PROJ = "/tmp/claude-0/-workspace-Animation-playground/bbba97d4-ed57-5e1a-824f-fe6fe2199bb3/scratchpad/proj"
E.setup(PROJ, "../font/ReemKufi.ttf")
CUT = {  # shot code -> upload
 "M1": "e322956c", "M2": "e7daccc7", "M3": "fd80f157", "M4": "78308a61", "M5": "3e20387b",
 "M6": "7fe039c8", "M7": "8699aa0a", "M8": "9a53a05d", "M9": "d74654af", "M10": "7b16cf13",
 "P1": "10b9c8c3", "P2": "7d1fafab", "P3": "a3ee7971", "P4": "f5f84950", "P5": "c38f5608",
 "P6": "40142553", "P7": "e11b5801",
 "X1": "f6ec325e", "X2": "17d0ecf6", "X3": "c2daf523", "X4": "5626f42d", "X5": "aa509f98",
 "H2": "0add5d99", "H3": "0f7a8390", "H5": "7e847e2b", "H6": "7d37064c", "H7": "fda733b4",
 "N1": "c9743825", "N2": "0ab0de28",
}
BG = {"BG1": "49b51199", "BG2": "bebe5093", "BG3": "646180d8", "X6": "f8a022cc", "H1": "2e48cd10",
      "H4": "abaaadab", "H8": "24be5ca1", "N3": "be7cd5d5", "N4": "82915f7a"}
if __name__ == "__main__":
    only = sys.argv[1:]
    for k, v in CUT.items():
        if only and k not in only: continue
        big = k in ("X1", "X2", "X3", "X5", "P7", "P2", "H2", "H3")
        E.cutout(k, U + v + "-image.jpg", border=6 if big else 10, lum=212, chroma=48, min_hole=10**9)
        print("cut", k)
    for k, v in BG.items():
        if only and k not in only: continue
        shutil.copy(U + v + "-image.jpg", f"{PROJ}/bg/{k}.png".replace(".png", ".jpg"))
        from PIL import Image
        Image.open(U + v + "-image.jpg").save(f"{PROJ}/bg/{k}.png")
