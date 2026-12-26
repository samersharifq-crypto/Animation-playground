"""إصلاحات صغيرة: سيف زائد في 32، وتكبير 30 و31 لأن الكاميرا تقرّب فيهما كثيرًا. python3 fix.py sr.onnx"""
import sys, os, cv2, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D + "/fixed", exist_ok=True)
a = cv2.imread(D + "/../images/32-K0.jpg"); h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8)
q = lambda P: np.array([(.15 * w + x * .35 * w / 900, .72 * h + y * .2 * h / 920) for x, y in P], np.int32)
cv2.fillPoly(m, [q([(229, 494), (268, 452), (292, 456), (268, 502), (330, 520), (338, 514), (354, 520), (354, 574), (322, 576), (320, 554), (232, 534)])], 255)
cv2.fillPoly(m, [q([(140, 470), (165, 470), (184, 488), (182, 508), (150, 508)])], 255)
cv2.imwrite(D + "/fixed/32.jpg", cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA), [1, 94])
if len(sys.argv) > 1:
    import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 3; s = ort.InferenceSession(sys.argv[1], o)
    for n in [x for x in ("30-V8", "31-V9") if not os.path.exists(f"{D}/fixed/{x[:2]}.jpg")]:
        a = cv2.imread(f"{D}/../images/{n}.jpg"); h, w = a.shape[:2]; out = np.zeros((h * 2, w * 2, 3), np.uint8); T, P = 384, 16; b = cv2.copyMakeBorder(a, P, P + T, P, P + T, cv2.BORDER_REFLECT)
        for y in range(0, h, T):
            for x in range(0, w, T):
                t = b[y:y + T + 2 * P, x:x + T + 2 * P, ::-1].astype(np.float32) / 255; r = s.run(None, {"input": t.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0).clip(0, 1)
                r = (cv2.resize(r, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[P * 2:-P * 2, P * 2:-P * 2, ::-1] * 255).astype(np.uint8); q = out[y * 2:(y + T) * 2, x * 2:(x + T) * 2]; q[:] = r[:q.shape[0], :q.shape[1]]
        cv2.imwrite(f"{D}/fixed/{n[:2]}.jpg", out, [1, 90]); print(n, flush=True)
