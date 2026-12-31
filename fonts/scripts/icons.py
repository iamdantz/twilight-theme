"""Icons for Twilight Crystal Mono, from Nerd Fonts, at the code points Nerd Fonts 3 gives them.

fonts/icons.json lists the icons by the set they come from, with the license of each set. Only
the icons that the ports use are taken, and only from sets with a clear license, so the list is
also the record of what the font redistributes (fonts/ICONS.txt holds the notices).

The outlines are those of Symbols Nerd Font Mono, which already fits every icon in one square cell
and keeps the relative sizes that each set gives its icons. All of them go through one
transform and nothing is redrawn: the square is scaled to SQUARE units, starts at the left edge
of the cell and is centered on half the cap height. It is 12 px at 14 px and 13.7 px at 16 px, so
outlines keep strokes of a pixel (docs/construction/typography.md §10.3).

The advance is one cell, 632 units, as every other glyph's. The square is wider, so an icon needs a
space after it and draws on the first third of that space. Without the space it would touch the next
character, unless the terminal shrinks it.

Icons are pictures and not letters. They are the same in every weight, and upright in the
italic, so a mark does not change when the text beside it does.

fonts/upstream/nerd-fonts/icons.ttf is that font cut down to the listed icons, outlines
untouched. To add an icon, add it to icons.json and to fonts/changes.json, and cut the font again
from the file named in fonts/upstream.json:

    python fonts/scripts/icons.py extract SymbolsNerdFontMono-Regular.ttf
"""
import argparse
import json
import sys
from pathlib import Path

from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upstream  # noqa: E402
from boxdraw import area, reverse  # noqa: E402

SQUARE = 857   # 12 px, the smallest text, at the usual size of a terminal, 14 px
SELECTION = upstream.ROOT / "fonts" / "icons.json"


def selection():
    """Code point: name, in order, for every icon of icons.json."""
    sets = json.loads(SELECTION.read_text(encoding="utf-8"))["sets"]
    found = {int(cp, 16): name for s in sets for cp, name in s["icons"].items()}
    if len(found) != sum(len(s["icons"]) for s in sets):
        sys.exit("icons.json lists a code point twice")
    return dict(sorted(found.items()))


def notice():
    """The credit of the icons in the font's copyright string. That string is kept under the 500
    characters catalogs accept, so the full notices are in ICONS.txt."""
    sets = json.loads(SELECTION.read_text(encoding="utf-8"))["sets"]
    authors = [s["author"] for s in sets if "author" in s]
    return f"Icons from Nerd Fonts, by Ryan L McIntyre, {', '.join(authors)}: licenses in fonts/ICONS.txt."


def source_font():
    return upstream.ROOT / upstream.load()["icons"]["directory"] / "icons.ttf"


def glyph_name(cp):
    return f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:X}"


def middle(p, q):
    return (p[0] + q[0]) / 2, (p[1] + q[1]) / 2


def cubic(start, off, end):
    """The nodes that draw a quadratic curve from start as a cubic one."""
    return [(*(s + 2 / 3 * (o - s) for s, o in zip(start, off)), "offcurve"),
            (*(e + 2 / 3 * (o - e) for e, o in zip(end, off)), "offcurve"), (*end, "curve")]


def whole(nodes):
    """A closed contour on whole units, without the segments that rounding leaves with no length."""
    out, curve = [], []
    if nodes[-1][2] == "offcurve":  # the last curve ends at the first node
        first = next(i for i, n in enumerate(nodes) if n[2] != "offcurve")
        nodes = nodes[first + 1:] + nodes[:first + 1]
    last = tuple(round(v) for v in nodes[-1][:2])
    for x, y, kind in nodes:
        point = (round(x), round(y))
        curve.append((*point, kind))
        if kind != "offcurve":
            if point != last:
                out += curve
            last, curve = point, []
    return out


def starts(commands):
    """Pen commands where every contour starts on the curve. One with no on-curve point has
    none written down, and starts at the point implied between its first and last."""
    out = []
    for op, points in commands:
        if points and points[-1] is None:
            offs = points[:-1]
            start = middle(offs[-1], offs[0])
            out.append(("moveTo", [start]))
            points = (*offs, start)
        out.append((op, list(points)))
    return out


def replay(commands, pen):
    for op, points in commands:
        getattr(pen, op)(*points)


class Icons:
    """The icons of the source font, placed from the left edge of the cell under this cap height."""

    def __init__(self, cap):
        self.font = TTFont(source_font())
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        hhea = self.font["hhea"]
        self.square = self.font["head"].unitsPerEm
        self.middle = (hhea.ascent + hhea.descent) / 2
        self.scale, self.center = SQUARE / self.square, cap / 2

    def place(self, point):
        x, y = point
        return x * self.scale, (y - self.middle) * self.scale + self.center

    def source(self, cp):
        """The placed outline as pen commands, quadratic, as the source draws it."""
        pen = DecomposingRecordingPen(self.glyphs)
        self.glyphs[self.cmap[cp]].draw(pen)
        return [(op, [self.place(p) for p in points]) for op, points in starts(pen.value)]

    def contours(self, cp):
        """Closed contours of (x, y, node type), cubic and counter-clockwise around ink, as the
        design sources are. A quadratic curve is exactly a cubic one. Each is written as its two
        halves, the same curve with one more point: the build merges overlaps in the static
        fonts, and with whole curves its method bent one of the Nim icon by 16 units."""
        out, nodes = [], []
        for op, points in self.source(cp):
            if op == "moveTo":
                nodes = [(*points[0], "line")]
            elif op == "lineTo":
                nodes.append((*points[0], "line"))
            elif op == "qCurveTo":
                offs, end = points[:-1], points[-1]
                for i, off in enumerate(offs):
                    last = i == len(offs) - 1
                    on = end if last else middle(off, offs[i + 1])
                    start = nodes[-1][:2]
                    before, after = middle(start, off), middle(off, on)
                    half = middle(before, after)
                    nodes += cubic(start, before, half) + cubic(half, after, on)
            elif op == "closePath":
                if len(nodes) > 1 and all(abs(a - b) < 1e-6 for a, b in zip(nodes[0][:2], nodes[-1][:2])):
                    nodes[0] = nodes.pop()
                out.append(reverse(whole(nodes)))
        out = [c for i, c in enumerate(out) if len(c) > 2 and set(c) not in map(set, out[:i])]  # one is drawn twice
        return out if sum(map(area, out)) > 0 else [reverse(c) for c in out]


def extract(path):
    entry = upstream.load()["icons"]
    data = Path(path).read_bytes()
    if upstream.sha256(data) != entry["source"]["sha256"]:
        sys.exit(f"{path} is not the {entry['source']['file']} of Nerd Fonts {entry['tag']}")
    options = subset.Options()
    options.name_IDs, options.notdef_outline, options.layout_features = ["*"], True, []
    font = TTFont(path, recalcTimestamp=False)
    wanted = selection()
    missing = [f"U+{cp:04X}" for cp in wanted if cp not in font.getBestCmap()]
    if missing:
        sys.exit("not in the source: " + " ".join(missing))
    sub = subset.Subsetter(options)
    sub.populate(unicodes=wanted)
    sub.subset(font)
    font.save(source_font())
    print(f"{len(wanted)} icons, SHA-256 {upstream.sha256(source_font().read_bytes())}: record it in fonts/upstream.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("extract").add_argument("font")
    extract(parser.parse_args().font)
