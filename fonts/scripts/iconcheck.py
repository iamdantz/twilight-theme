"""Icons in Twilight Crystal Mono: the ones listed, as their source draws them, at the size of the rules.

At every named instance of both variable fonts, and in every static font:

1. Every icon of fonts/icons.json is in the font, and no other character of the private use
   areas is, apart from the Powerline separators.
2. Each advances one cell, 632 units, and has no ink outside the square of icons.py (a unit of
   rounding aside) or past the clipping box.
3. Each draws the outline of the source, placed by icons.py: no point of it is more than 2.5
   units from the source's outline, no point of the source's, overlaps merged, is more than
   that from it, and both paint the same area within 1 %. The same outline at every instance
   means that weight and italic do not change an icon.

It also names, without failing, the icons that a port uses and the font does not have.

    python fonts/scripts/iconcheck.py
"""
import functools
import sys
from pathlib import Path

import numpy as np
import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boxdraw  # noqa: E402
import icons  # noqa: E402
import upstream  # noqa: E402
from symbolcheck import Flatten  # noqa: E402

FONTS = upstream.ROOT / "fonts" / "build" / "TwilightCrystalMono" / "fonts"
CELL = 632
AREA = 0.01
UNITS = 2.5  # rounding of points to whole units, twice, and curves turned from cubic to quadratic


def private(cp):
    return 0xE000 <= cp <= 0xF8FF or cp >= 0xF0000


def polylines(draw):
    """The contours as polylines, curves sampled, in lists of points."""
    pen = Flatten(None)
    pen.samples = 6  # enough for curves this short
    draw(pen)
    return pen.contours


def farthest(contours, others):
    """Largest distance from a point of some contours to the outline the others draw."""
    points = np.unique([p for c in contours for p in c], axis=0).astype(float)
    a = np.array([p for c in others for p in c], float)
    b = np.array([p for c in others for p in (*c[1:], c[0])], float)
    along = b - a
    squared = np.maximum((along ** 2).sum(axis=1), 1e-12)
    away = points[:, None, :] - a[None, :, :]
    k = np.clip((away * along).sum(axis=2) / squared, 0, 1)
    return np.sqrt(((away - k[..., None] * along) ** 2).sum(axis=2).min(axis=1).max())


@functools.cache
def distance(contours, others):
    """farthest, in tuples: every instance draws the same outline, so each is measured once."""
    return farthest(contours, others)


def merge(draw):
    """The outline with overlaps merged."""
    path = pathops.Path()
    draw(path.getPen())
    return pathops.simplify(path, fix_winding=True, keep_starting_points=False)


def ink(draw):
    return abs(merge(draw).area)


def key(contours):
    return tuple(tuple((round(x, 2), round(y, 2)) for x, y in c) for c in contours)


def check(font):
    problems, worst = [], 0
    wanted, cmap, glyphs, os2 = icons.selection(), font.getBestCmap(), font.getGlyphSet(), font["OS/2"]
    drawn = icons.Icons(os2.sCapHeight)
    found = {cp for cp in cmap if private(cp)} - set(boxdraw.POWERLINE) - set(boxdraw.ROUNDED)
    for cp in sorted(found ^ set(wanted)):
        problems.append(f"U+{cp:04X}: " + ("not in icons.json" if cp in found else "missing"))
    for cp in sorted(found & set(wanted)):
        name = cmap[cp]
        label = f"U+{cp:04X} {wanted[cp]}"
        if font["hmtx"][name][0] != CELL:
            problems.append(f"{label}: advance {font['hmtx'][name][0]}")
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        x0, y0, x1, y1 = pen.bounds
        if x0 < -1 or x1 > icons.SQUARE + 1 or y0 < -os2.usWinDescent or y1 > os2.usWinAscent:
            problems.append(f"{label}: ink {x0:.0f},{y0:.0f} to {x1:.0f},{y1:.0f}, outside its square")
        raw = functools.partial(icons.replay, drawn.source(cp))
        area = ink(glyphs[name].draw) / ink(raw)
        if abs(area - 1) > AREA:
            problems.append(f"{label}: {area:.3f} times the ink of the source")
        ours = key(polylines(glyphs[name].draw))
        apart = max(distance(ours, key(polylines(raw))), distance(key(polylines(merge(raw).draw)), ours))
        worst = max(worst, apart)
        if apart > UNITS:
            problems.append(f"{label}: {apart:.1f} units away from the source's outline")
    return len(found), worst, problems


def run(job):
    path, location = job
    font = TTFont(path)
    if location:
        font = instancer.instantiateVariableFont(font, location)
    label = f"{path.name} wght {location['wght']:g}" if location else path.name
    return label, *check(font)


def ports_missing():
    """Private use characters in the theme files of ports/ that the font lacks."""
    have = set(icons.selection()) | set(boxdraw.POWERLINE) | set(boxdraw.ROUNDED)
    missing = {}
    for path in sorted((upstream.ROOT / "ports").glob("*/themes/**/*")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for cp in {ord(c) for c in text if private(ord(c))} - have:
            missing.setdefault(cp, []).append(path.relative_to(upstream.ROOT).as_posix())
    return missing


def main():
    variable, static = sorted((FONTS / "variable").glob("*.ttf")), sorted((FONTS / "ttf").glob("*.ttf"))
    jobs = [(p, i.coordinates) for p in variable for i in TTFont(p)["fvar"].instances] + [(p, None) for p in static]
    if not variable or not static:
        sys.exit("Twilight Crystal Mono is not built")
    failed = False
    for label, count, worst, problems in map(run, jobs):
        print(f"{'FAIL' if problems else 'ok':4} {label}: {count} icons, at most {worst:.1f} units from the source")
        for p in problems[:20]:
            print(f"     {p}")
        failed |= bool(problems)
    for cp, files in sorted(ports_missing().items()):
        print(f"note U+{cp:04X} is used by {', '.join(files)} and not in the font")
    print("icons: " + ("FAIL" if failed else "ok"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
