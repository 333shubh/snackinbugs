"""Makes the whole soundtrack from scratch: a small swing trio and the sound effects. No samples, so nothing to license.

Writes export/work/sound.wav. Times match the shots in render.py (120 bpm, so one beat is half a second).
"""
import pathlib, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR, LEN = 48000, 21.5; N = int(SR * LEN); R = np.random.default_rng(12)
OUT = pathlib.Path(__file__).resolve().parent.parent / "export/work"; OUT.mkdir(parents=True, exist_ok=True)
dry, wet = np.zeros((N + SR * 4, 2)), np.zeros((N + SR * 4, 2))
def T(d): return np.arange(int(SR * d)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def band(x, lo=None, hi=None, o=2):
    kind, f = ("band", [lo, hi]) if lo and hi else ("high", lo) if lo else ("low", hi); return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def put(x, t, g=1., pan=0., send=.2):
    a = max(0, int(t * SR)); lr = np.c_[x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)] * g * 1.41
    dry[a:a+len(x)] += lr; wet[a:a+len(x)] += lr * send
def edge(x, a=.002, r=.01):
    n, m = int(a * SR), int(r * SR); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x

# ---------- the trio
def bass(m, d=.5):
    t = T(d + .12); f = hz(m); x = sum(a * np.sin(2*np.pi*f*k*t + .3*k) * np.exp(-t * (2.6 + 2.2 * k)) for k, a in ((1, 1), (2, .55), (3, .28), (4, .14), (5, .07)))
    thump = band(R.normal(0, 1, len(t)), 90, 900) * np.exp(-t * 90) * .5; return edge((x + thump) * np.minimum(1, np.exp(-(t - d) * 40)), .004, .02)
def vibes(m, d=1.6, soft=1.):
    t = T(d); f = hz(m); x = np.sin(2*np.pi*f*t) * np.exp(-t*2.2) + .28*soft*np.sin(2*np.pi*f*4*t) * np.exp(-t*7) + .09*soft*np.sin(2*np.pi*f*10*t) * np.exp(-t*22)
    return edge(x * (1 + .13 * np.sin(2*np.pi*5.2*t)), .002, .08)
def piano(m, d=1.2, v=.7):
    t = T(d); f = hz(m); x = np.zeros_like(t)
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < 9000: x += (np.sin(2*np.pi*fk*t) + .6*np.sin(2*np.pi*fk*1.0011*t)) * v ** (k * .9) / k * np.exp(-t * (1.6 + .75 * k))
    return edge(x + band(R.normal(0, 1, len(t)), 400, 3000) * np.exp(-t * 120) * .06, .003, .12)
def ride(d=.35, g=1.):
    t = T(d); x = sum(np.sin(2*np.pi*f*t + R.uniform(0, 6)) for f in (3170, 4210, 5330, 6470, 7790, 9230)) / 6 + R.normal(0, .5, len(t)); return edge(band(x, 3500, 12000) * np.exp(-t * 13) * g)
def brush(d=.2, g=1.):
    t = T(d); return edge(band(R.normal(0, 1, len(t)), 900, 6500) * np.sin(np.pi * np.minimum(1, t / d)) ** .7 * np.exp(-t * 7) * g, .01, .04)
B = .5; SW = B * 2 / 3
def groove(t0, beats, walk, chords, tune, lite=False):
    for i in range(beats):
        t = t0 + i * B; put(bass(walk[i % len(walk)]), t + R.normal(0, .003), .36, 0, .06); put(ride(g=.8 if i % 2 else 1), t, .05, .35, .15)
        if i % 2: put(ride(.2, .7), t + SW, .045, .35, .15); put(brush(.17), t, .13, -.2, .15)
        put(brush(.42, .5), t, .05, -.3, .1)
    for t, ms, d in chords:
        for j, m in enumerate(ms): put(piano(m, d), t0 + t + j * .006, .075, -.25 + .1 * j, .25)
    for t, m, g in tune: put(vibes(m), t0 + t, .13 * g, .2, .35)
# party to pack: 9.5 seconds, F major
walk = [41, 45, 48, 50, 43, 46, 48, 40, 41, 45, 48, 45, 46, 47, 48, 40, 41, 45, 43]
comp = [(SW, (57, 60, 62, 67), .3), (1.5, (57, 60, 62, 67), .45), (2 + SW, (58, 62, 65, 69), .3), (3 + SW, (58, 62, 64, 69), .35), (4 + B, (57, 60, 62, 67), .3), (5 + SW, (57, 60, 62, 67), .3),
        (6 + SW, (58, 62, 65, 69), .35), (7.5, (58, 62, 64, 69), .4), (8 + SW, (57, 60, 62, 67), .4), (9, (58, 62, 64, 69), .4)]
