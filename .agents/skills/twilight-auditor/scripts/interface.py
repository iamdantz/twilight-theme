"""Twilight Theme shape and motion: tokens, document figures, and the rules measured on screens and motion lists.

Shape (design-system/shape.md: corners, lines, focus rings and shadows) and the solid-surface and gradient rules of design-system/color.md §11 are measured on
screens, in the format of tests/interface/README.md, and so are the margin and the leading of editors and terminals
(design-system/typography.md §9). Motion (design-system/motion.md) is measured on lists of motions,
in the format of tests/motion/README.md. validate.py holds the limits (MOTION_LIMITS), runs every file of both folders,
and checks any other one with `validate.py --screen FILE`. docs.py writes the figures.
"""
import json
import re

SHAPE, MOTION, TYPE = "shape/twilight.json", "motion/twilight.json", "typography/twilight.json"
DOCS = ("docs/design-system/shape.md", "docs/construction/shape.md", "docs/design-system/motion.md", "docs/construction/motion.md")
FACT = re.compile(r"<!-- fact:([sm]\.[\w.-]+) -->(.*?)<!-- /fact -->")
SCREENS, MOTIONS = "tests/interface/", "tests/motion/"
INSET = 1 - 2 ** -0.5                                 # share of a radius that an arc cuts from a square corner, per side


class FormatError(ValueError):
    """The file does not describe a screen or a motion list, so nothing can be measured on it."""


def need(cond, msg):
    if not cond:
        raise FormatError(msg)


# Tokens and figures --------------------------------------------------------------------
def load(read):
    return json.loads(read(SHAPE)), json.loads(read(MOTION))


def extremes(ease, steps=1000):
    """Lowest and highest progress of a cubic Bézier curve from (0, 0) to (1, 1)."""
    _, y1, _, y2 = ease
    ys = [3 * y1 * t * (1 - t) ** 2 + 3 * y2 * t * t * (1 - t) + t ** 3 for t in (i / steps for i in range(steps + 1))]
    return min(ys), max(ys)


def token_errors(S, M, changelog):
    errs = []
    latest = next((m.group(1) for line in changelog.splitlines() if (m := re.match(r"## (\d+\.\d+\.\d+)", line))), None)
    errs += [f"{p} version {T.get('version')} != latest CHANGELOG.md {latest}" for p, T in ((SHAPE, S), (MOTION, M)) if T.get("version") != latest]
    if set(S["radius"]) != {"floating"} or S["radius"]["floating"] <= 0:
        errs.append(f"{SHAPE}: radius holds one positive value, floating")
    if list(S["line"]) != ["structure", "active", "state"] or sorted(set(S["line"].values())) != list(S["line"].values()):
        errs.append(f"{SHAPE}: line holds structure, active and state, from thin to thick")
    if set(S["ring"]) != {"gap"} or S["ring"]["gap"] <= 0:
        errs.append(f"{SHAPE}: ring holds one positive value, gap")
    if set(S["shadow"]) != {"offset", "blur"} or not 0 < S["shadow"]["offset"] < S["shadow"]["blur"]:
        errs.append(f"{SHAPE}: shadow holds offset and blur, and the blur is larger, so the shadow shows on every side")
    if list(M["duration"]) != ["state", "view", "screen"] or sorted(M["duration"].values()) != list(M["duration"].values()):
        errs.append(f"{MOTION}: duration holds state, view and screen, from short to long")
    low, high = extremes(M["ease"]["default"])
    if set(M["ease"]) != {"default"} or low < 0 or high > 1:
        errs.append(f"{MOTION}: ease holds one curve, default, that stays between its start and its end")
    return errs


