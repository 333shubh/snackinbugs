"""Turns the paintings into film pieces: prints the real artwork on, then cuts out everything that moves.

Everything comes out at 1080 x 1920 in export/work/pieces. Run after art/make_bag_print.py and make_app_screen.py.
"""
import sys, pathlib, cv2, numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "art"))
from place_print import place, as_ink
SRC, WORK = ROOT / "export/source", ROOT / "export/work"
OUT = WORK / "pieces"; OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

def src(name): return Image.open(SRC / f"{name}.png").convert("RGB")
def full(im): return np.asarray(im.convert("RGB").resize((W, H), Image.LANCZOS)).copy()
def save(name, a): Image.fromarray(a.astype("uint8")).save(OUT / f"{name}.png")
def poly(pts, blur=0):
    m = np.zeros((H, W), "uint8"); cv2.fillPoly(m, [np.array(pts, "int32")], 255); return m
def diff(a, b, cut=26):
    d = np.abs(a.astype(int) - b).max(2).astype("uint8")
    return ((cv2.GaussianBlur(d, (0, 0), 1.6) > cut) * 255).astype("uint8")
def biggest(m, near=None):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return m
    k = lab[near[1], near[0]] if near and lab[near[1], near[0]] else 1 + st[1:, 4].argmax()
    return ((lab == k) * 255).astype("uint8")
def solid(m, r=7):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r*2+1,)*2); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    o = np.zeros_like(m); cv2.drawContours(o, c, -1, 255, -1); return o
def cut(img, m, shrink=1):
    """RGBA cutout. The edge is pulled in slightly and its colour bled outwards so no halo shows."""
    if shrink: m = cv2.erode(m, np.ones((3, 3), "uint8"), iterations=shrink)
    core = cv2.erode(m, np.ones((3, 3), "uint8"), iterations=2) > 0
    _, lab = cv2.distanceTransformWithLabels((~core).astype("uint8"), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    yx = np.zeros((lab.max() + 1, 2), int); ys, xs = np.nonzero(core); yx[lab[ys, xs]] = np.c_[ys, xs]
    rgb = np.where(core[..., None], img, img[yx[lab][..., 0], yx[lab][..., 1]])
    return np.dstack([rgb, cv2.GaussianBlur(m, (0, 0), .8)])
def is_green(a, lo=30):
    r, g, b = (a[..., i].astype(int) for i in range(3)); return (((g - b) > lo + 30) & (g > r - 6)).astype("uint8") * 255

def on_screen(im, art, quad, mask, grain):
    """Prints a screen. The base is evened out first so the dark phone frame can't cause a glow at the edge."""
    a = np.asarray(im).astype(float); m = np.asarray(mask) > 250; e = cv2.erode(m.astype("uint8"), np.ones((9, 9), "uint8")) > 0
    tex = a - np.median(a[e], axis=0); flat = np.where(e, np.clip(tex.mean(2), -16, 16), 0)[..., None].repeat(3, 2) + 236
    p = np.asarray(place(Image.fromarray(flat.clip(0, 255).astype("uint8")), art, quad, 1, grain)).astype(float)
    k = np.asarray(mask)[..., None] / 255.; return Image.fromarray((a * (1-k) + p * k).round().astype("uint8"))

def phone():
    im = src("scene-phone-blank"); a = np.asarray(im).astype(int)
    m = ((a[..., 0] - a[..., 2] > 150) & (a[..., 1] > 135)).astype("uint8") * 255
    m = solid(biggest(m, (370, 720)), 2); m = cv2.GaussianBlur(m, (0, 0), .7)
    art = Image.open(WORK / "app-splash.png").convert("RGBA")
    out = on_screen(im, art, [(337, 655), (431, 663), (403, 873), (308, 861)], Image.fromarray(m), .5)
    save("phone", full(out))

def app():
    blank = Image.fromarray(full(src("scene-app-blank"))); a = np.asarray(blank)
    m = np.zeros((H, W), "uint8"); m[262:1555, 219:861] = 255
    pale = ((a.min(2) > 175) * 255).astype("uint8"); m = solid(biggest(cv2.bitwise_and(pale, m), (540, 900)), 3)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), "uint8")), (0, 0), .8); mask = Image.fromarray(m)
    quad = [(219, 262), (860, 262), (860, 1554), (219, 1554)]
    for n in ("before", "after"):
        save(f"app-{n}", np.asarray(on_screen(blank, Image.open(WORK / f"app-{n}.png").convert("RGBA"), quad, mask, .35)))
    pill = Image.open(WORK / "app-pill.png").convert("RGBA").resize((641, 1292), Image.LANCZOS)
    c = Image.new("RGBA", (W, H)); c.paste(pill, (219, 262)); c.save(OUT / "app-pill.png")
    f = full(src("scene-app-finger")); d = diff(f, a, 34); skin = ((f[..., 0].astype(int) - f[..., 2]) > 55).astype("uint8") * 255
    zone = poly([(540, 960), (640, 940), (830, 1270), (1080, 1330), (1080, 1920), (900, 1920), (580, 1560), (590, 1350)])
    hand = cv2.bitwise_and(cv2.bitwise_and(d, skin), zone)
    save("app-finger", cut(f, solid(biggest(hand, (800, 1300)), 9), 1))

