#!/usr/bin/env python3
"""Start, check, log and review snackinbugs posts. Needs only Python.

  python tools/post.py new <series> "<title>" [--brand X] [--format reel] [--when "2027-01-12 18:30"]
  python tools/post.py check <id | all>
  python tools/post.py log <id> --reach N [--views N --likes N --comments N --saves N --sends N --follows N --watch SEC --length SEC]
  python tools/post.py report
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from statistics import median
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
RESULTS = ROOT / "data" / "results.csv"
LIB = json.loads((ROOT / "library" / "search.json").read_text(encoding="utf-8"))

FORMATS = ["reel", "carousel", "poster", "sheet"]
COUNTS = ["reach", "views", "likes", "comments", "saves", "sends", "follows"]
FIELDS = ["id", "title", "series", "format", "when", *COUNTS, "watch", "length"]
VISIBLE = 125       # roughly what the feed shows before "more"
MAX_CAPTION = 2200
MAX_TAGS = 5
ENOUGH = 5          # posts per group before a comparison means anything
MIN_REFERENCES = 5

TAG = re.compile(r"(?<!\w)#\w+")
BLOCK = re.compile(r"\[([^\]]*)\]\s*$")
ASKS = {
    "send": r"\bsend (?:this|it)\b",
    "save": r"\bsave (?:this|it)\b",
    "comment": r"\bcomment\b|\btell me\b|\bwhich one\b|\bwhat should i\b",
    "follow": r"\bfollow (?:me|for|along)\b",
}

RESEARCH = """# Research: {id} {title}

Do this before the brief. The idea in the title is a starting point, not a decision. See RESEARCH.md.

## What we're looking for

TODO

## References

| Link | What makes it good | What we take from it |
|---|---|---|
| TODO | | |

## What everyone already does, so we won't

TODO

## How similar posts are framed on Instagram

TODO: first line, format, length, and which ones did well for the account's size

## What's happening around this right now

TODO

## Ideas from ChatGPT (optional)

Kept, changed, or rejected, and why. Prompts are in library/chatgpt-prompts.md.

## Where this leads

TODO: two or three directions, and the one we chose
"""

BRIEF = """# {id} {title}

**Series:** {series} | **Brand:** {brand} | **Format:** {format}

## The idea

- **The obvious way to show this:** TODO
- **Our way:** TODO
- **Who would someone send this to, and why:** TODO
- **Why now:** TODO (season, trend, event, or "timeless")

## The look

- **Style, and the reason for it:** TODO
- **Three or four real references, and what makes each good:** TODO
- **Palette, line, texture:** TODO
- **Where the character hides:** TODO

## The piece

- **First two seconds:** TODO
- **What happens:** TODO
- **Last frame:** TODO
- **Sound:** TODO

## Made from this idea