def facts(S, M, limits):
    r, d = S["radius"]["floating"], M["duration"]
    out = {"s.radius": f"{r} px", "s.points": f"{r * 0.75:g} pt", "s.inset": f"{INSET * r:.1f} px", "s.share": f"{INSET:.3f}"}
    out |= {f"s.line.{x}": f"{v} px" for x, v in S["line"].items()}
    out |= {"s.gap": f"{S['ring']['gap']} px", "s.offset": f"{S['shadow']['offset']} px", "s.blur": f"{S['shadow']['blur']} px"}
    out |= {f"m.{x}": f"{v} ms" for x, v in d.items()}
    out["m.ease"] = "cubic-bezier(" + ", ".join(f"{x:g}" for x in M["ease"]["default"]) + ")"
    out |= {"m.cycle": f"{limits['loop cycle'] / 1000:g} s", "m.wait": f"{limits['wait'] / 1000:g} s", "m.damping": f"{limits['damping ratio']:.1f}"}
    return out


def render(text, F):
    return FACT.sub(lambda m: f"<!-- fact:{m.group(1)} -->{F.get(m.group(1), m.group(2))}<!-- /fact -->", text)


def document_errors(read, S, M, limits):
    F, errs = facts(S, M, limits), []
    for path in DOCS:
        for no, line in enumerate(read(path).split("\n"), 1):
            errs += [f"{path}:{no}: unknown fact `{n}`" for n, _ in FACT.findall(line) if n not in F]
            if render(line, F) != line:
                errs.append(f"{path}:{no}: differs from the tokens (run scripts/docs.py)")
    return errs


# Screens: corners, solid surfaces, one token per area -----------------------------------
FLOATING = ("window", "menu", "dialog", "notification", "tooltip", "plate")
REGIONS = ("frame", "panel", "content", "tab", "row")                       # they follow the corner they touch
CONTROLS = ("card", "button", "field", "checkbox", "badge", "bar")         # square, so they keep clear of the corner
FREE = ("picture", "icon")                                                 # content keeps its own shape
OTHER = ("tiled-window", "line", "cell", "text", "grid", "radio", "focus-ring", "shadow", "backdrop", "image-layer")
ROLES = FLOATING + REGIONS + CONTROLS + FREE + OTHER
ALPHA = {"shadow": "shadow", "backdrop": "shadow", "image-layer": "image-layer", "text": "disabled"}   # role → its alpha
SCREEN_RULES = ("radius", "nested", "solid", "gradient", "line", "ring", "shadow", "title", "margin", "leading")
INSIDE = ("tab", "row")                                                    # they may take the focus ring inside
SEMANTIC = ("coral", "gold", "grove", "sea-salt", "sky", "orchid")         # design-system/color.md §8
SIDES = ("top", "right", "bottom", "left")
CORNERS = (("top", "left"), ("top", "right"), ("bottom", "right"), ("bottom", "left"))   # CSS order


def corners(e):
    r = e.get("radius", 0)
    return r if isinstance(r, list) else [r] * 4


def gaps(inner, outer):
    """Distance from each side of `inner` to the same side of `outer`."""
    (x, y, w, h), (X, Y, W, H) = inner["box"], outer["box"]
    return {"top": y - Y, "right": X + W - x - w, "bottom": Y + H - y - h, "left": x - X}


