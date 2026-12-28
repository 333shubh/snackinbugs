"""Animates the reel. Every cut lands on a 120 bpm beat. Characters move on twos (12 poses a second), the camera on ones.

python film/render.py                 every frame, into export/work/frames
python film/render.py spill flat      only those shots
python film/render.py --sheet spill   a contact sheet of a shot, export/work/look.png
"""
import sys, pathlib, math, functools, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent
P, FR = ROOT / "export/work/pieces", ROOT / "export/work/frames"
W, H, FPS = 1080, 1920, 24
SHOTS = [("party", 3.0), ("phone", 1.0), ("app", 2.0), ("order", 1.5), ("pack", 2.0),
         ("spill", 2.0), ("flat", 2.0), ("bowl", 2.0), ("share", 2.5), ("ending", 3.5)]
cv2.setNumThreads(1)

# ---------- helpers
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def ease(x): return x * x * (3 - 2 * x)
def out(x, p=3): return 1 - (1 - x) ** p
def into(x, p=2): return x ** p
def back(x, s=1.4): x -= 1; return x * x * ((s + 1) * x + s) + 1
def twos(t): return math.floor(t * 12 + 1e-6) / 12
def wob(t, hz, ph=0.): return math.sin(2 * math.pi * (hz * t + ph))

@functools.lru_cache(None)
def pic(name): return cv2.imread(str(P / f"{name}.png"), cv2.IMREAD_COLOR)
@functools.lru_cache(None)
def piece(name):
    a = cv2.imread(str(P / f"{name}.png"), cv2.IMREAD_UNCHANGED).astype("float32"); al = a[..., 3] > 0
    ys, xs = np.nonzero(al.any(1))[0], np.nonzero(al.any(0))[0]; y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    a = cv2.copyMakeBorder(a[y0:y1, x0:x1], 2, 2, 2, 2, cv2.BORDER_CONSTANT); a[..., :3] *= a[..., 3:] / 255.
    return a, x0 - 2, y0 - 2

def draw(dst, name, dx=0., dy=0., rot=0., sx=1., sy=1., pivot=None, clip=None, fade=1.):
    """Puts a cutout on dst, moved, turned and stretched about pivot (painting coordinates)."""
    a, ox, oy = piece(name) if isinstance(name, str) else name; h, w = a.shape[:2]
    px, py = pivot or (ox + w / 2, oy + h / 2); r = math.radians(rot); c, s = math.cos(r), math.sin(r)
    A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]); T = np.array([px + dx, py + dy]) + A @ np.array([ox - px, oy - py])
    cor = (A @ np.array([[0, w, w, 0], [0, 0, h, h]])).T + T; x0, y0 = np.floor(cor.min(0)).astype(int) - 1; x1, y1 = np.ceil(cor.max(0)).astype(int) + 1
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(dst.shape[1], x1), min(dst.shape[0], y1)
    if x1 <= x0 or y1 <= y0: return dst
    M = np.c_[A, T - (x0, y0)]; f = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR if min(sx, sy) > .6 else cv2.INTER_AREA)
    f *= fade
    if clip is not None: f *= clip[y0:y1, x0:x1, None]
    d = dst[y0:y1, x0:x1].astype("float32"); dst[y0:y1, x0:x1] = np.clip(d * (1 - f[..., 3:] / 255.) + f[..., :3], 0, 255).round().astype("uint8"); return dst

def shade(dst, cx, cy, rx, ry, k=.42, rot=0.):
    """A flat gouache shadow on the floor."""
    if k <= 0 or rx < 1 or ry < 1: return dst
    m = np.zeros(dst.shape[:2], "uint8"); cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), rot, 0, 360, 255, -1, cv2.LINE_AA)
    y0, y1, x0, x1 = max(0, int(cy-rx-9)), min(dst.shape[0], int(cy+rx+9)), max(0, int(cx-rx-9)), min(dst.shape[1], int(cx+rx+9))
    if y1 <= y0 or x1 <= x0: return dst
    a = cv2.GaussianBlur(m[y0:y1, x0:x1], (0, 0), 1.2)[..., None] / 255. * k; d = dst[y0:y1, x0:x1]
    dst[y0:y1, x0:x1] = (d * (1 - a) + np.array([40, 24, 16]) * a).round().astype("uint8"); return dst

