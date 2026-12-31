# The Kaaba's real walls, flattened from photographs (ref/credits.txt). Only straightened and coloured: no letter is drawn or invented.
import cv2, numpy as np
P = 260; W, D, H, Z = 11.68, 10.2, 14.0, 2.1                       # pixels a metre; the photo is hidden by people below 2.1 m
a = cv2.imread('ref/full9.jpg'); ox, oy = 1400, 950
def flat(q, w):
    d = np.float32([(0, 0), (w * P, 0), (w * P, (H - Z) * P), (0, (H - Z) * P)]); M = cv2.getPerspectiveTransform(np.float32(q), d); return cv2.warpPerspective(a, M, (int(w * P), int((H - Z) * P)), flags=cv2.INTER_LANCZOS4), M
f, M = flat([(ox + 42, oy + 30), (ox + 868, oy + 283), (ox + 914, oy + 1265), (ox + 60, oy + 1265)], W)
s, _ = flat([(810 + 30 * 2.271, 960 + 142 * 2.271), (ox + 42, oy + 30), (ox + 60, oy + 1265), (810 + 33 * 2.271, oy + 1265)], D)
c = cv2.imread('ref/full20.jpg'); q = cv2.perspectiveTransform(np.float32([[(ox + 172, oy + 537), (ox + 433, oy + 585), (ox + 462, oy + 1215), (ox + 190, oy + 1211)]]), M)[0]; print('curtain at (m)', (q / P).round(2).tolist())
x0, x1, y0, y1 = q[[0, 3], 0].mean(), q[[1, 2], 0].mean(), q[[0, 1], 1].mean(), q[[2, 3], 1].mean()
cw, ch = int(x1 - x0), int(y1 - y0); k = cv2.resize(c[0:4330, 8:2341], (cw, ch), interpolation=cv2.INTER_AREA).astype(np.float32)
g = np.clip((k[..., 2] - k[..., 0] * .55 - 34) / 70, 0, 1)[..., None]; l = k.max(2, keepdims=True); m = np.clip((l - 70) / 90, 0, 1); k = k * np.array([.62, .86, .98]) * (m * .9 + .06)   # night light: the blue cloth goes black
X, Y = int(x0), int(y0); f = f.astype(np.float32); f[Y:Y + ch, X:X + cw] = k * 1.02
def finish(t, n):
    t = t.astype(np.float32); keep = np.zeros(t.shape[:2], np.float32); R = lambda a, b, c, d: keep.__setitem__((slice(int(c * P), int(d * P)), slice(int(a * P), int(b * P))), 1)   # gold only where the real wall has gold (metres from the top left)
    ww = t.shape[1] / P; R(0, ww, 3.42, 4.68); R(.0, ww, 4.8, 6.05)
    if n == 'wall-door': R(1.3, 4.95, 4.75, 11.85); R(0, .45, 6.05, 11.6)
    else: R(ww - .5, ww, 6.05, 11.6); hz = cv2.GaussianBlur(t.min(2), (0, 0), 40)[..., None]; t = np.clip(t - hz * .8, 0, 255) * (1 + hz / 160)
    keep = cv2.GaussianBlur(keep, (0, 0), 3)[..., None]; t = t * keep; t[:, :3] = 0; t[:, -14:] *= 0; v = t.max(2, keepdims=True); m = np.clip((v - 62) / 60, 0, 1); t = t * (.16 + .84 * m); cv2.imwrite(n + '.png', np.clip(t, 0, 255).astype(np.uint8)); cv2.imwrite(n + '-gold.png', (np.clip((v[..., 0] - 80) / 70, 0, 1) * 255).astype(np.uint8))
finish(f, 'wall-door'); finish(s, 'wall-side')
o = np.hstack([cv2.imread('wall-side.png'), cv2.imread('wall-door.png')]); cv2.imwrite('out/walls.jpg', cv2.resize(o, None, fx=.32, fy=.32, interpolation=cv2.INTER_AREA))
