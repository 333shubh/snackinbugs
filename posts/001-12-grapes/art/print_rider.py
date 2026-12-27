"""Adds the real bag print and the uniform logo to the painted rider."""
import pathlib
from PIL import Image
from place_print import place
E = pathlib.Path(__file__).resolve().parent.parent / "export"
im = Image.open(E / "source/rider-blank.png")
bag, word = Image.open(E / "work/bag-print.png"), Image.open(E / "work/wordmark.png")
im = place(im, bag, [(104, 319), (454, 318), (461, 808), (92, 808)])
up = word.rotate(90, expand=True)                 # runs up the chest, like the real top
im = place(im, up, [(490, 470), (563, 470), (563, 749), (490, 749)])
im.save(E / "work/rider-printed.png"); print(im.size)