def check_screen_format(screen, tokens):
    number = lambda x: type(x) in (int, float) and x >= 0
    need(isinstance(screen.get("size"), list) and len(screen["size"]) == 2, "size must be [width, height]")
    es = screen["elements"]
    ids = [e["id"] for e in es]
    need(len(ids) == len(set(ids)), "ids must be unique")
    for i, e in enumerate(es):
        what = e["id"]
        need(e.get("role") in ROLES, f"{what}: unknown role {e.get('role')!r}")
        need(isinstance(e.get("box"), list) and len(e["box"]) == 4 and all(map(number, e["box"])) and min(e["box"][2:]) > 0,
             f"{what}: box must be [x, y, width, height]")
        need(len(corners(e)) == 4 and all(map(number, corners(e))), f"{what}: radius is a number, or four from the top left, clockwise")
        need(set(e.get("joined", ())) <= set(SIDES), f"{what}: joined names sides: {', '.join(SIDES)}")
        colors = e.get("color") if isinstance(e.get("color"), list) else [e.get("color")]
        if e["role"] in ("shadow", "backdrop", *FREE):
            need("color" not in e, f"{what}: a {e['role']} takes no color here")
        else:
            need(colors and all(c in tokens for c in colors), f"{what}: color must name a token, not {e.get('color')!r}")
        need(e["role"] != "focus-ring" or ("around" in e and number(e.get("stroke"))), f"{what}: a focus ring names what it goes \"around\" and its stroke")
        need(e["role"] != "shadow" or e.get("around") in ids, f"{what}: a shadow names the element it belongs to in \"around\"")
        need("title" not in e or (e["role"] == "text" and e["title"] in ids[:i]), f"{what}: title is a text and names its window, drawn before it")
        need(e["role"] != "grid" or ("in" in e and all(number(e.get(k)) and e[k] for k in ("font-size", "line"))
                                     and e.get("boxes", "program") in ("program", "font")),
             f"{what}: a grid names what it is \"in\", its font-size, its line, and who draws its boxes: program or font")
        for key in ("in", "around"):
            need(key not in e or e["role"] == "shadow" or e[key] in ids[:i], f"{what}: {key} names an element drawn before it")


def check_grid(e, parent, T):
    """The text of an editor or a terminal: its margin on every side with nothing of its own beside it, and its line."""
    E, size, line, out = T["editors"], e["font-size"], e["line"], []
    least = size * T["leading"][E["leading"]] * E["margin"]
    for side, g in gaps(e, parent).items():
        if side not in e.get("joined", ()) and g < least - 0.05:
            out.append(("margin", f"{e['id']}: {g:g} px from the {side} of {parent['id']}, text of {size:g} px keeps {least:g}"))
    want = size * T["leading"][E["leading-font-drawn" if e.get("boxes") == "font" else "leading"]]
    low = round(want) if e.get("boxes") == "font" else want                   # a font's own line is rounded by the program
    if not low - 0.05 <= line < want + 1:
        out.append(("leading", f"{e['id']}: a line of {line:g} px, text of {size:g} px takes {want:g}"))
    return out


