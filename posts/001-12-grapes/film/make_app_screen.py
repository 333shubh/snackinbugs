"""Draws the Blinkit order screen on her phone, laid out like the real app.

Needs export/work/wordmark.svg (from art/make_bag_print.py) and export/source/pack-front.png.
Writes export/work/app-before.png, app-after.png, app-pill.png and app-splash.png.
"""
import subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "export/work"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H = 641, 1292          # the blank screen in scene-app-blank.png at 1080 x 1920
logo = (WORK / "wordmark.svg").as_uri()
pack = (ROOT / "export/source/pack-front.png").as_uri()

CSS = f"""*{{box-sizing:border-box;margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;
font-family:'Segoe UI',sans-serif;color:#1f1f1f}}div,svg,img{{position:absolute}}
.add{{border:3px solid #238441;color:#238441;background:#f6fff8;border-radius:14px;font-weight:700;
display:flex;align-items:center;justify-content:center;letter-spacing:.5px}}
.on{{background:#238441;color:#fff;justify-content:space-around}}
.card{{background:#fff;border-radius:22px}}"""

ROSES = """<svg style="left:30px;top:14px" width="110" height="120" viewBox="0 0 110 120">
<path d="M55 116 34 56M55 116 55 50M55 116 78 56" stroke="#5b4a52" stroke-width="5" fill="none"/>
<circle cx="32" cy="42" r="19" fill="#c0677a"/><circle cx="56" cy="30" r="20" fill="#d98795"/><circle cx="80" cy="44" r="19" fill="#b2566c"/>
<path d="M24 42q8-9 16 0M47 30q9-10 18 0M72 44q8-9 16 0" stroke="#8c3d52" stroke-width="4" fill="none" stroke-linecap="round"/>
<path d="M32 74h46L62 118H48Z" fill="#efe0c8"/></svg>"""
CHOC = """<svg style="left:30px;top:20px" width="110" height="110" viewBox="0 0 110 110">
<g transform="rotate(-9 55 55)"><rect x="22" y="8" width="66" height="94" rx="7" fill="#5b2f2a"/>
<path d="M26 32h58M26 54h58M55 10v46" stroke="#7a463c" stroke-width="4"/><path d="M18 58h74v46H18z" fill="#6d2f49"/><path d="M18 74h74v9H18z" fill="#e7c9a4"/></g></svg>"""
SOCKS = """<svg style="left:26px;top:18px" width="120" height="112" viewBox="0 0 120 112">
<path d="M18 6h30v52l20 20q9 10-1 19t-23 4L22 82q-6-6-5-14Z" fill="#b9637a"/><path d="M18 6h30v13H18z" fill="#d08a9a"/>
<path d="M62 6h30v52l20 20q9 10-1 19t-23 4L66 82q-6-6-5-14Z" fill="#2f4f9e"/><path d="M62 6h30v13H62z" fill="#5674bd"/></svg>"""

def small(x, art, name):
    return f"""<div class=card style="left:{x}px;top:946px;width:176px;height:270px">{art}
<div style="left:14px;top:146px;font-size:21px;font-weight:600;width:150px;line-height:25px">{name}</div>
<div class=add style="left:14px;top:208px;width:148px;height:46px;font-size:21px">ADD</div></div>"""

def screen(added):
    btn = ('<div class="add on" style="left:416px;top:750px;width:170px;height:70px;font-size:32px"><span>&minus;</span><span>1</span><span>+</span></div>'
           if added else '<div class=add style="left:416px;top:750px;width:170px;height:70px;font-size:30px">ADD</div>')
    return f"""<body style="background:#f3f4f8"><div style="left:0;top:0;width:{W}px;height:262px;background:linear-gradient(#F8CB46 62%,#fbe29a)"></div>
<img src="{logo}" style="left:32px;top:40px;height:56px">
<div style="left:33px;top:104px;font-size:26px;font-weight:700;white-space:nowrap">HOME <span style="font-weight:400">- Under the table</span> <span style="font-size:18px">&#9662;</span></div>
<svg style="left:542px;top:48px" width="62" height="62"><circle cx="31" cy="31" r="31" fill="#fff"/><circle cx="31" cy="24" r="9" fill="#231F20"/><path d="M14 49q3-14 17-14t17 14Z" fill="#231F20"/></svg>
<div style="left:28px;top:162px;width:585px;height:74px;background:#fff;border-radius:20px"></div>
<svg style="left:48px;top:180px" width="40" height="40" fill="none" stroke="#231F20" stroke-width="4" stroke-linecap="round"><circle cx="17" cy="17" r="11"/><path d="m26 26 9 9"/></svg>
<div style="left:104px;top:178px;font-size:30px">grapes</div>
<svg style="left:556px;top:178px" width="36" height="44" fill="none" stroke="#231F20" stroke-width="3.5" stroke-linecap="round"><rect x="12" y="3" width="12" height="22" rx="6"/><path d="M6 18q0 14 12 14t12-14M18 32v8"/></svg>
<div class=card style="left:28px;top:284px;width:585px;height:566px"></div>
<div style="left:98px;top:300px;width:445px;height:440px;border-radius:18px;overflow:hidden"><img src="{pack}" style="width:445px;left:0;top:-3px"></div>
<div style="left:54px;top:750px;font-size:33px;font-weight:700;white-space:nowrap">Goodluck Grapes</div>
<div style="left:54px;top:796px;font-size:23px;color:#5c5c66;white-space:nowrap">12 grapes and a few extra</div>{btn}
<div style="left:32px;top:878px;font-size:29px;font-weight:700;white-space:nowrap">You might also need</div>
{small(28, ROSES, "Roses")}{small(232, CHOC, "Chocolate")}{small(437, SOCKS, "Socks, 1 pair")}</body>"""

PILL = f"""<body style="background:transparent"><div style="left:140px;top:1146px;width:362px;height:104px;border-radius:52px;background:#238441"></div>
<div style="left:154px;top:1158px;width:80px;height:80px;border-radius:40px;overflow:hidden;border:4px solid #fff"><img src="{pack}" style="width:112px;left:-20px;top:-34px"></div>
<div style="left:254px;top:1156px;color:#fff;font-size:31px;font-weight:700;white-space:nowrap">View cart</div><div style="left:254px;top:1197px;color:#fff;font-size:24px">1 item</div>
<svg style="left:430px;top:1170px" width="56" height="56"><circle cx="28" cy="28" r="28" fill="#1a6a33"/><path d="m23 16 12 12-12 12" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></body>"""
SPLASH = f'<body style="background:#F8CB46"><img src="{logo}" style="left:85px;top:570px;width:470px"></body>'

for name, body in dict(before=screen(0), after=screen(1), pill=PILL, splash=SPLASH).items():
    page = WORK / f"app-{name}.html"
    page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}", encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
        "--force-device-scale-factor=2", "--default-background-color=00000000", f"--window-size={W},{H}",
        f"--screenshot={WORK / f'app-{name}.png'}", page.as_uri()], check=True, capture_output=True)
    page.unlink()
