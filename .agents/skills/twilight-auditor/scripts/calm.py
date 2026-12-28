"""Twilight Theme calm rules, measured on screens: how much accent a view carries (design-system/color.md §5).

A screen is a JSON file, in the format of tests/calm/README.md: a window size, its views, and in each view the
elements in drawing order, each with a role, a color token and a box in CSS px. Colors are tokens, never hex values,
so one screen is measured in every flavor. validate.py holds the limits (CALM_LIMITS) and runs every screen in
tests/calm; `validate.py --screen FILE` checks any other one.
"""
import itertools
import json
import posixpath

from PIL import Image, ImageDraw, ImageFont

FOLDER = "tests/calm/"
FAMILY = ("accent", "accent-text", "accent-pressed", "accent-focus")
# §5, Where the accent goes: the roles that may carry it, and the variant each one takes.
ACCENT_ROLES = {"focus-ring": ("accent-focus",), "active-indicator": ("accent-focus",), "cursor": ("accent-focus",),
                "emblem": ("accent-focus",), "badge": ("accent",), "progress": ("accent-focus",),
                "main-action": ("accent", "accent-pressed"), "link": ("accent-text",), "match": ("accent-text",)}
BOUNDARY = "accent-focus"                            # §5: what outlines a filled main action, and what an outlined one takes
ONE_ACCENT = "accent-text"                           # §12.5: the only accent of a target that has one color for all of them
# §5, Where it never goes: everything else a screen is made of.
OTHER_ROLES = {"surface": "a surface", "control": "a control that is not the main action", "structure": "a line",
               "text": "content", "code": "content", "state": "a semantic state", "series": "a data series"}
SMALL_MARKS = ("badge", "emblem", "cursor")          # marks by role, up to the small-mark limit
TEXT_MARKS = ("link", "match")                       # marks by role, counted in the accent area by their line box
VIEWS = ("window", "dialog", "notification")
RULES = ("palette", "placement", "variant", "boundary", "fill", "active-mark", "small-mark", "area")


class ScreenError(ValueError):
    """The file does not describe a screen, so nothing can be measured on it."""


def load(read, path):
    """The screen at `path`. With "from", it is another screen of the same folder tree plus the elements of "add"."""
    raw = json.loads(read(path))
    if "from" not in raw:
        return raw
    base = load(read, posixpath.normpath(posixpath.join(posixpath.dirname(path), raw["from"])))
    views = {v["id"]: v for v in base["views"]}
    for view, elements in raw["add"].items():
        if view not in views:
            raise ScreenError(f"adds to view {view!r}, which {raw['from']} does not have")
        views[view]["elements"] += elements
    return {**base, "breaks": raw.get("breaks")}


def check_format(screen, limits):
    def need(cond, msg):
        if not cond:
            raise ScreenError(msg)
    whole = lambda xs, n: isinstance(xs, list) and len(xs) == n and all(type(x) is int for x in xs)
    need(f"accent area, {screen.get('geometry')}" in limits, f"unknown geometry {screen.get('geometry')!r}")
    need(whole(screen.get("size"), 2) and min(screen["size"]) > 0, "size must be two positive whole numbers")
    need(screen.get("accents", "all") in ("all", "one"), "accents is \"all\" or \"one\"")
    views = screen.get("views") or []
    # Without this, a panel called a view would carry a fill of its own.
    need([v.get("kind") for v in views][:1] == ["window"] and all(v.get("kind") in VIEWS[1:] for v in views[1:]),
         "the first view is the window; any other is a dialog or a notification")
    ids = [x["id"] for v in views for x in (v, *v["elements"])]
    need(len(ids) == len(set(ids)), "ids must be unique")
    for e in (e for v in views for e in v["elements"]):
        need(e.get("role") in ACCENT_ROLES or e.get("role") in OTHER_ROLES, f"{e['id']}: unknown role {e.get('role')!r}")
        need(isinstance(e.get("color"), str), f"{e['id']}: color must be the name of a token")
        need(whole(e.get("box"), 4) and min(e["box"][2:]) > 0, f"{e['id']}: box must be [x, y, width, height] in whole px")
        need(type(e.get("stroke", 1)) is int and e.get("stroke", 1) > 0, f"{e['id']}: stroke must be a positive whole number")
        need(e["role"] != "active-indicator" or e.get("in"), f"{e['id']}: an active indicator names its container in \"in\"")


