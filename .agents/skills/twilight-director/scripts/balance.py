#!/usr/bin/env python3
"""Measures how color is shared out on whole screens, from their screenshots.

    balance.py --flavor dusk before.png after.png ...

Everything that is not a surface or a background state is a mark: text, icons,
lines, fills. Each pixel of a mark is read as a blend of the background and one
token, so the soft edges of letters count for the token they come from; a bright
terminal color counts as its color. The
table gives each token's share of all the marks.

It reports and does not judge: there is no right figure. Compare a screen with
another one, or with itself before a change. Screenshots must be PNG, and a
photo or a wallpaper in them lands in "other".
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

PALETTE = Path(__file__).resolve().parents[4] / "palette" / "twilight.json"
SURFACES = ("shell", "rail", "canvas", "raised", "edge")
NEUTRALS = ("control", "faint", "subtle", "body", "ink")
SAME = 0.012   # OKLab distance under which a pixel is the surface itself: under half of Shell to Rail
NEAR = 0.015    # a pixel this close to the neutral line is neutral: gray letter edges pass near Ember's line
FIT = 0.045    # OKLab distance from the blend line above which a pixel belongs to no token


def lab(rgb):
    r, g, b = ((c / 255 / 12.92) if c <= 10 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s)


def hexlab(value):
    return lab(tuple(int(value[i:i + 2], 16) for i in (1, 3, 5)))


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def measure(path, flavor):
    grounds = [hexlab(flavor["neutrals"][n]) for n in SURFACES]
    grounds += [hexlab(v) for v in flavor["states"].values()]
    tokens = [("neutral", hexlab(flavor["neutrals"][n])) for n in NEUTRALS]
    tokens += [(n, hexlab(v)) for n, v in flavor["colors"].items()]
    hues = ("coral", "grove", "gold", "sky", "orchid", "sea-salt")
    tokens += [(n, hexlab(v)) for n, v in zip(hues, flavor["ansi"][9:15])]
    with Image.open(path) as image:
        image = image.convert("RGB")
        total = image.width * image.height
        counts = image.getcolors(maxcolors=total)
    pixels = [(n, lab(c)) for n, c in counts]
    ground = min(grounds, key=lambda g: -sum(n for n, p in pixels if dist(p, g) < SAME))
    weight = Counter()
    for n, p in pixels:
        if min(dist(p, g) for g in grounds) < SAME:
            continue
        best = None
        gray = None
        for name, t in tokens:
            line = [x - y for x, y in zip(t, ground)]
            a = sum((x - y) * d for x, y, d in zip(p, ground, line)) / sum(d * d for d in line)
            a = min(1.0, max(0.0, a))
            off = dist(p, [y + a * d for y, d in zip(ground, line)])
            if best is None or off < best[0]:
                best = (off, a, name)
            if name == "neutral" and (gray is None or off < gray[0]):
                gray = (off, a, name)
        off, a, name = gray if gray[0] < NEAR else best
        weight["other" if off > FIT else name] += n * (1 if off > FIT else a)
    return weight, total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--flavor", required=True)
    ap.add_argument("screens", nargs="+")
    args = ap.parse_args()
    flavors = json.loads(PALETTE.read_text(encoding="utf-8"))["flavors"]
    if args.flavor not in flavors:
        sys.exit(f"unknown flavor {args.flavor}: {', '.join(flavors)}")
    flavor = flavors[args.flavor]
    results = [measure(p, flavor) for p in args.screens]
    for i, p in enumerate(args.screens, 1):
        print(f"[{i}] {p}")
    print(f"\n{'share of the marks':<22}" + "".join(f"{f'[{i}]':>9}" for i in range(1, len(results) + 1)))
    rows = ["neutral", *flavor["colors"], "other"]
    for row in rows:
        print(f"{row:<22}" + "".join(f"{100 * w[row] / (sum(w.values()) or 1):>8.1f}%" for w, _ in results))
    chroma = [sum(w[n] for n in flavor["colors"]) / (sum(w.values()) or 1) for w, _ in results]
    print(f"{'all colors':<22}" + "".join(f"{100 * c:>8.1f}%" for c in chroma))
    print(f"{'marks, of the screen':<22}" + "".join(f"{100 * sum(w.values()) / t:>8.1f}%" for w, t in results))


if __name__ == "__main__":
    main()