def check_screen(screen, S, tokens, T=None):
    """Every rule the screen breaks, as (rule, message). No rule here depends on the flavor."""
    check_screen_format(screen, tokens)
    R, out = S["radius"]["floating"], []
    by_id = {e["id"]: e for e in screen["elements"]}
    window = {"box": [0, 0, *screen["size"]]}
    for e in screen["elements"]:
        role, got = e["role"], corners(e)
        want, parent = [0] * 4, by_id.get(e.get("in"))
        if role in FLOATING:
            joined = {s for s, g in gaps(e, window).items() if g <= 0} | set(e.get("joined", ()))
            want = [0 if joined & set(c) else R for c in CORNERS]
        elif role == "radio":
            want = [min(e["box"][2:]) / 2] * 4
        elif role == "focus-ring":
            target = by_id[e["around"]]
            sides, stroke = set(gaps(target, e).values()), S["line"]["active"]
            reach = min(sides)                            # from the target's edge to the ring's outer edge: gap + stroke
            want = [r + reach if r else 0 for r in corners(target)]
            if e["stroke"] != stroke:
                out.append(("ring", f"{e['id']}: {e['stroke']} px thick, a focus ring takes {stroke}"))
            if sides != {S["ring"]["gap"] + stroke} and not (sides == {0} and target["role"] in INSIDE):
                out.append(("ring", f"{e['id']}: its outer edge is {sorted(sides)} px from {target['id']}, it takes {S['ring']['gap'] + stroke}"))
        elif parent and parent["role"] in FLOATING and role in REGIONS + CONTROLS + ("text", "cell", "grid"):
            g, outer = gaps(e, parent), corners(parent)
            near = [max(g[a], g[b]) for a, b in CORNERS]   # a corner is clear when either side is far enough
            if role in REGIONS:
                want = [max(0, r - n) for r, n in zip(outer, near)]
            else:
                least = [r * INSET if role in ("text", "cell", "grid") else r for r in outer]
                if any(n < m - 0.05 for n, m in zip(near, least)):
                    out.append(("nested", f"{e['id']}: {min(near):g} px from the corner of {parent['id']}, it needs {max(least):.1f}"))
        if role == "grid":
            out += check_grid(e, parent, T)
        if role == "shadow":
            target, y, blur = by_id[e["around"]], S["shadow"]["offset"], S["shadow"]["blur"]
            x0, y0, w, h = target["box"]
            if e["box"] != [x0, y0 + y, w, h] or got != corners(target) or e.get("blur") != blur:
                out.append(("shadow", f"{e['id']}: it takes the box and corners of {target['id']} moved down {y} px, with a blur of {blur}"))
        if "title" in e:
            level = "faint" if by_id[e["title"]].get("inactive") else "ink"
            if e["color"] != level:
                out.append(("title", f"{e['id']}: {e['color']}, the title of {'an inactive' if level == 'faint' else 'the active'} window takes {level}"))
        if role == "line":
            kind = "active" if e["color"] == "accent-focus" else "state" if e["color"] in SEMANTIC else "structure"
            if min(e["box"][2:]) != S["line"][kind]:
                out.append(("line", f"{e['id']}: {min(e['box'][2:]):g} px thick, a line of {kind} takes {S['line'][kind]}"))
        if role not in (*FREE, "shadow") and any(abs(a - b) > 0.05 for a, b in zip(got, want)):
            out.append(("radius", f"{e['id']}: {role} has corners {got}, the rule gives {want}"))
        if (a := e.get("alpha", 1)) != 1 and a != ALPHA.get(role):
            out.append(("solid", f"{e['id']}: {role} has alpha {a}"))
        if role in ("shadow", "backdrop", "image-layer") and a == 1:
            out.append(("solid", f"{e['id']}: {role} takes the alpha {ALPHA[role]}"))
        if e.get("blur") and role != "shadow":
            out.append(("solid", f"{e['id']}: {role} blurs what is behind it"))
        if isinstance(e.get("color"), list) and len(set(e["color"])) > 1:
            out.append(("gradient", f"{e['id']}: one area takes one token, not {' to '.join(e['color'])}"))
    return out


# Motion ----------------------------------------------------------------------------------
FUNCTIONS = {"instant": None, "state": "state", "leave": "state", "appear": "view", "move": "view", "screen": "screen", "loop": None}
CHANGES = ("color", "opacity", "position", "size", "rotation", "blur")
STILL = ("color", "opacity")                               # what reduced motion keeps
MOTION_RULES = ("duration", "ease", "effect", "loop", "reduced")


