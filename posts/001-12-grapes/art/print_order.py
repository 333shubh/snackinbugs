"""Adds the real bag print to the order scene."""
import pathlib
from PIL import Image
from place_print import place
E = pathlib.Path(__file__).resolve().parent.parent / "export"
im = Image.open(E / "source/scene-02-order-blank.png")
im = place(im, Image.open(E / "work/bag-print.png"), [(543, 790), (866, 790), (875, 1259), (534, 1259)])
im.save(E / "work/scene-02-order.png")