def pack():
    blank, plate = src("scene-pack-blank"), src("plate-pack").resize((941, 1670))
    front = as_ink(Image.open(SRC / "pack-front.png")); s = 462; cx, cy = 387, 661
    thumb = Image.new("L", blank.size, 255); ImageDraw.Draw(thumb).polygon([(90, 735), (168, 735), (168, 850), (90, 850)], fill=0)
    p = place(blank, front, [(cx-s/2, cy-s/2), (cx+s/2, cy-s/2), (cx+s/2, cy+s/2), (cx-s/2, cy+s/2)], 1, .5, thumb)
    bag = Image.open(WORK / "bag-print.png").convert("RGBA"); box = bag.getchannel("A").getbbox()
    logo = bag.crop((box[0], box[1], box[2], int(bag.height * .68))); logo = logo.crop(logo.getchannel("A").getbbox())
    w = 470; h = w * logo.height / logo.width; x, y = 469 - w/2, 1212
    plate = place(plate, logo, [(x, y), (x+w, y), (x+w, y+h), (x, y+h)], .95, .9)
    P, B = full(p), full(plate); raw = full(blank).astype(int); m = diff(full(blank), full(src("plate-pack")), 30)
    skin = ((raw[..., 1] < raw[..., 0] * .79) & (raw[..., 0] - raw[..., 2] > 38)).astype("uint8") * 255
    tray = poly([(748, 500), (900, 500), (965, 540), (965, 1000), (930, 1030), (748, 1030)]); m = cv2.bitwise_and(m, cv2.bitwise_or(skin, tray))
    arm = raw[..., 1] < raw[..., 0] * .695; m[1185:][~arm[1185:]] = 0       # the bag's rim is browner than her arms
    sleeve = poly([(134, 485), (753, 483), (754, 1032), (136, 1033)]); m = cv2.bitwise_or(m, sleeve)
    m[1262:, 57:1023] = 0; m = solid(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), "uint8")), 6)
    front_ = poly([(56, 1279), (1022, 1279), (1026, 1920), (52, 1920)]); save("pack-front", cut(B, front_, 0)); save("pack-plate", B); save("pack-hands", cut(P, m, 1))

def fill_floor(a, m, grow=9, spread=45, clean=1560):
    """Covers a hole with the floor's own colour plus real paper grain from an empty bit of floor."""
    m = cv2.dilate(m, np.ones((grow, grow), "uint8")); f = a.astype("float32")
    navy = ((f[..., 2] - f[..., 0] > 26) & (f.max(2) < 120) & (cv2.dilate(m, np.ones((9, 9), "uint8")) == 0)).astype("float32")
    navy = cv2.erode(navy, np.ones((5, 5), "uint8")); w = cv2.GaussianBlur(navy, (0, 0), spread) + 1e-6
    colour = cv2.GaussianBlur(f * navy[..., None], (0, 0), spread) / w[..., None]
    bit = f[clean:clean+320, 40:1040]; bit = bit - cv2.GaussianBlur(bit, (0, 0), 25)
    tex = np.zeros_like(f); strip = np.vstack([bit, bit[::-1]] * 4)[:H]; tex[:, 40:1040] = strip; tex[:, :40] = strip[:, :40]; tex[:, 1040:] = strip[:, -40:]
    k = cv2.GaussianBlur(m, (0, 0), 2)[..., None] / 255.; return (a * (1-k) + np.clip(colour + tex, 0, 255) * k).round().astype("uint8")

def grapes_in(a, zone):
    g = cv2.morphologyEx(cv2.bitwise_and(is_green(a), zone), cv2.MORPH_OPEN, np.ones((3, 3), "uint8"))
    n, lab, st, ce = cv2.connectedComponentsWithStats(g); out = []
    for i in range(1, n):
        if st[i, 4] > 500: out.append(((lab == i) * 255).astype("uint8"))
    return out

