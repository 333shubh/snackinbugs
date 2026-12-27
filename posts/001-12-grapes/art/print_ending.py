"""Prints the grape pack front onto the blank box in the ending."""
import pathlib
from PIL import Image
from place_print import as_ink, place
E = pathlib.Path(__file__).resolve().parent.parent / "export"
art = as_ink(Image.open(E / "source/pack-front.png"))
im = Image.open(E / "source/scene-03-ending-blank.png")
# top face of the box; the print sits inside a small margin like the real sleeve
TL, TR, BR, BL = (244, 1400), (587, 1399), (611, 1541), (197, 1541)
mix = lambda p, q, t: (p[0] + (q[0]-p[0])*t, p[1] + (q[1]-p[1])*t)
def pt(u, v): return mix(mix(TL, TR, u), mix(BL, BR, u), v)
im = place(im, art, [pt(.05, .03), pt(.95, .03), pt(.95, .97), pt(.05, .97)], strength=1, grain=.4)
im.save(E / "work/scene-03-ending.png")
