"""يبني صفحة الأوامر الخمسين المرتبة من PROMPTS.md، وجدول IMAGES.md (رقم الصورة <-> رمزها)."""
import re, json, base64, os
D = os.path.dirname(os.path.abspath(__file__)); P = {}; cur = code = None
for ln in open(D + "/../PROMPTS.md"):
    ln = ln.rstrip("\n"); m = re.match(r"^\*\*([A-Z]\d+) (.+)\*\*$", ln)
    if m:
        a = re.search(r"\s*\(أرفق (.+?)\)$", m[2]); cur = m[1]; P[cur] = dict(t=m[2][:a.start()] if a else m[2], a=re.findall(r"[A-Z]\d+", a[1]) if a else [], p=""); continue
    if ln.startswith("```"): code = not code; continue
    if code: P[cur]["p"] += ln
G = [("الشخصيات الأساسية", "هذه الأربع أولًا، لأن أغلب الصور بعدها تعتمد عليها.", "H0 I0 Y0 M0"),
     ("أيدي المشاهد", "الشورت كله بعين المشاهد، فهذه تظهر أكثر من غيرها.", "V1 V2 V3"),
     ("الهيدرا قطعًا", "", "Y1 Y2 Y3 Y4 Y5"), ("وجوه ووضعيات", "", "H3 I1 M1 M2 W1 W2"),
     ("الأماكن", "", "B1 B2 B3 B5 B6 B7 B8"), ("لقطات بعين المشاهد", "", "V4 V5 V6 V7 V8 V9"),
     ("لقطات قريبة", "", "K0 K2 K5 K6 K7 K10 K11 K12 K14"), ("الأشياء والختام", "", "P1 P2 P3 P4 P5 P6 P7 P8 P10 E1")]
order = [k for _, _, ks in G for k in ks.split()]; assert sorted(order) == sorted(P) and len(order) == 50
N = {k: i + 1 for i, k in enumerate(order)}
for k in order: assert all(N[a] < N[k] for a in P[k]["a"]), k
data = [dict(t=t, s=s, i=[dict(n=N[k], t=P[k]["t"], a=[[N[a], P[a]["t"]] for a in P[k]["a"]], p=P[k]["p"]) for k in ks.split()]) for t, s, ks in G]
img = base64.b64encode(open(D + "/hero.jpg", "rb").read()).decode()
h = open(D + "/template.html").read().replace("__IMG__", img).replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
open(D + "/index.html", "w").write(h)
open(D + "/../IMAGES.md", "w").write("# ترتيب الصور الخمسين\n\nسامر يحفظ الصور بأرقام الصفحة، وهذا مقابلها من رموز `PROMPTS.md`.\n\n| الرقم | الرمز | الصورة | أرفق معها |\n|---|---|---|---|\n" + "".join(f"| {N[k]} | {k} | {P[k]['t']} | {'، '.join(str(N[a]) for a in P[k]['a']) or '—'} |\n" for k in order))