def spill():
    a = full(src("scene-spill")); zone = poly([(330, 1950), (330, 1080), (700, 860), (1080, 780), (1080, 1300), (600, 1250)])
    zone = poly([(355, 1290), (355, 1090), (520, 1010), (700, 950), (820, 880), (980, 815), (1080, 815), (1080, 900), (900, 990), (650, 1270)])
    gs = grapes_in(a, zone); gs.sort(key=lambda m: np.nonzero(m)[1].mean()); hole = np.zeros((H, W), "uint8"); info = []
    for i, g in enumerate(gs):
        ys, xs = np.nonzero(g); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        box = np.zeros_like(g); box[max(0, y0-22):y1+16, max(0, x0-10):x1+22] = 255
        stem = ((a[..., 0].astype(int) - a[..., 2] > -2) & (a.max(2) > 70)).astype("uint8") * 255
        m = solid(cv2.bitwise_or(g, cv2.bitwise_and(cv2.bitwise_and(stem, box), cv2.dilate(g, np.ones((25, 25), "uint8")))), 2)
        save(f"spill-g{i}", cut(a, m, 0)); info.append((float(xs.mean()), float(ys.mean()), int(x1-x0)))
        hole |= cv2.dilate(m, np.ones((5, 5), "uint8")); shade = np.zeros_like(g)
        cv2.ellipse(shade, (int(xs.mean())+8, y1-4), (int((x1-x0)*.75), 16), 0, 0, 360, 255, -1); hole |= shade
    print("spill grapes", info); np.save(OUT / "spill.npy", np.array(info)); hole[:1106, :377] = 0; hole[:, :370] = 0; save("spill-plate", fill_floor(a, hole))

def flat():
    a = full(src("scene-flat")); zone = poly([(390, 1300), (390, 1500), (700, 1500), (700, 1300)])
    g = grapes_in(a, zone)[0]; zone2 = poly([(400, 1300), (400, 1462), (700, 1462), (700, 1300)])
    brown = ((a[..., 0].astype(int) - a[..., 2] > 0)).astype("uint8") * 255
    m = solid(biggest(cv2.bitwise_or(g, cv2.bitwise_and(brown, zone2)), tuple(int(v.mean()) for v in np.nonzero(g)[::-1])), 3)
    ys, xs = np.nonzero(m); print("flat grape", xs.min(), xs.max(), ys.min(), ys.max())
    save("flat-grape", cut(a, m, 0)); hole = m.copy()
    cv2.ellipse(hole, (int(xs.mean()), ys.max()-26), (150, 44), 0, 0, 360, 255, -1); save("flat-plate", fill_floor(a, hole))

def bowl():
    a, b = full(src("frame-01-bowl")), full(src("plate-bowl")); d = diff(a, b, 28)
    # match the clean plate to the original wherever nothing moved, so no colour jump shows
    still = cv2.dilate(d, np.ones((31, 31), "uint8")) == 0
    for c in range(3):
        p = np.polyfit(b[..., c][still][::50].astype(float), a[..., c][still][::50].astype(float), 1); b[..., c] = np.clip(b[..., c]*p[0]+p[1], 0, 255)
    foot = cv2.bitwise_and(d, poly([(100, 330), (400, 330), (560, 700), (790, 830), (790, 960), (600, 1090), (440, 980), (424, 1160), (408, 1160), (330, 960), (250, 900), (280, 720)]))
    grape = grapes_in(a, poly([(380, 1420), (380, 1680), (620, 1680), (620, 1420)]))[0]
    stem = poly([(541, 1498), (532, 1493), (540, 1478), (539, 1464), (549, 1456), (557, 1460), (552, 1480)])
    grape = solid(cv2.bitwise_or(grape, stem), 2)
    hand = cv2.bitwise_and(d, poly([(240, 1400), (330, 1150), (420, 1125), (640, 1120), (830, 1020), (890, 920), (1080, 900), (1080, 1300), (840, 1560), (640, 1570), (500, 1520)]))
    sleeve = poly([(1080, 760), (1010, 850), (935, 945), (1010, 1010), (1060, 1185), (1080, 1190)])
    m = solid(cv2.bitwise_or(cv2.bitwise_or(hand, grape), sleeve), 6)
    m = cv2.bitwise_and(m, cv2.bitwise_not(poly([(392, 1110), (442, 1110), (442, 1142), (396, 1166)])))
    bowl_rgb = a.copy(); mark = poly([(390, 1120), (442, 1120), (442, 1185), (390, 1185)]) > 0; bowl_rgb[mark] = np.roll(a, -70, 0)[mark]; hole = cv2.dilate(grape, np.ones((11, 11), "uint8"))
    bowl_rgb = cv2.inpaint(bowl_rgb, hole, 9, cv2.INPAINT_TELEA)
    keep = poly([(0, 0), (1080, 0), (1080, 1920), (820, 1560), (720, 1562), (600, 1530), (480, 1480), (300, 1430), (0, 1400)]); m = cv2.bitwise_and(m, keep)
    cloth = ((b.min(2) > 120) * 255).astype("uint8"); cloth[520:] = 0; save("bowl-cloth", cut(b, solid(biggest(cloth, (500, 100)), 4), 0)); save("bowl-plate", b); foot[:440][a[:440].min(2) > 105] = 0; save("bowl-foot", cut(a, solid(biggest(foot), 4), 1)); save("bowl-hand", cut(bowl_rgb, solid(biggest(m), 3), 1)); save("bowl-grape", cut(a, grape, 0))
    ys, xs = np.nonzero(grape); print("bowl grape", xs.mean(), ys.mean())