def color(token, F):
    """The hex of a token, or None. Colors, neutrals and states by name; Afterglow's variants by theirs; the text
    variant of a semantic color as `coral.accent-text` (§8)."""
    name, _, variant = token.partition(".")
    if variant:
        return F["accents"][name][variant] if variant == "accent-text" and name in F["accents"] and name != "afterglow" else None
    own = F["accents"]["afterglow"]
    return {**F["neutrals"], **F["states"], **F["colors"], **{t: own[t] for t in (*FAMILY, "on-accent")}}.get(token)


def is_accent(e):
    return e["color"] in FAMILY or e["color"] == "afterglow"


def thickness(e):
    """The shorter side of what is drawn: an outline is as thick as its stroke."""
    return min(e["box"][2], e["box"][3], e.get("stroke", e["box"][2]))


def accent_area(screen, F):
    """Accent pixels left visible once the whole window is drawn in one flavor. Text in the accent counts by its line
    box, an upper bound that depends on no font; other text is not drawn, so a label never hides the fill under it."""
    im = Image.new("RGB", tuple(screen["size"]), F["neutrals"]["canvas"])
    d = ImageDraw.Draw(im)
    for e in (e for v in screen["views"] for e in v["elements"]):
        if (c := color(e["color"], F)) and ("text" not in e or is_accent(e)):
            shape(d, outlined(e, F), c)
    family = {F["accents"]["afterglow"][t].lower() for t in FAMILY}
    return sum(n for n, rgb in im.getcolors(im.width * im.height) if "#%02x%02x%02x" % rgb in family)


def outlined(e, F):
    return {**e, "outline": color(e["boundary"], F)} if "boundary" in e else e


def variants(e, screen):
    """The accent variants an element may take."""
    if screen.get("accents") == "one":
        return (ONE_ACCENT,)
    return (BOUNDARY,) if e["role"] == "main-action" and "stroke" in e else ACCENT_ROLES[e["role"]]


def shape(d, e, c):
    x, y, w, h = e["box"]
    box = (x, y, x + w - 1, y + h - 1)               # Pillow includes the last pixel
    if "stroke" in e:
        d.rectangle(box, outline=c, width=e["stroke"])
    else:
        d.rectangle(box, fill=c, outline=e.get("outline"), width=e.get("scale", 1))


def allowance(screen, limits):
    """Accent px a window may show: the share of its area, or of the reference window's when it is smaller."""
    share, w, h = limits[f"accent area, {screen['geometry']}"]
    return share * max(w * h, screen["size"][0] * screen["size"][1])