- [ ] Main post
- [ ] Carousel
- [ ] Making-of or split screen
- [ ] Stories
"""


def die(message):
    sys.exit(f"Error: {message}")


def post_dirs():
    return sorted(p for p in POSTS.glob("[0-9][0-9][0-9]-*") if (p / "post.json").exists())


def find(post_id):
    post_id = post_id.zfill(3)
    for path in post_dirs():
        if path.name.startswith(post_id + "-"):
            return path
    die(f"no post {post_id}")


def site(url):
    """instagram.com, in.pinterest.com and pin.it links -> "instagram", "pinterest", "pinterest"."""
    host = urlparse(url).netloc.lower().removeprefix("www.")
    if host == "pin.it" or "pinterest." in host:
        return "pinterest"
    return "instagram" if host.endswith("instagram.com") else host


def load(path):
    return json.loads((path / "post.json").read_text(encoding="utf-8"))


def parse_when(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return None


def new(args):
    series = LIB["series"][args.series]
    if args.when and not parse_when(args.when):
        die('--when must look like "2027-01-12 18:30"')
    existing = post_dirs()
    number = max((int(p.name[:3]) for p in existing), default=0) + 1
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")
    post = {
        "id": f"{number:03d}",
        "title": args.title,
        "series": args.series,
        "episode": sum(load(p)["series"] == args.series for p in existing) + 1,
        "brand": args.brand,
        "format": args.format or series["default_format"],
        "when": args.when,
        "main_search": series["keywords"][0],
        "cover_text": "TODO",
        "alt_text": "TODO",
    }
    path = POSTS / f"{post['id']}-{slug}"
    path.mkdir(parents=True)
    (path / "post.json").write_text(json.dumps(post, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (path / "research.md").write_text(RESEARCH.format(**post), encoding="utf-8")
    (path / "brief.md").write_text(
        BRIEF.format(**{**post, "series": f"{series['name']} {post['episode']}", "brand": args.brand or "none"}),
        encoding="utf-8")
    credit = f"concept + {series['role']} by me" + (", unofficial concept" if args.brand else "")
    (path / "caption.txt").write_text(
        f"TODO hook, under {VISIBLE} characters\n\nTODO the idea, using \"{post['main_search']}\" in a normal sentence\n\n"
        f"{credit}\n\nsend this to someone who TODO\n\n{' '.join(series['hashtags'])}\n\n"
        f"[{', '.join(series['keywords'])}]\n", encoding="utf-8")
    print(f"Started {path.relative_to(ROOT).as_posix()}. Research comes first: fill in research.md")


def check_post(path):
    """Return (problems, notes). Problems block posting, notes are judgement calls."""
    post = load(path)
    caption = (path / "caption.txt").read_text(encoding="utf-8").strip()
    research = (path / "research.md").read_text(encoding="utf-8")
    problems, notes = [], []

    links = set(re.findall(r"https?://[^\s|)>\]]+", research))
    sites = {site(link) for link in links}
    if len(links) < MIN_REFERENCES:
        problems.append(f"{len(links)} references in research.md, collect at least {MIN_REFERENCES}")
    missing = [name for name in ("instagram", "pinterest") if name not in sites]
    if not sites - {"instagram", "pinterest"}:
        missing.append("one other site")
    if missing:
        problems.append(f"no references yet from: {', '.join(missing)}")

    for name, text in [("research", research), ("caption", caption), ("brief", (path / "brief.md").read_text(encoding="utf-8")),
                       ("cover_text", post["cover_text"]), ("alt_text", post["alt_text"])]:
        if not text.strip() or "TODO" in text:
            problems.append(f"{name} isn't finished")

    first = caption.split("\n")[0].strip()
    if len(first) > VISIBLE:
        problems.append(f"first line is {len(first)} characters, keep it under {VISIBLE}")
    if first[:1] in ("#", "@", "["):
        problems.append("first line opens on a tag, not a hook")
    if len(caption) > MAX_CAPTION:
        problems.append(f"caption is {len(caption)} characters, the limit is {MAX_CAPTION}")

    tags = TAG.findall(caption)
    if len(tags) > MAX_TAGS:
        problems.append(f"{len(tags)} hashtags, Instagram allows {MAX_TAGS}")
    elif len(tags) < 3:
        notes.append(f"only {len(tags)} hashtags, 3 to 5 is the plan")
    for tag in tags:
        if tag.lower() in LIB["banned_hashtags"]:
            problems.append(f"{tag} describes nothing, swap it")

    block = BLOCK.search(caption)
    prose = TAG.sub("", caption[:block.start()] if block else caption)
    if not block:
        problems.append("no [keywords] block at the end")
    else:
        words = [w.strip() for w in block.group(1).split(",") if w.strip()]
        if not 5 <= len(words) <= 10:
            notes.append(f"{len(words)} keywords in the block, aim for 5 to 10")
        long = [w for w in words if len(w.split()) > 3]
        if long:
            notes.append(f"long search phrases rarely match: {', '.join(long)}")
        if len({w.lower() for w in words}) < len(words):
            problems.append("a keyword is repeated in the block")
    if post["main_search"].lower() not in prose.lower():
        problems.append(f"\"{post['main_search']}\" should appear in a normal sentence, not only in the block")

    asks = [name for name, pattern in ASKS.items() if re.search(pattern, prose, re.I)]
    if len(asks) != 1:
        problems.append("no ask, choose one" if not asks else f"{len(asks)} asks ({', '.join(asks)}), keep one")
    if re.search(r"https?://|www\.", caption):
        problems.append("links don't work in captions, use the bio")
    if post["brand"] and "unofficial concept" not in prose.lower():
        problems.append("brand work must say \"unofficial concept\"")

    when = parse_when(post["when"])
    if not when:
        problems.append("no posting time set")
    elif when.strftime("%H:%M") not in LIB["slots_ist"]:
        notes.append(f"{when:%H:%M} is outside our test slots, fine if it's timely")
    return problems, notes


def check(args):
    paths = post_dirs() if args.id == "all" else [find(args.id)]
    failed = False
    for path in paths:
        problems, notes = check_post(path)
        failed |= bool(problems)
        print(f"{'FIX  ' if problems else 'READY'} {path.name}")
        for text in problems:
            print(f"      fix:  {text}")
        for text in notes:
            print(f"      note: {text}")
    sys.exit(1 if failed else 0)


def read_results():
    if not RESULTS.exists():
        return []
    with RESULTS.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def log(args):
    if args.reach < 1:
        die("reach must be at least 1")
    post = load(find(args.id))
    row = {field: post.get(field) or "" for field in FIELDS[:5]}
    for field in FIELDS[5:]:
        value = getattr(args, field)
        row[field] = "" if value is None else value
    rows = [r for r in read_results() if r["id"] != post["id"]] + [row]
    RESULTS.parent.mkdir(exist_ok=True)
    with RESULTS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: r["id"]))
    print(f"Logged {post['id']} {post['title']}")


def rate(row, field):
    return 100 * float(row[field]) / float(row["reach"]) if row[field] != "" else None


def middle(values, suffix="%"):
    values = [v for v in values if v is not None]
    return f"{median(values):.1f}{suffix}" if values else "-"


def held(row):
    return 100 * float(row["watch"]) / float(row["length"]) if row["watch"] and row["length"] else None


def report(_args):
    rows = read_results()
    if not rows:
        print("Nothing logged yet.")
        return
    names = {key: value["name"] for key, value in LIB["series"].items()}
    groups = {
        "SERIES": lambda r: names[r["series"]],
        "FORMAT": lambda r: r["format"],
        "SLOT (India)": lambda r: r["when"][11:] or "unknown",
        "DAY": lambda r: parse_when(r["when"]).strftime("%A") if r["when"] else "unknown",
    }
    print(f"{len(rows)} posts. Typical (median) result per group, as a share of reach.")
    for title, key in groups.items():
        print(f"\n{title:<16}{'posts':>6}{'reach':>9}{'sends':>8}{'saves':>8}{'likes':>8}{'follows':>9}{'watched':>9}")
        buckets = {}
        for row in rows:
            buckets.setdefault(key(row), []).append(row)
        for name, items in sorted(buckets.items(), key=lambda kv: -median(float(r["reach"]) for r in kv[1])):
            print(f"{name:<16}{len(items):>6}{median(float(r['reach']) for r in items):>9.0f}"
                  + "".join(f"{middle([rate(r, f) for r in items]):>{w}}"
                            for f, w in [("sends", 8), ("saves", 8), ("likes", 8), ("follows", 9)])
                  + f"{middle([held(r) for r in items]):>9}"
                  + ("" if len(items) >= ENOUGH else "   too few to judge"))


def main():
    parser = argparse.ArgumentParser(description="snackinbugs post system")
    commands = parser.add_subparsers(required=True)

    p = commands.add_parser("new", help="start a post")
    p.add_argument("series", choices=LIB["series"])
    p.add_argument("title")
    p.add_argument("--brand", default="")
    p.add_argument("--format", choices=FORMATS)
    p.add_argument("--when", default="", help='India time, "2027-01-12 18:30"')
    p.set_defaults(run=new)

    p = commands.add_parser("check", help="check a post before publishing")
    p.add_argument("id")
    p.set_defaults(run=check)

    p = commands.add_parser("log", help="save results")
    p.add_argument("id")
    p.add_argument("--reach", type=int, required=True)
    for field in COUNTS[1:]:
        p.add_argument(f"--{field}", type=int)
    p.add_argument("--watch", type=float, help="average watch time in seconds")
    p.add_argument("--length", type=float, help="reel length in seconds")
    p.set_defaults(run=log)

    p = commands.add_parser("report", help="see what is working")
    p.set_defaults(run=report)

    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