def warp(img, moves):
    """Puppet-style bending. Each move: centre, radii, then dx, dy, rot, sx, sy and an optional pivot."""
    q = 4; h, w = img.shape[:2]; gy, gx = np.mgrid[0:h // q + 1, 0:w // q + 1].astype("float32") * q
    DX, DY = np.zeros_like(gx), np.zeros_like(gx)
    for m in moves:
        cx, cy, rx, ry = m["at"]; px, py = m.get("pivot", (cx, cy)); core = m.get("core", .45)
        d = np.sqrt(((gx - cx) / rx) ** 2 + ((gy - cy) / ry) ** 2); k = np.clip((1 - d) / (1 - core), 0, 1); k = k * k * (3 - 2 * k)
        r = math.radians(-m.get("rot", 0.)); c, s = math.cos(r), math.sin(r); ux, uy = gx - px - m.get("dx", 0.), gy - py - m.get("dy", 0.)
        DX += k * ((c * ux - s * uy) / m.get("sx", 1.) + px - gx); DY += k * ((s * ux + c * uy) / m.get("sy", 1.) + py - gy)
    mx = cv2.resize(gx + DX, None, fx=q, fy=q, interpolation=cv2.INTER_LINEAR); my = cv2.resize(gy + DY, None, fx=q, fy=q, interpolation=cv2.INTER_LINEAR)
    off = (q - 1) / 2; Y, X = np.mgrid[0:h, 0:w].astype("float32"); dx = cv2.resize(DX, ((w // q + 1) * q, (h // q + 1) * q)); dy = cv2.resize(DY, ((w // q + 1) * q, (h // q + 1) * q))
    return cv2.remap(img, X + dx[:h, :w], Y + dy[:h, :w], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def blink(img, eyes, k):
    """Closes painted eyes: the lid slides down to the lower lash line. eyes = (x0, x1, skin top, lid, lower lid)."""
    if k <= 0: return img
    o = img.copy()
    for x0, x1, top, lid, low in eyes:
        X, Y = np.meshgrid(np.arange(x0 - 14, x1 + 15, dtype="float32"), np.arange(top, low + 9, dtype="float32"))
        side = np.clip(np.minimum(X - (x0 - 14), (x1 + 14) - X) / 14, 0, 1); side = side * side * (3 - 2 * side)
        new = lid + (low - lid) * .82 * k * side
        s = np.where(Y < new, top + (Y - top) * (lid - top) / np.maximum(new - top, 1), lid + (Y - new) * (low + 8 - lid) / np.maximum(low + 8 - new, 1))
        o[top:low + 9, x0 - 14:x1 + 15] = cv2.remap(img, X, s.astype("float32"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return o
def lids(t, *starts):
    """A blink takes four drawings: half, shut, shut, half."""
    for s in starts:
        n = int(round((t - s) * 12))
        if 0 <= n < 4: return (.55, 1., 1., .5)[n]
    return 0.

def camera(img, z=1., cx=W/2, cy=H/2, dx=0., dy=0., rot=0.):
    if z == 1 and not dx and not dy and not rot: return img[:H, :W]
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[:, 2] += (dx, dy)
    if not rot:                                     # never show past the edge of the painting
        h, w = img.shape[:2]; M[0, 2] = clamp(M[0, 2], W - w * z, 0); M[1, 2] = clamp(M[1, 2], H - h * z, 0)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

@functools.lru_cache(None)
def words(name, width):
    """Loads painted words and works out which letter belongs to which line, since the tails and tops overlap."""
    a = cv2.imread(str(P / f"{name}.png"), cv2.IMREAD_UNCHANGED).astype("float32"); k = width / a.shape[1]
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h = a.shape[0]
    n, lab, _, mid = cv2.connectedComponentsWithStats((a[..., 3] > 20).astype("uint8")); two = np.zeros(n); two[1:] = mid[1:, 1] > h * .49
    two = cv2.dilate(two[lab].astype("float32"), np.ones((5, 5), "uint8")) * (1 - cv2.dilate(((lab > 0) & (two[lab] == 0)).astype("float32"), np.ones((3, 3), "uint8")))
    return a, (1 - two, two)

def lettering(img, name, x, y, width, lines):
    """Painted words that arrive left to right, one line at a time. lines = how much of each line shows, 0 to 1."""
    a, line = words(name, width); h, w = a.shape[:2]; X = np.arange(w, dtype="float32")
    m = sum(line[n] * np.clip((v * (w + 80) - X) / 80, 0, 1)[None] for n, v in enumerate(lines))
    al = a[..., 3:] / 255. * m[..., None]; r = img[y:y+h, x:x+w]; img[y:y+h, x:x+w] = (r * (1 - al) + a[..., :3] * al).round().astype("uint8"); return img

@functools.lru_cache(None)
def tooth(i): return cv2.GaussianBlur(np.random.default_rng(40 + i).normal(0, 1, (H, W)).astype("float32"), (0, 0), 1.1) * 5.5

# ---------- shots. t is seconds into the shot, s is the same time held on twos.
def party(t, i):
    s = twos(t); base = pic("party"); up = 190; tall = np.vstack([base[:up][::-1], base])
    shake = 0.
    for a in (.25, .75, 1.25): shake += wob(s - a, 4) * (1 - seg(s, a, a + .42)) * (a <= s < a + .42)
    sway = wob(s, 1)                                # one sway per beat pair, so the party keeps time
    look = ease(seg(s, 1.75, 2.1))
    tall = warp(tall, [dict(at=(420, 1050, 190, 175), pivot=(480, 1010), rot=8 * shake, dy=-7 * abs(shake), core=.6),
        dict(at=(585, 1035, 150, 165), pivot=(585, 1130), rot=-5 * look + 1.2 * shake, dy=5 * look),
        dict(at=(110, 1170, 200, 330), pivot=(110, 1500), rot=1.5 * sway), dict(at=(980, 1190, 190, 330), pivot=(980, 1500), rot=-1.5 * sway),
        dict(at=(745, 1130, 95, 160), pivot=(745, 1300), rot=1.6 * wob(s, 1, .25)), dict(at=(270, 1040, 70, 150), pivot=(270, 1200), rot=1.8 * wob(s, 1, .3))])
    if s >= .5:                                     # the only thing left in the bowl: one bare stem
        f = clamp((s - .5) / .42); x, y, r = 432 - 30 * f, 1120 + 285 * into(f), 260 * f
        if f >= 1: hop = max(0, 1 - (s - .92) / .25) * abs(wob(s - .92, 2)); y -= 26 * hop; r += 30 * hop
        c, n = math.cos(math.radians(r)), math.sin(math.radians(r))
        pts = np.array([[(u * c - v * n) + x, (u * n + v * c) + y] for u, v in ((-20, 6), (-8, -1), (4, -2), (18, -11))])
        cv2.polylines(tall, [np.round(pts * 16).astype("int32")], False, (52, 74, 98), 7, cv2.LINE_AA, 4)
        cv2.polylines(tall, [np.round((pts[1:3] + [[0, 0], [2, 15]]) * 16).astype("int32")], False, (52, 74, 98), 5, cv2.LINE_AA, 4)
    f = camera(tall, 1 + .03 * ease(t / 3), 540, 1050)
    return lettering(f, "title", 80, 218, 920, (1., out(seg(s, .9, 1.55), 2)))

def phone(t, i):
    s = twos(t); tap = max(ease(seg(s, .15, .25)) - ease(seg(s, .33, .42)), 0); im = pic("phone")
    im = warp(im, [dict(at=(350, 985, 95, 130), dx=8 * tap - 5, dy=-5 * tap + 3), dict(at=(230, 830, 230, 230), pivot=(180, 1010), rot=1.6 * wob(s, 1), dy=3 * tap)])
    z = 1.04 + .1 * t + 1.1 * into(seg(t, .55, 1.0), 3); return camera(im, z, 428, 868, (540 - 428) * into(seg(t, .55, 1.), 3), (908 - 868) * into(seg(t, .55, 1.), 3))

def app(t, i):
    s = twos(t); hit = .75; im = pic("app-before" if s < hit else "app-after").copy()
    if hit <= s < hit + .25:                        # only the button pops, nothing around it
        k = 1 + .16 * (hit + .25 - s) * 4; x0, y0, x1, y1 = 634, 1011, 806, 1083; btn = im[y0:y1, x0:x1].astype("float32"); m = np.zeros(btn.shape[:2], "uint8")
        cv2.rectangle(m, (15, 2), (x1-x0-16, y1-y0-3), 255, -1); cv2.rectangle(m, (2, 15), (x1-x0-3, y1-y0-16), 255, -1)
        for c in ((15, 15), (x1-x0-16, 15), (15, y1-y0-16), (x1-x0-16, y1-y0-16)): cv2.circle(m, c, 13, 255, -1, cv2.LINE_AA)
        draw(im, (np.dstack([btn * (m[..., None] / 255.), m]).astype("float32"), x0, y0), sx=k, sy=k)
    if s >= hit + .15:
        clip = np.zeros((H, W), "float32"); clip[262:1546, 224:856] = 1
        draw(im, "app-pill", dy=230 * (1 - back(seg(s, hit + .15, hit + .5), 1.7)), clip=clip)
    come = back(seg(s, .1, .5), .6); press = 1. if hit <= s < hit + .12 else 0.; go = into(seg(s, hit + .25, hit + .65), 2)
    dx = 178 + 420 * (1 - come) + 50 * go * 6 + 16 * (1 - press) * (go == 0); dy = 78 + 620 * (1 - come) + 640 * go + 24 * (1 - press) * (go == 0)
    if go < 1: draw(im, "app-finger", dx=dx, dy=dy, sx=1 - .015 * press, sy=1 - .015 * press)
    return camera(im, 1.0 + .05 * ease(t / 2), 540, 900)

def order(t, i):
    s = twos(t); pop = back(seg(s, 0, .34), 2.2); nod = wob(s, 1); im = pic("order")
    im = warp(im, [dict(at=(570, 610, 190, 210), pivot=(575, 780), rot=3.2 * nod - 5 * (1 - pop), dy=22 * (1 - pop)),
        dict(at=(805, 1130, 330, 420), pivot=(800, 800), rot=-2.2 * wob(s, 1, .1) * (1 - .4 * t), dy=20 * (1 - pop), core=.8),
        dict(at=(420, 1140, 165, 150), pivot=(270, 1080), rot=5 * wob(s, 2), dx=10 * ease(seg(s, .4, .7))),
        dict(at=(150, 800, 190, 220), pivot=(120, 980), rot=2.2 * wob(s, 1, .2))])
    return camera(im, 1.13 - .13 * out(t / 1.0 if t < 1 else 1, 4) + .02 * t, 600, 860)

def pack(t, i):
    s = twos(t); im = pic("pack-plate").copy(); rise = back(seg(s, 0, .55), 1.1); slip = into(seg(s, 1.66, 2.0), 2)
    draw(im, "pack-hands", dy=14 + 800 * (1 - rise) + 26 * slip, rot=1.2 * wob(s, .5) * (1 - slip) + 9 * slip, dx=16 * slip, pivot=(540, 800)); draw(im, "pack-front", dy=9 * (s < .5) * wob(s, 4))
    return camera(im, 1.0 + .1 * ease(seg(t, .4, 1.7)), 500, 870)

SPILL = np.load(P / "spill.npy") if (P / "spill.npy").exists() else np.zeros((7, 3))
def spill(t, i):
    s = twos(t); im = pic("spill-plate"); reach = back(seg(s, .1, .55), 2.0); lift = ease(seg(s, .95, 1.15)) * (s < 1.25); stomp = max(0, 1 - (s - 1.25) / .2) * (s >= 1.25)
    im = warp(im, [dict(at=(645, 935, 270, 170), dx=-85 * (1 - reach) + 7 * wob(s, 3) * (s > .6), dy=4 * wob(s, 3, .25), core=.35),
        dict(at=(235, 800, 170, 190), pivot=(180, 900), rot=2.2 * wob(s, 2), dx=-14 * (1 - reach)),
        dict(at=(700, 665, 85, 105), pivot=(760, 720), dy=-34 * lift + 3 * stomp, rot=7 * lift, core=.5),
        dict(at=(438, 645, 130, 80), dy=-7 * abs(wob(s, 1))), dict(at=(255, 1080, 170, 150), rot=2.5 * wob(s, 3) * (s < .7))])
    order_ = (6, 5, 4, 3, 2, 1, 0)
    for n, g in enumerate(order_):
        x1, y1, w = SPILL[g]; a = .0 + .085 * n; k = clamp((s - a) / (1.15 - .06 * n))
        if k <= 0: continue
        k = out(k, 2.2); x0, y0 = 345, 1085
        if g == 4:                                  # this one rolls under the gold heel
            pts = np.array([(x0, y0), (640, 1060), (850, 930), (690, 742)], float); u = 1 - k
            x, y = u**3*pts[0] + 3*u*u*k*pts[1] + 3*u*k*k*pts[2] + k**3*pts[3]; squash = s >= 1.25; z = 1 - .25 * k
            slide = out(seg(s, 1.42, 2.0), 1.4); x += 560 * slide; y += 330 * slide
            if squash:
                shade(im, x + 5, y + 14, 50 + 25 * slide, 15, .4); draw(im, "spill-g4", dx=x-x1, dy=y-y1+8, sx=1.45 + .5 * slide, sy=.34 + .12 * slide, pivot=(x1, y1)); continue
        else: x, y, z = x0 + (x1-x0)*k, y0 + (y1-y0)*k, 1 + (1-k) * .25 * (g > 3)
        hop = abs(math.sin(k * 9)) * 26 * (1 - k); turn = math.hypot(x-x1, y-y1) / (w * .5) * 57
        shade(im, x + 6, y + w * .36 * z, w * .55 * z, w * .2 * z, .4 * (1 - hop / 60)); draw(im, f"spill-g{g}", dx=x-x1, dy=y-y1-hop, rot=-turn if g != 4 else turn, sx=z, sy=z, pivot=(x1, y1))
    jolt = 7 * stomp * (1 if i % 2 else -1); return camera(im, 1.07 + .09 * ease(t / 2), 590, 800, 0, jolt)

FLAT_EYES = [(408, 527, 925, 950, 1003), (596, 691, 938, 960, 1003)]
def flat(t, i):
    s = twos(t); im = pic("flat-plate"); slow = out(seg(s, 0, .62), 3); brow = ease(seg(s, 1.42, 1.58)); huff = ease(seg(s, 1.5, 1.7)) - ease(seg(s, 1.75, 1.95))
    im = blink(im, FLAT_EYES, lids(s, .92))
    im = warp(im, [dict(at=(470, 875, 105, 48), dy=-13 * brow, rot=-3 * brow, core=.55), dict(at=(560, 1112, 90, 46), sx=1 - .1 * huff, dy=3 * huff, core=.5),
        dict(at=(560, 1000, 420, 330), dy=5 * huff + 3 * wob(s, .5), core=.6)])
    x, y = 760 * (1 - slow), -120 * (1 - slow); spin = 5 * wob(s, 3) * (1 - seg(s, 0, .9))
    shade(im, 546 + x, 1424 + y, 134, 27, .5); draw(im, "flat-grape", dx=x, dy=y, rot=spin, sx=1 + .25 * (1 - slow))
    return camera(im, 1.0 + .13 * ease(t / 2), 555, 1150)

ABOVE = np.zeros((H, W), "float32"); ABOVE[:440] = 1
def bowl(t, i):
    s = twos(t); im = pic("bowl-plate").copy(); cx, cy = 500, 1549
    fall = into(seg(s, .5, 1.0), 2); hover = 1 - out(seg(s, 0, .3), 2); foot = -620 * hover - 235 * (1 - fall) * (1 - hover) + 8 * wob(s, 2) * (s < .5)
    land = seg(s, .58, .92); arrive = out(land, 2.6); jolt = max(0, 1 - (s - 1.0) / .25) * (s >= 1.0)
    im = warp(im, [dict(at=(70, 1470, 230, 190), dx=-7 * jolt, rot=1.5 * wob(s, 6) * (s < 1)), dict(at=(760, 860, 130, 95), pivot=(810, 860), dy=-9 * max(0, wob(s, 1)) * (s > 1.4), rot=0)])
    if land > 0: shade(im, 610 * arrive + 1500 * (1 - arrive), 1588, 225, 34, .45)
    shade(im, 505, 1622, 96, 21, .35)
    if land > 0: draw(im, "bowl-hand", dx=900 * (1 - arrive), dy=-190 * (1 - arrive) + 9 * jolt, rot=17 * (1 - arrive) - 1.2 * jolt, pivot=(640, 1450))
    draw(im, "bowl-grape", rot=6 * wob(s, 3) * (s < .55) - 4 * jolt * wob(s, 6), pivot=(cx, 1640), dy=2 * jolt)
    if foot > -9: draw(im, "bowl-foot", dy=min(0, foot) - 9, dx=-3, clip=ABOVE)
    draw(im, "bowl-foot", dy=foot + 7 * jolt); draw(im, "bowl-cloth")
    push = 1.0 + .03 * t + .055 * out(seg(t, 1.0, 1.12), 2); return camera(im, push, 520, 1350, 0, 10 * jolt * (1 if i % 2 else -1))

SHARE = [(423., 988.), (471., 1013.), (518., 1032.)]
HIS = [(631, 662, 742, 755, 781), (700, 745, 712, 727, 757)]
_b = np.zeros((H, W), "uint8"); cv2.ellipse(_b, (604, 1133), (133, 47), 0, 0, 360, 255, -1); _b[1133:1330, 480:760] = 255
BOWL = cv2.GaussianBlur(_b, (0, 0), 1.2)[..., None].astype("float32") / 255
def steady(new, old):
    """The curtain behind them stays put while they move."""
    def cloth(a): f = a.astype(int); return ((f.min(2) > 135) & (f[..., 2] - f[..., 0] < 72)).astype("uint8")
    k = cv2.erode(cloth(new) & cloth(old), np.ones((5, 5), "uint8")); k[800:, 620:] = 0; k[1075:] = 0
    k = cv2.GaussianBlur(k.astype("float32"), (0, 0), 1.2)[..., None]; return (new * (1 - k) + old * k).round().astype("uint8")
def share(t, i):
    s = twos(t); im = pic("share-plate").copy(); tip = 10 * ease(seg(s, .45, .7)) - 4 * ease(seg(s, 1.5, 1.8)); piv = (385, 975); happy = ease(seg(s, 1.5, 1.75)); im = blink(im, HIS, lids(s, .15, 1.9))
    drops = (1.17, .96, .75); bob = sum(max(0, 1 - (s - d - .25) / .2) * (s >= d + .25) for d in drops)
    held = im; im = warp(im, [dict(at=(470, 985, 176, 150), pivot=piv, rot=tip, core=.78)]); im = (im * (1 - BOWL) + held * BOWL).round().astype("uint8")
    im = warp(im, [dict(at=(605, 1170, 190, 110), dy=6 * bob, core=.6), dict(at=(690, 700, 190, 220), pivot=(720, 880), rot=-4 * happy + 1.0 * wob(s, .5), dy=-8 * happy),
        dict(at=(385, 700, 180, 200), pivot=(330, 880), rot=2.6 * happy + 1.2 * wob(s, .5, .3))])
    im = steady(im, held); Y, X = np.mgrid[0:H, 0:W]; inside = ((((X - 604) / 121.) ** 2 + ((Y - (1133 + 6 * bob)) / 39.) ** 2 < 1) | (Y < 1133)).astype("float32"); inside = cv2.GaussianBlur(inside, (0, 0), .8)
    r = math.radians(tip); rest = ((640, 1146), (604, 1153), (566, 1146))
    for g in (2, 1, 0):
        x1, y1 = SHARE[g]; d = drops[g]; u, v = x1 - piv[0], y1 - piv[1]; x, y = piv[0] + u*math.cos(r) - v*math.sin(r), piv[1] + u*math.sin(r) + v*math.cos(r); turn = tip
        k = seg(s, d, d + .27); q = seg(s, d - .15, d); ex, ey = 590., 1072.
        x += (ex - x) * q; y += (ey - y) * q; turn += 90 * q
        if k > 0: x = ex + (rest[g][0] - ex) * k; y = ey + (rest[g][1] - ey) * into(k, 1.6) - 40 * k * (1 - k); turn += 160 * k
        if k >= 1: h = max(0, 1 - (s - d - .27) / .25); y -= 16 * h * abs(wob(s - d, 2)); y += 6 * bob
        draw(im, f"share-g{g}", dx=x-x1, dy=y-y1, rot=turn, pivot=(x1, y1), clip=inside if k > 0 else None)
    return camera(im, 1.02 + .06 * ease(t / 2.5), 540, 900)

HIM = [(583, 617, 676, 690, 717), (643, 688, 664, 677, 703)]
@functools.lru_cache(None)
def small_print():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (800, 80)); f = ImageFont.truetype("C:/Windows/Fonts/segoeuisb.ttf" if pathlib.Path("C:/Windows/Fonts/segoeuisb.ttf").exists() else "C:/Windows/Fonts/segoeuib.ttf", 34)
    ImageDraw.Draw(im).text((400, 40), "unofficial concept", font=f, fill=255, anchor="mm"); return np.asarray(im).astype("float32") / 255
def ending(t, i):
    s = twos(t); im = blink(pic("ending"), HIM, lids(s, .75, 2.4)); near = back(seg(s, .05, .5), 1.2); bite = max(0, 1 - (s - .5) / .4) * (s >= .5); soft = ease(seg(s, .9, 1.4))
    im = warp(im, [dict(at=(590, 800, 150, 175), pivot=(480, 990), dx=-46 * (1 - near), dy=20 * (1 - near), core=.3), dict(at=(665, 720, 200, 230), pivot=(700, 900), rot=2.6 * bite * wob(s, 2) - 1.6 * soft + .9 * wob(s, .5), dy=-5 * bite),
        dict(at=(385, 730, 170, 210), pivot=(330, 900), rot=2.4 * soft + 1.0 * wob(s, .5, .4)), dict(at=(870, 1525, 130, 85), dy=-9 * max(0, wob(s, 1)) * (s > 1), rot=2 * wob(s, 1) * (s > 1))])
    f = camera(steady(im, pic("ending")), 1.0 + .035 * ease(t / 3.5), 540, 1200)
    f = lettering(f.copy(), "endline", 130, 205, 820, (out(seg(s, .9, 1.35), 2), out(seg(s, 1.5, 2.15), 2)))
    a = small_print()[..., None] * .82 * ease(seg(t, 2.3, 2.7)); y, x = 418, 140; r = f[y:y+80, x:x+800]; f[y:y+80, x:x+800] = (r * (1 - a) + np.array([198, 222, 240]) * a).round().astype("uint8"); return f

def frame(job):
    name, i, n = job; img = globals()[name](i / FPS, i); g = tooth((n // 3) % 4)   # the paper grain breathes, like photographed paint
    cv2.imwrite(str(FR / f"{n:04d}.png"), np.clip(img.astype("float32") + g[..., None], 0, 255).round().astype("uint8"), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return n
def jobs(names=None):
    n = 0; out_ = []
    for name, d in SHOTS:
        for i in range(round(d * FPS)):
            if not names or name in names: out_.append((name, i, n))
            n += 1
    return out_
if __name__ == "__main__":
    args = sys.argv[1:]; FR.mkdir(parents=True, exist_ok=True)
    if args and args[0] == "--sheet":
        js = jobs(args[1:]); step = max(1, round(len(js) / 18)); js = js[::step][:18]
    else: js = jobs(args)
    with ProcessPoolExecutor(10) as ex: done = list(ex.map(frame, js, chunksize=2))
    if args and args[0] == "--sheet":
        ims = [cv2.resize(cv2.imread(str(FR / f"{n:04d}.png")), (320, 569), interpolation=cv2.INTER_AREA) for n in done]
        while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(ROOT / "export/work/look.png"), np.vstack([np.hstack(ims[k:k+6]) for k in range(0, len(ims), 6)]))
    print(len(done), "frames")