def check(screen, F, limits):
    """Every calm rule the screen breaks in one flavor, as (rule, message)."""
    check_format(screen, limits)
    out = []
    for v in screen["views"]:
        fills, active = [], {}
        for e in v["elements"]:
            role, thin = e["role"], thickness(e)
            if color(e["color"], F) is None:
                out.append(("palette", f"{e['id']}: {e['color']} is not a token a screen can use"))
            if not is_accent(e):
                continue
            if role in OTHER_ROLES:
                out.append(("placement", f"{e['id']}: the accent is on {OTHER_ROLES[role]}"))
                continue
            if e["color"] not in (takes := variants(e, screen)):
                out.append(("variant", f"{e['id']}: {role} takes {' or '.join(takes)}, not {e['color']}"))
            if role == "main-action" and "stroke" not in e and screen.get("accents") != "one" and e.get("boundary") != BOUNDARY:
                out.append(("boundary", f"{e['id']}: its fill needs a boundary in {BOUNDARY}, it has {e.get('boundary', 'none')}"))
            if role in SMALL_MARKS:
                if thin > limits["small mark"]:
                    out.append(("small-mark", f"{e['id']}: {role} is {thin} px on its shorter side, limit {limits['small mark']}"))
            elif role == "main-action" or role not in TEXT_MARKS and thin > limits["mark thickness"]:   # outlined or not
                fills.append(e)
                if role != "main-action":
                    out.append(("fill", f"{e['id']}: {role} is {thin} px on its shorter side, limit {limits['mark thickness']}, "
                                        "so it is a fill, and only the main action takes one"))
            if role == "active-indicator":
                active.setdefault(e["in"], []).append(e["id"])
        if len(fills) > limits["fills per view"]:
            out.append(("fill", f"view {v['id']}: {len(fills)} accent fills ({', '.join(e['id'] for e in fills)}), limit {limits['fills per view']}"))
        out += [("active-mark", f"container {c}: {len(ids)} active marks ({', '.join(ids)}), limit {limits['active marks per container']}")
                for c, ids in active.items() if len(ids) > limits["active marks per container"]]
    area, most = accent_area(screen, F), allowance(screen, limits)
    if area > most:
        out.append(("area", f"{area} px of accent, limit {most:.0f}"))
    return out


def suite(files, read, P, limits):
    """tests/calm in every flavor: a screen in pass/ breaks nothing, one in fail/ breaks exactly the rules it names,
    and every rule has a screen that breaks it. Returns (errors, one report line per screen and flavor)."""
    paths = sorted(f for f in files if f.startswith((FOLDER + "pass/", FOLDER + "fail/")) and f.endswith(".json"))
    errs, lines, proven = [], [], set()
    if not any(p.startswith(FOLDER + "pass/") for p in paths):
        errs.append(f"{FOLDER}pass/ has no screen")
    for path, (f, F) in itertools.product(paths, P.items()):
        try:
            screen = load(read, path)
            found = check(screen, F, limits)
        except (ScreenError, KeyError, TypeError, ValueError, OSError) as e:
            errs.append(f"{path}: not a screen: {e!r}")
            continue
        want = set(screen.get("breaks") or ()) if path.startswith(FOLDER + "fail/") else set()
        got = {r for r, _ in found}
        if path.startswith(FOLDER + "fail/") and not want:
            errs.append(f"{path}: names no rule in \"breaks\"")
        errs += [f"{path}, {f}: {r}: {msg}" for r, msg in found if r not in want]
        errs += [f"{path}, {f}: should break {r!r} and does not" for r in sorted(want - got)]
        proven |= want & got
        lines.append(f"{path.removeprefix(FOLDER):36} {f:5} {100 * accent_area(screen, F) / allowance(screen, limits):4.0f} % "
                     f"of the accent area   breaks: {', '.join(sorted(got)) or 'none'}")
    errs += [f"{FOLDER}fail/: no screen breaks {r!r}, so nothing proves the check" for r in RULES if r not in proven]
    return errs, lines


def draw(screen, F, font, scale=2):
    """The screen as a picture, with its text, to look at. Nothing is measured on it."""
    im = Image.new("RGB", tuple(scale * x for x in screen["size"]), F["neutrals"]["canvas"])
    d = ImageDraw.Draw(im)
    for e in (e for v in screen["views"] for e in v["elements"]):
        c, box = color(e["color"], F) or F["neutrals"]["canvas"], [scale * x for x in e["box"]]
        if "text" in e:
            d.text((box[0], box[1] + box[3] / 2), e["text"], fill=c, anchor="lm", font=ImageFont.truetype(font, scale * e.get("font", 13)))
            if e["role"] == "link":
                d.rectangle((box[0], box[1] + box[3] - scale, box[0] + box[2] - 1, box[1] + box[3] - 1), fill=c)
        else:
            shape(d, {**outlined(e, F), "box": box, "scale": scale, **({"stroke": scale * e["stroke"]} if "stroke" in e else {})}, c)
    return im