tune = [(0, 72, 1), (SW, 69, .7), (B, 72, .9), (1, 74, 1), (1 + SW, 72, .7), (2, 70, .9), (2.5, 74, .9), (2.5 + SW, 77, .8), (3, 76, 1), (3.5, 72, .8),
        (5, 69, .8), (5 + SW, 72, .8), (5.5, 77, 1), (6, 79, 1), (6 + SW, 77, .8), (6.5, 74, .9), (7, 70, .8), (7.5, 72, 1), (7.5 + SW, 74, .8), (8, 77, 1), (8.5, 81, 1.1), (9, 79, .8)]
groove(0, 19, walk, comp, tune)
# the spill: notes tumble down like the grapes, then the heel stops the band
for i, m in enumerate((84, 82, 81, 79, 77, 76, 74, 72, 70, 69, 67, 65)): put(vibes(m, .5), 9.5 + i * .1, .1 + .003 * i, -.4 + .07 * i, .3)
for i, m in enumerate((53, 50, 46)): put(bass(m - 0, .3), 9.5 + i * .4, .3, 0, .06)
# the stare: one lonely, slightly rude bass
put(bass(41, .7), 12.0, .36, 0, .15); put(bass(40, .9), 13.0, .34, 0, .15)
# the last grape: a held breath
t = T(1.0); put(edge(sum(np.sin(2*np.pi*hz(m)*t*(1 + .0008*np.sin(2*np.pi*6*t))) for m in (77, 78)) * (t / 1.0) ** 1.5 * (.6 + .4*np.sin(2*np.pi*11*t)), .2, .012), 13.5, .035, 0, .3)
# love: the trio comes back, softer and slower to answer
groove(15.5, 8, [41, 45, 48, 45, 43, 46, 48, 40], [(0, (57, 60, 64, 67), .9), (1 + SW, (57, 60, 62, 67), .4), (2, (58, 62, 65, 69), .9), (3 + SW, (58, 62, 64, 69), .4)],
       [(0, 69, 1), (.5, 72, .9), (2, 74, 1), (2.5, 77, 1), (2.5 + SW, 76, .8), (3, 72, .9), (3.5, 74, .7), (3.5 + SW, 76, .8)])
for j, m in enumerate((41, 53, 57, 60, 62, 67, 69)): put(piano(m, 2.0, .72), 19.5 + j * .035, .085, -.3 + .1 * j, .35)
put(bass(41, 1.6), 19.5, .4, 0, .1)
for j, m in enumerate((77, 81, 84, 89)): put(vibes(m, 1.9), 19.5 + j * SW / 2, .12, .2, .5)
for j, f in enumerate((2093, 2637, 3520)): t = T(1.5); put(edge(np.sin(2*np.pi*f*t) * np.exp(-t*3.2) + .4*np.sin(2*np.pi*f*2.76*t) * np.exp(-t*7), .002, .1), 20.0 + j * .02, .035, .3, .6)

# ---------- effects
def noise(d, lo, hi, shape): t = T(d); return edge(band(R.normal(0, 1, len(t)), lo, hi) * shape(t / d), .003, .01)
def knock(f, d=.12, k=45, body=.6): t = T(d); return edge(np.sin(2*np.pi*f*t) * np.exp(-t*k) + body*np.sin(2*np.pi*f*2.71*t) * np.exp(-t*k*1.8) + band(R.normal(0, 1, len(t)), 800, 6000) * np.exp(-t*300) * .5, .0008, .01)
def blip(f0, f1, d=.09, k=26): t = T(d); return edge(np.sin(2*np.pi*(f0*t + (f1-f0)*t*t/(2*d))) * np.exp(-t*k), .002, .01)
def whoosh(d, lo=300, hi=2500): return noise(d, lo, hi, lambda u: np.sin(np.pi*u) ** 2)
def rustle(d, grains=26):
    x = np.zeros(int(SR * (d + .1)))
    for _ in range(grains):
        g = noise(R.uniform(.015, .06), R.uniform(1200, 2600), R.uniform(5200, 10500), lambda u: (1 - u) ** 2); a = int(R.uniform(0, d) * SR); x[a:a+len(g)] += g * R.uniform(.25, 1)
    return x
for f, g in ((3140, 1), (4730, .6), (7350, .3)): t = T(.9); put(edge(np.sin(2*np.pi*f*t) * np.exp(-t*7), .001, .05), .12, .035 * g, .5, .5)        # glasses
for a in (.25, .75, 1.25):
    for k in range(3): put(knock(520 + 60 * k, .06, 80), a + .06 + k * .11, .07, -.2, .2)                                                       # empty bowl