def share():
    im = src("scene-share-blank"); k = 941 / 620
    art = Image.open(SRC / "pack-front.png")
    tl, tr, br, bl = [(x*k, y*k) for x, y in ((170, 920), (398, 920), (424, 1022), (140, 1022))]
    printed = place(im, as_ink(art), [(tl[0]+6, tl[1]+4), (tr[0]-6, tr[1]+4), (br[0]-14, br[1]-5), (bl[0]+14, bl[1]-5)], 1, .4)
    a, b = full(printed), full(src("plate-share").resize((941, 1670))); d = diff(full(im), b, 26)
    gs = []
    for c in ((423, 988), (471, 1013), (518, 1032)):
        g = np.zeros((H, W), "uint8"); cv2.circle(g, c, 25, 255, -1); gs.append(g)
    m = np.zeros((H, W), "uint8")
    for g in gs: m |= g
    m = cv2.dilate(m, np.ones((17, 17), "uint8")); kk = cv2.GaussianBlur(m, (0, 0), 3)[..., None] / 255.
    save("share-plate", a * (1-kk) + b * kk); info = []
    gs.sort(key=lambda g: np.nonzero(g)[1].mean())
    for i, g in enumerate(gs): ys, xs = np.nonzero(g); info.append((xs.mean(), ys.mean(), xs.max()-xs.min())); save(f"share-g{i}", cut(a, g, 0))
    print("share grapes", info); np.save(OUT / "share.npy", np.array(info, float)); save("share-full", a)

def rest():
    save("party", full(src("scene-01-party-v2"))); save("order", full(Image.open(WORK / "scene-02-order.png"))); 
    e, sh = full(Image.open(WORK / "scene-03-ending.png")), np.asarray(Image.open(OUT / "share-full.png").convert("RGB"))
    e = fill_floor(e, poly([(200, 1588), (870, 1588), (880, 1868), (190, 1868)]), 9, 150, 60)      # same box in the last two scenes
    b = ((sh[..., 0].astype(int) - sh[..., 2]) > -14).astype("uint8") * 255; b[:1596] = 0; b[1862:] = 0; b[:, :225] = 0; b[:, 760:] = 0; b = solid(biggest(b), 9)
    k = cv2.GaussianBlur(cv2.erode(b, np.ones((3, 3), "uint8")), (0, 0), .8)[..., None] / 255.
    foot = cv2.GaussianBlur(np.roll(b, 12, 0), (0, 0), 3)[..., None] / 255. * .35; e = e * (1 - foot) + np.array([16, 24, 40]) * foot; save("ending", e * (1-k) + sh * k)
    t = np.asarray(src("lettering")).astype(float); alpha = np.clip((t.max(2) - 30) / 120, 0, 1)
    rgb = np.where(alpha[..., None] > .02, np.clip(t / np.maximum(alpha, .35)[..., None], 0, 255), (244, 222, 188))
    L = np.dstack([rgb, alpha * 255]); rows = np.nonzero(alpha.max(1) > .3)[0]; gaps = np.nonzero(np.diff(rows) > 40)[0]
    print("lettering rows", rows[0], rows[gaps], rows[gaps+1], rows[-1]); mid = (rows[gaps[len(gaps)//2]] + rows[gaps[len(gaps)//2]+1]) // 2
    for n, q in (("title", L[:mid]), ("endline", L[mid:])):
        ys, xs = np.nonzero(q[..., 3] > 30); save(n, q[ys.min()-6:ys.max()+7, xs.min()-6:xs.max()+7]); print(n, xs.max()-xs.min(), ys.max()-ys.min())

if __name__ == "__main__":
    for f in (phone, app, pack, spill, flat, bowl, share, rest):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
