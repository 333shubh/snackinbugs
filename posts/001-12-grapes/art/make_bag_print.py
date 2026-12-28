"""Builds the print for the Blinkit bag: the official logo plus a strip of grocery doodles.

The logo comes straight from the official SVG, which is not in the repo.
Get it from https://blinkit.com/press and put it in ../export/source/.
Usage: python make_bag_print.py    ->  ../export/work/bag-print.svg and wordmark.svg
Then save both as PNGs with a clear background (1200 x 1600 and 1185 x 310), same names,
and run print_rider.py, print_order.py and print_ending.py.
"""
import pathlib, re

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "export" / "work"
LOGO = HERE.parent / "export" / "source" / "Blinkit-Logo-White.svg"

# Small line drawings, each in a 100 x 100 box, drawn for this project.
D = {
 "cherries": '<circle cx="30" cy="70" r="17"/><circle cx="68" cy="76" r="17"/><path d="M32 53C38 34 50 22 66 14M66 59C66 40 66 26 66 14M66 14c12-6 22 0 24 8-10 4-20 0-24-8"/>',
 "spoon": '<ellipse cx="32" cy="28" rx="14" ry="19" transform="rotate(-35 32 28)"/><path d="M43 43L82 90"/>',
 "donut": '<circle cx="50" cy="50" r="33"/><circle cx="50" cy="50" r="11"/><path d="M30 34l5 5M52 24l0 7M70 36l-6 4M27 56l7-1M72 60l-6-3M52 74l1-6"/>',
 "pumpkin": '<path d="M50 28C24 16 6 36 8 58c2 24 22 34 42 28 20 6 40-4 42-28C94 36 76 16 50 28z"/><path d="M50 28c-14 16-14 42 0 58M50 28c14 16 14 42 0 58M50 28c-2-8 2-14 9-17"/>',
 "carrot": '<path d="M36 32c10-8 24 0 24 12L22 90z"/><path d="M50 33c0-10 2-18 10-24M54 36c8-8 18-10 28-8M34 52l10 5M28 68l9 4"/>',
 "cabbage": '<path d="M50 14C24 12 8 34 12 58c4 20 20 30 38 28 20 2 36-8 38-30 2-24-14-42-38-42z"/><path d="M50 86V38M50 60C40 52 32 50 22 50M50 60c10-8 18-10 28-10M50 44c-6-8-12-10-20-10M50 44c6-8 12-10 20-10"/>',
 "fork": '<path d="M36 10v24c0 16 28 16 28 0V10M50 10v82"/>',
 "bottle": '<path d="M42 8h16v14c0 8 12 10 12 24v44H30V46c0-14 12-16 12-24zM30 54h40M30 74h40M42 16h16"/>',
 "popcorn": '<path d="M24 42l8 48h36l8-48zM40 42l3 48M60 42l-3 48"/><path d="M24 42c-8-12 4-20 12-14 2-14 22-14 26-2 12-6 22 6 14 16"/>',
 "broccoli": '<path d="M24 52C8 48 12 28 28 30c2-18 28-20 34-6 18-6 28 14 16 26-6 6-14 4-14 4L58 88H42L36 54s-6 2-12-2z"/><path d="M50 56v14"/>',
 "sweet": '<ellipse cx="50" cy="50" rx="20" ry="15"/><path d="M31 46L12 34l3 16-5 14 21-8M69 46l19-12-3 16 5 14-21-8M44 37l-4 26M57 36l-4 28"/>',
 "tomato": '<circle cx="50" cy="56" r="32"/><path d="M50 32l-14-8M50 32l14-8M50 32l-4 14M50 32l8 12M50 32V14"/>',
 "sauce": '<path d="M44 8h12l3 18c10 4 13 10 13 18v46H28V44c0-8 3-14 13-18zM28 52h44v22H28z"/>',
 "jar": '<path d="M30 14h40v12H30zM28 26h44c6 6 6 10 6 16v40c0 6-4 8-8 8H30c-4 0-8-2-8-8V42c0-6 0-10 6-16zM22 50h56M22 72h56"/>',
 "mug": '<path d="M20 26h48v52c0 6-4 10-10 10H30c-6 0-10-4-10-10zM68 38c20-4 20 32 0 28"/><path d="M36 18c-4-6 4-8 0-14M52 18c-4-6 4-8 0-14"/>',
 "chilli": '<path d="M28 24c16-6 26 4 28 16 4 24 16 36 34 42-30 10-58-6-62-58z"/><path d="M36 22c0-8-6-12-14-12"/>',
 "aubergine": '<path d="M66 22C48 24 48 42 34 52 14 66 14 92 40 90c32-2 50-34 44-56-2-8-8-12-18-12z"/><path d="M58 24c6 10 16 14 26 12M72 22c0-6 4-10 10-12"/>',
 "avocado": '<path d="M50 8C34 8 34 34 24 48 10 72 28 92 50 92s40-20 26-44C66 34 66 8 50 8z"/><circle cx="50" cy="64" r="14"/>',
 "onion": '<path d="M46 90C30 88 32 70 44 64L30 10M50 64L50 8M56 64L74 12M56 64c12 6 12 24-4 26zM44 64h12"/>',
 "milk": '<path d="M28 36l10-20h26l10 20v54H28zM28 36h46M38 16V8h26v8"/><path d="M40 54h22v18H40z"/>',
 "cone": '<path d="M30 46h40L50 94z"/><path d="M30 46c-10-6-4-18 4-16 0-20 32-20 32 0 8-2 14 10 4 16M40 46l16 30M60 46L44 76"/>',
 "egg": '<path d="M50 14C32 14 20 42 20 60c0 18 14 28 30 28s30-10 30-28c0-18-12-46-30-46z"/><path d="M36 50c2-10 6-16 12-20"/>',
}
ROWS = [
 ["cherries","spoon","donut","pumpkin","carrot","cabbage","fork","bottle","popcorn","broccoli","sweet"],
 ["tomato","sauce","jar","mug","chilli","milk","aubergine","onion","avocado","cone","egg"],
]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    logo = LOGO.read_text(encoding="utf-8")
    paths = re.findall(r"<path [^>]*/>", logo)
    assert len(paths) == 10, f"unexpected logo file: {len(paths)} paths"
    # last path is the tagline "India's Last Minute App"; the official box is x 32-269, y 104-196
    full, word = "".join(paths), "".join(paths[:-1])

    W, H = 1200, 1600                      # same 3:4 front as the real bag
    lw = W * .55; k = lw / 237             # logo is a little over half the width
    lx, ly = (W - lw) / 2, H * .465
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    out.append(f'<g transform="translate({lx - 32*k:.1f} {ly - 104*k:.1f}) scale({k:.4f})">{full}</g>')
    out.append('<g fill="none" stroke="#2b2422" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round">')
    top, size, step = H * .822, 108, (W - 40) / 11
    for r, row in enumerate(ROWS):
        for i, name in enumerate(row):
            x = 20 + i * step + (step - size) / 2 + (0 if r == 0 else -4)
            y = top + r * 128 + (5 if (i + r) % 2 else -5)
            turn = ((i * 37 + r * 53) % 17) - 8
            out.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({size/100}) rotate({turn} 50 50)">{D[name]}</g>')
    out.append("</g></svg>")
    (OUT / "bag-print.svg").write_text("".join(out), encoding="utf-8")
    (OUT / "wordmark.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1185" height="310" viewBox="32 104 237 62">{word}</svg>', encoding="utf-8")
    print("wrote", OUT / "bag-print.svg", "and wordmark.svg")

if __name__ == "__main__":
    main()