put(knock(1650, .05, 110), .92, .10, -.2, .2)                                                                                                       # one bare stem
put(blip(900, 1300, .05, 60), 3.2, .10, -.2, .1); put(whoosh(.45), 3.55, .10, 0, .2)
put(blip(820, 1250, .07, 45), 4.75, .22, .1, .12); put(knock(300, .05, 90), 4.75, .12, .1, .1)                                                     # ADD
put(blip(880, 880, .16, 18), 5.0, .09, 0, .3); put(blip(1318, 1318, .3, 11), 5.09, .09, 0, .3)                                                      # view cart
put(whoosh(.4, 200, 1800), 5.92, .24, .2, .2); put(rustle(.45, 24), 6.05, .13, .3, .12); put(whoosh(.3, 250, 1500), 7.45, .12, 0, .1); put(rustle(.6, 40), 7.5, .17, 0, .12)
put(whoosh(.35, 700, 4000), 9.2, .1, .2, .2); put(knock(260, .1, 50), 9.5, .22, -.4, .15)                                                           # the slip
for g in range(7):                                                                                                                                  # grapes: soft, quickening then slowing ticks
    t0 = 9.5 + .085 * g; gap = .055
    while t0 < 10.72 + .04 * g: put(knock(R.uniform(700, 1150), .045, 95, .4), t0, .05 * R.uniform(.6, 1), -.5 + .17 * g, .15); t0 += gap; gap *= 1.17
put(knock(170, .14, 38), 10.75, .35, .1, .12); t = T(.24); put(edge(band(R.normal(0, 1, len(t)), 350, 2200) * np.exp(-t*13) * (.55 + .45*np.sin(2*np.pi*(34*t - 50*t*t))), .003, .03), 10.75, .5, .1, .1)   # squish
t = T(1.1); skid = np.sin(2*np.pi*np.cumsum(620 - 260 * (t / 1.1) + 25*np.sin(2*np.pi*31*t)) / SR) * .5 + band(R.normal(0, 1, len(t)), 900, 3200) * .7
put(edge(skid * np.sin(np.pi * np.minimum(1, t / 1.1)) ** .6 * (1 - t / 1.1) ** .7, .03, .05), 10.95, .11, .4, .15)                                # skrrt
put(knock(1050, .07, 70), 12.46, .13, -.05, .25); put(knock(840, .07, 70), 12.64, .11, .05, .25); put(knock(1300, .06, 80), 12.94, .10, -.1, .25)   # blink, eyebrow
put(whoosh(.34, 250, 1700), 13.55, .1, -.1, .2); put(whoosh(.36, 300, 2600), 14.08, .26, .4, .15)
put(knock(392, .4, 15, .45), 14.5, .62, 0, .45); put(knock(118, .2, 26, .3), 14.5, .4, 0, .15)                                                      # tok
put(knock(230, .07, 60), 15.04, .09, .5, .2)
for k, (d, m) in enumerate(((16.52, 65), (16.73, 69), (16.94, 72))): put(blip(hz(m) * .8, hz(m) * 1.25, .13, 20), d, .24, .1, .3); put(knock(680 + 70 * k, .08, 55), d, .15, .1, .25)
put(noise(.07, 1400, 5200, lambda u: (1 - u) ** 2), 18.5, .13, .1, .1); put(noise(.05, 1800, 6000, lambda u: (1 - u) ** 2), 18.62, .08, .1, .1)      # the first bite

# ---------- a small warm room, then the mix
t = T(1.3); ir = np.c_[tuple(band(R.normal(0, 1, len(t)), 250, 5200) * np.exp(-t * 4.8) for _ in range(2))]; ir /= np.sqrt((ir ** 2).sum(0))
mix = dry + np.c_[tuple(fftconvolve(wet[:, c], ir[:, c])[:len(dry)] for c in range(2))] * .9; mix = mix[:N]
mix = np.c_[tuple(band(mix[:, c], 35) for c in range(2))]; mix = np.tanh(mix / np.abs(mix).max() * 1.5) / np.tanh(1.5) * .84
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
with wave.open(str(OUT / "sound.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
r = lambda a, b: 20 * np.log10(np.sqrt((mix[int(a*SR):int(b*SR)] ** 2).mean()) + 1e-9)
for n, a, b in (("party", 0, 3), ("app", 4, 6), ("spill", 9.5, 10.7), ("squish", 10.75, 10.9), ("stare", 11.6, 13.4), ("before tok", 13.6, 14.4), ("tok", 14.5, 14.6), ("after tok", 14.9, 15.4), ("love", 15.5, 18), ("end", 19.5, 21)): print(f"{n:11s}{r(a, b):6.1f} dB")