def check_motions(screen, M, limits):
    out, waits = [], []
    ids = [m["id"] for m in screen["motions"]]
    need(len(ids) == len(set(ids)), "ids must be unique")
    for m in screen["motions"]:
        what, f, ms, reduced = m["id"], m.get("function"), m.get("ms"), m.get("reduced")
        need(f in FUNCTIONS, f"{what}: unknown function {f!r}")
        need(type(ms) in (int, float) and ms >= 0, f"{what}: ms must be a number")
        effects = m.get("effects") or [m.get("changes", [])]
        need(all(set(x) <= set(CHANGES) for x in effects), f"{what}: changes are {', '.join(CHANGES)}")
        if f == "instant":
            if ms:
                out.append(("duration", f"{what}: {ms} ms, it changes at once"))
            continue
        need(isinstance(reduced, dict) and set(reduced.get("changes", [])) <= set(CHANGES), f"{what}: say what is left with reduced motion")
        spring = m.get("spring")
        if f == "loop":
            if not m.get("while"):
                out.append(("loop", f"{what}: a loop names what is happening in \"while\""))
            if ms < limits["loop cycle"]:
                out.append(("loop", f"{what}: a cycle of {ms} ms, at least {limits['loop cycle']}"))
            if str(m.get("color", "")).startswith(("accent", "afterglow")):
                out.append(("loop", f"{what}: the accent never loops"))
            if m.get("while") == "waiting":
                waits.append(what)
            if reduced.get("changes"):
                out.append(("reduced", f"{what}: a loop stops with reduced motion"))
            continue
        want = M["duration"][FUNCTIONS[f]]
        if ms > want if spring else ms != want:
            out.append(("duration", f"{what}: {ms} ms, {f} takes {want}"))
        if spring:
            if spring["damping-ratio"] < limits["damping ratio"]:
                out.append(("ease", f"{what}: damping ratio {spring['damping-ratio']} bounces, at least {limits['damping ratio']}"))
        elif m.get("ease") != M["ease"]["default"]:
            low, high = extremes(m["ease"])
            out.append(("ease", f"{what}: {m['ease']} is not the curve" + (", and it overshoots" if low < 0 or high > 1 else "")))
        if len(effects) > 1:
            out.append(("effect", f"{what}: {len(effects)} effects for one event"))
        used = {c for x in effects for c in x}
        resized = {"size"} if f == "move" and m.get("by") == "user" else set()
        if bad := used - {*STILL, "position"} - resized:
            out.append(("effect", f"{what}: changes {', '.join(sorted(bad))}"))
        if "position" in used and not (f in ("move", "screen") or f in ("appear", "leave") and m.get("joined")):
            out.append(("effect", f"{what}: it slides, but it neither changes place nor is joined to an edge"))
        if (bad := set(reduced["changes"]) - set(STILL)) or reduced.get("ms", ms) > ms:
            out.append(("reduced", f"{what}: reduced motion leaves {', '.join(sorted(bad)) or 'a longer change'}"))
    if len(waits) > 1:
        out.append(("loop", f"{len(waits)} waiting indicators in one view ({', '.join(waits)})"))
    return out


# Suites ------------------------------------------------------------------------------------
def check(screen, tokens, limits):
    """The rules one file breaks: a motion list if it has "motions", a screen otherwise."""
    S, M, names, T = tokens
    return check_motions(screen, M, limits) if "motions" in screen else check_screen(screen, S, names, T)


def suite(files, read, tokens, limits):
    """Both folders: a file in pass/ breaks nothing, one in fail/ breaks exactly the rules it names, and every rule has
    a file that breaks it. Returns (errors, one report line per file)."""
    errs, lines = [], []
    for folder, rules in ((SCREENS, SCREEN_RULES), (MOTIONS, MOTION_RULES)):
        paths = sorted(f for f in files if f.startswith((folder + "pass/", folder + "fail/")) and f.endswith(".json"))
        proven = set()
        if not any(p.startswith(folder + "pass/") for p in paths):
            errs.append(f"{folder}pass/ has no file")
        for path in paths:
            try:
                screen = json.loads(read(path))
                need(("motions" in screen) == (folder == MOTIONS), f"it does not belong in {folder}")
                found = check(screen, tokens, limits)
            except (FormatError, KeyError, TypeError, ValueError, OSError) as e:
                errs.append(f"{path}: cannot be read: {e!r}")
                continue
            want, got = set(), {r for r, _ in found}
            if path.startswith(folder + "fail/"):
                want = set(screen.get("breaks") or ())
                if not want:
                    errs.append(f"{path}: names no rule in \"breaks\"")
            errs += [f"{path}: {r}: {msg}" for r, msg in found if r not in want]
            errs += [f"{path}: should break {r!r} and does not" for r in sorted(want - got)]
            proven |= want & got
            lines.append(f"{path.removeprefix('tests/'):42} breaks: {', '.join(sorted(got)) or 'none'}")
        errs += [f"{folder}fail/: no file breaks {r!r}, so nothing proves the check" for r in rules if r not in proven]
    return errs, lines
