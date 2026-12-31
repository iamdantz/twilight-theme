"""Twilight Theme ports: generate a port from its map, check it, and compare inventories.

Usage (from anywhere inside the Twilight Theme repository, with the twilight-auditor venv):
    port.py build ports/<target>                      # write themes/ and MAP.md from the map, the templates and the tokens
    port.py check ports/<target> | --all              # measure the port; exit 1 on any error
    port.py diff ports/<target> new-inventory.json    # keys added, removed, renamed or changed, and the entries they touch

The formats of port.json, inventory.json and map.json are in references/mapping.md. Nothing here holds a color, a
size or a contrast minimum: tokens come from the four value files, minimums and accent rules from twilight-auditor.
"""
import argparse
import difflib
import html
import json
import re
import sys
import tomllib
from pathlib import Path

AUDITOR = Path(__file__).resolve().parents[2] / "twilight-auditor" / "scripts"
sys.path.insert(0, str(AUDITOR))
import calm  # noqa: E402
import construct as k  # noqa: E402
import interface  # noqa: E402
import validate as v  # noqa: E402

ROOT = v.ROOT
VALUES = ("palette", "typography", "shape", "motion")
FUNCTIONS = json.loads((Path(__file__).resolve().parents[1] / "assets" / "functions.json").read_text())
STATUS = ("assigned", "omitted", "unresolved")
SOURCE_KINDS = ("asset", "docs", "code", "test")
README_SECTIONS = ("Install", "Coverage", "Limits", "Versions", "Sources")

# What each color role may take, as groups of tokens (design-system/color.md §3 to §12). Accent roles are calm.py's.
SURFACES, TEXT = ("shell", "rail", "canvas", "raised", "edge"), ("ink", "body", "subtle", "faint", "control")
SEMANTIC_TEXT = tuple(f"{c}.accent-text" for c in v.SEMANTIC)
COLOR_ROLES = {
    "surface": SURFACES, "background-state": (*v.TRANSIENT, "diff-inserted", "diff-removed", *v.WORDS, "raised", "edge"),
    "structure": ("edge", "control"), "control": ("control", "edge", "coral"), "text": TEXT, "icon": TEXT,
    "code": (*v.CODE, "ink", "body", "subtle", "faint"), "state": (*v.SEMANTIC, "faint"),
    "state-text": (*SEMANTIC_TEXT, "faint"), "chip-label": ("shell", "canvas"), "on-accent": ("on-accent",),
    "series": (*k.SERIES, k.SERIES_OTHER, "faint"), "scale": (), "terminal": (), "shadow": ("shell", "body"), "image-layer": ("shell",),
}
# calm.py measures a boundary as part of its element; in a map it is a key of its own.
ACCENT_ROLES = {**calm.ACCENT_ROLES, "main-action-boundary": (calm.BOUNDARY,)}
CORAL_ROLES = ("control", "code", "state", "state-text", "terminal")                        # rule 7
VALUE_ROLES = ("radius", "duration", "ease", "spring", "opacity", "blur", "offset", "effect", "font", "size", "leading", "width", "setting")
# Level → the check of validate.py that holds its minimum. Each category (dark, light) has its own.
LEVELS = {"ink": "ink on surfaces", "body": "body on surfaces", "subtle": "subtle on surfaces", "faint": "faint on surfaces",
          "control": "control on surfaces", "code": "code on code surfaces", "accent-text": "accent-text on raised",
          "focus": "accent-focus on surfaces", "marker": "semantic on surfaces and edge",
          "on-accent": "on-accent on accent/pressed", "chip-label": "chip label on accent-text"}
MEASURED = {"text": TEXT, "icon": TEXT, "code": ("code", "faint", "subtle", "body", "ink"), "state": ("marker",),
            "state-text": ("accent-text", "faint"), "control": ("control",), "on-accent": ("on-accent",),
            "chip-label": ("chip-label",), "link": ("accent-text",), "match": ("accent-text",),
            "focus-ring": ("focus",), "active-indicator": ("focus",), "cursor": ("focus",), "emblem": ("focus",),
            "progress": ("focus",), "main-action-boundary": ("focus",)}
TEXT_ON_EDGE = ("ink", "body", "subtle")          # the levels an Edge fill holds, all with Subtle's minimum there (color.md §12.3)
HOLES = ("{{", "}}")                              # an output whose target uses them itself names others in `holes`
LITERAL = re.compile(r"(?<![\w&])#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|\b0x[0-9a-f]{6,8}\b|(?<![\w#])[0-9a-f]{6}(?:[0-9a-f]{2})?\b"
                     r"|\b(?:rgb|hsl|hwb|lab|lch|oklab|oklch)a?\(|(?<=[\"'])(?:black|white)(?=[\"'](?!\s*[:=]))", re.I)       # as a value; as a key it only names a slot


class PortError(ValueError):
    """The port cannot be read, so nothing can be measured on it."""


def need(cond, msg):
    if not cond:
        raise PortError(msg)


def load_json(path):
    need(path.exists(), f"{path.name} is missing")
    try:
        return json.loads(path.read_text())
    except ValueError as e:
        raise PortError(f"{path.name}: {e}") from e


class Port:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.meta, self.inventory, self.map = (load_json(self.dir / f"{n}.json") for n in ("port", "inventory", "map"))
        self.files = {n: json.loads((ROOT / n / "twilight.json").read_text()) for n in VALUES}
        self.P = self.files["palette"]["flavors"]
        for field in ("target", "name", "version", "target-version", "twilight", "flavors", "naming", "sources", "outputs"):
            need(self.meta.get(field), f"port.json: {field} is missing")
        need(set(self.meta["flavors"]) <= set(self.P), f"port.json: flavors must be among {', '.join(self.P)}")
        need(self.meta["naming"] in ("flavor", "single"), "port.json: naming is \"flavor\" or \"single\" (color.md §12.5)")
        self.flavors = self.meta["flavors"]
        self.keys = {x["key"]: x for x in self.inventory["keys"]}
        need(len(self.keys) == len(self.inventory["keys"]), "inventory.json: a key is listed twice")
        self.entries = self.map["entries"]
        for i, e in enumerate(self.entries):
            need(isinstance(e.get("keys"), list) and e["keys"], f"map.json: entry {i} has no keys")
        self.computed = {x.get("name"): x for x in self.map.get("computed", [])}
        need(None not in self.computed and len(self.computed) == len(self.map.get("computed", [])), "map.json: every color in `computed` needs a name of its own")
        self.by_key = {key: e for e in self.entries for key in e["keys"]}
        # Entries that replace those of the map in the outputs that name their group.
        self.overrides = self.map.get("overrides", {})
        for o in self.meta["outputs"]:
            need(o.get("overrides") is None or o["overrides"] in self.overrides, f"{o['template']}: map.json has no overrides called {o.get('overrides')}")
        for group, entries in self.overrides.items():
            need(all(isinstance(e.get("keys"), list) and e["keys"] for e in entries), f"map.json: an entry of overrides {group} has no keys")
            need(any(o.get("overrides") == group for o in self.meta["outputs"]), f"map.json: no output uses the overrides {group}")
        self.all_entries = [*self.entries, *(e for entries in self.overrides.values() for e in entries)]

    def keys_of(self, o):
        """key → entry, as one output writes it."""
        return {**self.by_key, **{key: e for e in self.overrides.get(o.get("overrides"), []) for key in e["keys"]}}

    def category(self, f):
        return k.FLAVORS[f]["category"]


# Values ---------------------------------------------------------------------------------
def per_flavor(value, f):
    return value.get(f) if isinstance(value, dict) else value


def one_accent(port, e):
    """Whether the target has a single accent for the keys of this entry: in all of it, or in the keys `one-accent` lists."""
    x = port.meta.get("one-accent", False)
    return any(key in x for key in e["keys"]) if isinstance(x, list) else bool(x)


def token(name, F):
    """The hex of a color token: a name calm.py knows, `ansi.N`, `scale.sequential.N` or `scale.diverging.N` (from 0)."""
    if not isinstance(name, str):
        return None
    head, _, rest = name.partition(".")
    try:
        if head == "ansi":
            return F["ansi"][int(rest)]
        if head == "scale":
            kind, i = rest.split(".")
            return F["scales"][kind][int(i)]
        return calm.color(name, F)
    except (KeyError, IndexError, ValueError):
        return None


def lookup(port, ref):
    """`shape:radius.floating`: a value of shape/twilight.json, by its path."""
    file, _, path = ref.partition(":")
    x = port.files.get(file)
    if file == "palette" or x is None:
        return None
    for part in path.split("."):
        x = x.get(part) if isinstance(x, dict) else None
    return None if isinstance(x, dict) else x


def opacity(e, F):
    a = e.get("opacity", 1)
    return F["alpha"].get(a) if isinstance(a, str) else a


def as_color(hx, a, fmt):
    r, g, b = (hx[i:i + 2] for i in (1, 3, 5))
    R, G, B = (int(x, 16) for x in (r, g, b))
    return fmt.format(r=r, g=g, b=b, a=f"{round(a * 255):02x}", R=R, G=G, B=B, A=f"{a:g}",
                      fr=f"{R / 255:.6g}", fg=f"{G / 255:.6g}", fb=f"{B / 255:.6g}")


def rendered(port, e, f):
    """The text one entry writes in a file of flavor `f`."""
    F = port.P[f]
    if "literal" in e:
        x = per_flavor(e["literal"], f)
        return json.dumps(x) if isinstance(x, (bool, list)) or x is None else str(x)
    value = per_flavor(e.get("value"), f)
    if e["role"] in VALUE_ROLES:
        x = lookup(port, value) if isinstance(value, str) else None
        if x is None:
            raise PortError(f"{e['keys'][0]}: {value!r} is not a value of the system")
        if isinstance(x, (int, float)):
            x = round(x * e.get("times", 1) + e.get("plus", 0), 6)
            x = f"{x:g}"
        elif isinstance(x, list):
            x = e.get("join", ", ").join(f"{n:g}" for n in x)
        return e.get("format", "{v}").format(v=x)
    a = opacity(e, F)
    hexes = [token(x, F) for x in (value if isinstance(value, list) else [value])]
    if None in hexes or a is None:
        raise PortError(f"{e['keys'][0]}: {value!r} is not a color token of {f}")
    fmt = e.get("format") or (port.meta.get("alpha-format") if a != 1 else None) or port.meta.get("color-format", "#{r}{g}{b}")
    return e.get("join", ", ").join(as_color(h, a, fmt) for h in hexes)


def theme_name(port, f):
    return f"Twilight {f.capitalize()}" if f and port.meta["naming"] == "flavor" else "Twilight"


def special(port, name, f):
    return {"@name": theme_name(port, f), "@flavor": f or "", "@version": port.meta["version"],
            "@twilight": port.meta["twilight"], "@category": port.category(f) if f else ""}.get(name)


def holes(o):
    """The pattern of a hole in one output: `{{key}}`, or the marks it names."""
    marks = o.get("holes", HOLES)
    need(isinstance(marks, (list, tuple)) and len(marks) == 2 and all(isinstance(x, str) and x for x in marks),
         f"{o['template']}: `holes` is the mark that opens a hole and the one that closes it")
    start, end = map(re.escape, marks)
    return re.compile(rf"{start}\s*(?:(\w+)\|)?(.+?)\s*{end}")


def fill(port, template, flavor, pattern, by_key):
    """A template with every hole filled. `{{key}}` is the flavor of the file; `{{dusk|key}}` names one."""
    def hole(m):
        named, key = m.groups()
        need(not (named and flavor), f"{{{{{named}|{key}}}}} names a flavor in a file of one flavor")
        need(named is None or named in port.flavors, f"{named} is not a flavor of this port")
        f = named or flavor
        if key.startswith("@"):
            x = special(port, key, f)
            need(x is not None, f"unknown placeholder {key}")
            return x
        e = by_key.get(key)
        need(e and e.get("status") == "assigned", f"the template fills {key}, which the map does not assign")
        out = {rendered(port, e, x) for x in ([f] if f else port.flavors)}
        need(len(out) == 1, f"{{{{{key}}}}} differs between flavors; name one: {{{{{port.flavors[0]}|{key}}}}}")
        return out.pop()
    return pattern.sub(hole, template)


def outputs(port):
    """Every generated theme file, as path → (text, its output record, its flavor or None)."""
    out = {}
    for o in port.meta["outputs"]:
        template = port.dir / o["template"]
        need(template.exists(), f"{o['template']} is missing")
        for f in port.flavors if "{flavor}" in o["path"] else [None]:
            out[o["path"].replace("{flavor}", f or "")] = (fill(port, template.read_text(), f, holes(o), port.keys_of(o)), o, f)
    return out


# Measurements ------------------------------------------------------------------------------
def surface(port, name, f):
    """The hex under a foreground: a token, `key:NAME`, the final color of another key of the map, or `computed:NAME`."""
    if name.startswith("computed:"):
        return (port.computed.get(name[9:], {}).get("renders") or {}).get(f)
    if not name.startswith("key:"):
        return token(name, port.P[f])
    e = port.by_key.get(name[4:], {})
    return (e.get("renders") or {}).get(f) or token(per_flavor(e.get("result") or e.get("value"), f), port.P[f])


def contrasts(port):
    """Every declared foreground on every surface it appears on: (key, flavor, surface, ratio, minimum, verdict)."""
    out = []
    for e in port.all_entries:
        if e.get("status") != "assigned" or not e.get("level") or not e.get("on"):
            continue
        for f in port.flavors:
            F, mins = port.P[f], v.MINIMUMS[port.category(f)]
            level = per_flavor(e["level"], f)
            if level not in LEVELS:
                continue
            fg = (e.get("renders") or {}).get(f) or token(per_flavor(e.get("result") or e.get("value"), f), F)
            low = mins[LEVELS[level]]
            for s in per_flavor(e["on"], f):
                bg = surface(port, s, f)
                if not fg or not bg:
                    out.append((e["keys"][0], f, s, None, low, "unknown"))
                    continue
                ratio = k.contrast(fg, bg)
                least = mins["subtle on edge"] if bg == F["neutrals"]["edge"] and level in TEXT_ON_EDGE else low
                # Pairs a port cannot improve. On a transient state the system guarantees the text levels, Control and
                # Afterglow's variants, not code or semantic text (color.md §9). The letter under the cursor is a limit too
                # ("What the accent does not change").
                semantic = [F["accents"][c]["accent-text"] for c in v.SEMANTIC]
                transient = bg in [F["states"][x] for x in v.TRANSIENT] and k.contrast(fg, F["neutrals"]["canvas"]) >= low \
                    and (level == "code" or fg in semantic)
                cursor = (fg, bg) == tuple(token(x, F) for x in ("on-accent", "accent-focus"))
                out.append((e["keys"][0], f, s, ratio, least, "ok" if ratio >= least else "inherited" if transient or cursor else "low"))
    return out


# Reading back the generated files --------------------------------------------------------------
def leaves(x, path=""):
    if isinstance(x, dict):
        for key, y in x.items():
            yield from leaves(y, f"{path}.{key}" if path else key)
    elif isinstance(x, list):
        for i, y in enumerate(x):
            yield from leaves(y, f"{path}[{i}]")
    else:
        yield path, json.dumps(x) if isinstance(x, bool) or x is None else f"{x:g}" if isinstance(x, float) else str(x)


def read_lines(text, o):
    """`key<separator>value` lines, with `[section]` headers. A key that repeats gets an index: `palette[3]`.
    So do the parts of a value named in `split`: `cursor=TEXT CURSOR` is `cursor[0]` and `cursor[1]`."""
    pairs, section = [], ""
    sep, comment = re.compile(o.get("separator", r"\s*=\s*")), o.get("comment", "#")
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(comment):
            continue
        if m := re.fullmatch(r"\[(.+)\]", line):
            section = m.group(1) + "."
        elif len(kv := sep.split(line, maxsplit=1)) == 2:
            pairs.append((section + kv[0], kv[1].rstrip(";").strip("\"'")))
        else:
            pairs.append((section + line, ""))
    pairs = [(f"{n}[{i}]" if n in o.get("split", ()) else n, x) for n, y in pairs
             for i, x in enumerate(y.split() if n in o.get("split", ()) else [y])]
    names, seen, out = [p for p, _ in pairs], {}, []
    for name, value in pairs:
        if names.count(name) > 1:
            seen[name] = seen.get(name, -1) + 1
            name = f"{name}[{seen[name]}]"
        out.append((name, value))
    return out


def read_back(text, o):
    fmt = o.get("format", "text")
    try:
        if fmt == "json":
            return dict(leaves(json.loads(text)))
        if fmt == "toml":
            return dict(leaves(tomllib.loads(text)))
    except ValueError as e:
        raise PortError(f"{o['path']}: the generated file is not valid {fmt}: {e}") from e
    return dict(read_lines(text, o)) if fmt == "lines" else None


def check_files(port, errs, notes):
    """The files against the build, and every key they hold against the inventory and the map."""
    built, placed, opaque = outputs(port), set(), []
    for path, (text, o, flavor) in built.items():
        on_disk = port.dir / path
        if not on_disk.exists():
            errs.append(f"{path} is missing (run port.py build)")
        elif on_disk.read_text() != text:
            no = next((i for i, (a, b) in enumerate(zip(on_disk.read_text().split("\n"), text.split("\n")), 1) if a != b), "end")
            errs.append(f"{path}:{no}: differs from the map and the current values (run port.py build)")
        got = read_back(text, o)
        if got is None:
            opaque.append(path)
            placed |= {m[1] for m in holes(o).findall((port.dir / o["template"]).read_text())}
            continue
        by_key = port.keys_of(o)
        fixed, by_path = o.get("fixed", {}), {x.get("path", key): key for key, x in port.keys.items()}
        for leaf, value in got.items():
            f = flavor
            for name, prefix in o.get("variants", {}).items():
                if leaf.startswith(prefix):
                    f, leaf = name, leaf[len(prefix):].lstrip(".")
                    break
            if leaf in fixed:
                continue
            key = by_path.get(leaf)
            e = by_key.get(key, {})
            if key is None:
                errs.append(f"{path}: {leaf} is not in the inventory, so the target may not know it")
            elif e.get("status") != "assigned":
                errs.append(f"{path}: {leaf} is written, but the map does not assign it")
            else:
                placed.add(key)
                want = {rendered(port, e, x) for x in ([f] if f else port.flavors)}
                if value not in {w.strip("\"'") for w in want}:
                    errs.append(f"{path}: {leaf} is {value}, the map gives {' or '.join(sorted(want))}")
    for o in port.meta["outputs"]:
        for no, line in enumerate((port.dir / o["template"]).read_text().splitlines(), 1):
            for m in LITERAL.finditer(holes(o).sub("", line)):
                if m.group(0) not in o.get("literals", {}):
                    pure = " (pure black or white)" if re.fullmatch(r"(#|0x)?(0{3,8}|f{3,8})|black|white", m.group(0), re.I) else ""
                    errs.append(f"{o['template']}:{no}: {m.group(0)} is a color written by hand{pure}, not a token of the map")
    errs += [f"{key} is assigned in the map but no file writes it" for key, e in port.by_key.items()
             if e.get("status") == "assigned" and key in port.keys and key not in placed]
    if opaque:
        notes.append(f"unknown keys are not detected in {', '.join(opaque)}: check them with the target itself")


# Rules on the map -------------------------------------------------------------------------------
def anchors(path):
    out = set()
    for line in path.read_text().splitlines():
        if m := re.match(r"#{1,6} (.+)", line):
            out.add(re.sub(r"[^\w\- ]", "", m.group(1).strip().lower()).replace(" ", "-"))
    return out


def check_rule(rule):
    file, _, anchor = str(rule or "").partition("#")
    path = ROOT / "docs" / "design-system" / file
    return bool(file) and path.is_file() and (not anchor or anchor in anchors(path))


def check_color(port, e, errs):
    what, role = e["keys"][0], e["role"]
    for f in port.flavors:
        F = port.P[f]
        value = per_flavor(e.get("value"), f)
        ends = value if isinstance(value, list) else [value]
        if len(set(map(str, ends))) > 1:
            errs.append(f"{what}, {f}: a gradient from {' to '.join(map(str, ends))}; both ends take one token (color.md §12.5)")
        for t in ends:
            hx = token(t, F)
            if hx is None:
                pure = " (pure black or white)" if str(t).lower() in ("#000000", "#ffffff", "#000", "#fff") else ""
                errs.append(f"{what}, {f}: {t!r} is not a color token{pure}")
                continue
            accent = t in calm.FAMILY or t == "afterglow"
            if role in ACCENT_ROLES:
                ok = (calm.ONE_ACCENT,) if one_accent(port, e) else ACCENT_ROLES[role]
                if t not in ok:
                    errs.append(f"{what}, {f}: {role} takes {' or '.join(ok)}, not {t}")
            elif accent:
                errs.append(f"{what}, {f}: the accent never goes on {role} (color.md §5)")
            elif role == "terminal" and not t.startswith("ansi.") or role == "scale" and not t.startswith("scale."):
                errs.append(f"{what}, {f}: {role} takes a {'terminal color' if role == 'terminal' else 'step of a scale'}, not {t}")
            elif COLOR_ROLES[role] and t not in COLOR_ROLES[role]:
                errs.append(f"{what}, {f}: {role} does not take {t}; that would borrow a color from another role")
            if t.startswith("coral") and role not in CORAL_ROLES:
                errs.append(f"{what}, {f}: Coral only means danger (color.md rule 7)")
        a = e.get("opacity", 1)
        if role in ("shadow", "image-layer"):
            if a != role:
                errs.append(f"{what}, {f}: {role} takes the opacity named {role}")
        elif a != 1 and not (a == "disabled" and value == "body"):
            top, under, want = (token(x, F) for x in (value if isinstance(value, str) else None, e.get("over"), e.get("result")))
            if not (top and under and want):
                errs.append(f"{what}, {f}: opacity {a} needs `over` and `result`, tokens, so the blend is a solid token (rule 14)")
            else:
                got = k.over(top, under, opacity(e, F))
                if max(abs(int(got[i:i + 2], 16) - int(want[i:i + 2], 16)) for i in (1, 3, 5)) > 1:
                    errs.append(f"{what}, {f}: {value} at {a} over {e['over']} gives {got}, not {e['result']} {want}")
        final = (e.get("renders") or {}).get(f)
        if final:
            if not e.get("evidence"):
                errs.append(f"{what}: `renders` needs `evidence`: the formula in the source, or the capture it was read from")
            if final.lower() in ("#000000", "#ffffff"):
                errs.append(f"{what}, {f}: the target draws {final}, pure black or white")
            known = {h.lower() for h in v.all_hexes(F)}
            if final.lower() not in known and not e.get("limit"):
                errs.append(f"{what}, {f}: the target draws {final}, not a token; change the input or declare a `limit`")
    if role in MEASURED:
        levels = {per_flavor(e.get("level"), f) for f in port.flavors}
        if not e.get("on") or not levels <= set(MEASURED[role]):
            errs.append(f"{what}: {role} needs `on`, the surfaces it appears on, and a `level` among {', '.join(MEASURED[role])}")
        if role == "text" and "control" in levels and not str(e.get("function", "")).endswith("disabled"):
            errs.append(f"{what}: text at the Control level is only for disabled items (color.md §12.3)")


def check_value(port, e, errs, notes):
    """Radii, durations and the rest: a value of the system, 0 where the rules give none, or a declared limit."""
    what, role = e["keys"][0], e["role"]
    if "literal" not in e:
        if not isinstance(e.get("value"), str) or lookup(port, e["value"]) is None:
            errs.append(f"{what}: {e.get('value')!r} is not a value of the system")
        else:
            file, _, path = e["value"].partition(":")
            want = {"radius": ("shape", "radius."), "duration": ("motion", "duration."), "ease": ("motion", "ease."),
                    "font": ("typography", "fonts."), "size": ("typography", ""), "leading": ("typography", "leading."), "blur": ("shape", "shadow.blur"),
                    "offset": ("shape", "shadow.offset"), "width": ("shape", ("line.", "ring."))}.get(role)
            if want is None or file != want[0] or not path.startswith(want[1]):
                errs.append(f"{what}: {role} does not take {e['value']}")
            if role != "radius" and e.get("plus"):
                errs.append(f"{what}: only the radius of a ring or a nested region adds a distance (shape.md §3, §4)")
        return
    x = e["literal"]
    free = {"radius": x == 0, "duration": x == 0, "blur": x == 0, "offset": x == 0, "width": x == 0, "opacity": x == 1,
            "spring": isinstance(x, (int, float)) and x >= v.MOTION_LIMITS["damping ratio"]}.get(role)
    if free is False and not e.get("limit"):
        errs.append(f"{what}: {role} {x} is not in the system; use its value, or declare in `limit` why the target cannot take it")
    if role in ("ease", "font", "size", "leading") and not e.get("limit"):
        errs.append(f"{what}: {role} has a value in the system; a literal needs a `limit`")


def check_map(port, errs, notes):
    seen = [key for e in port.entries for key in e["keys"]]
    errs += [f"{key} is in the inventory but not in the map" for key in port.keys if key not in seen]
    errs += [f"{key} is in the map but not in the inventory" for key in dict.fromkeys(seen) if key not in port.keys]
    errs += [f"{key} is mapped {seen.count(key)} times" for key in dict.fromkeys(seen) if seen.count(key) > 1]
    for group, entries in port.overrides.items():
        again = [key for e in entries for key in e["keys"]]
        errs += [f"overrides {group}: {key} is listed {again.count(key)} times" for key in dict.fromkeys(again) if again.count(key) > 1]
        errs += [f"overrides {group}: {key} is not assigned in the map, so there is nothing to replace" for key in dict.fromkeys(again)
                 if port.by_key.get(key, {}).get("status") != "assigned"]
        errs += [f"overrides {group}: {e['keys'][0]}: an override is assigned" for e in entries if e.get("status") != "assigned"]
    single = port.meta.get("one-accent")
    errs += [f"port.json: one-accent names {key}, which the map does not assign" for key in (single if isinstance(single, list) else [])
             if port.by_key.get(key, {}).get("status") != "assigned"]
    for e in port.all_entries:
        what, status = e["keys"][0], e.get("status")
        if status not in STATUS:
            errs.append(f"{what}: status is one of {', '.join(STATUS)}")
            continue
        if status != "assigned":
            if not e.get("reason"):
                errs.append(f"{what}: {status} without a reason")
            if status == "unresolved":
                notes.append(f"unresolved: {', '.join(e['keys'])}: {e.get('reason')}")
            continue
        if e.get("role") not in (*COLOR_ROLES, *ACCENT_ROLES, *VALUE_ROLES):
            errs.append(f"{what}: unknown role {e.get('role')!r}")
            continue
        if not e.get("function"):
            errs.append(f"{what}: what does it do? `function` is missing")
        elif e["function"] not in FUNCTIONS:
            notes.append(f"{what}: {e['function']} is not in functions.json; add it there if other targets can have it")
        if not check_rule(e.get("rule")):
            errs.append(f"{what}: rule {e.get('rule')!r} is not a section of docs/design-system")
        if e["role"] in VALUE_ROLES:
            check_value(port, e, errs, notes)
        elif "literal" in e:
            errs.append(f"{what}: a color is a token, never a literal")
        else:
            check_color(port, e, errs)


def inherited(port):
    """The pairs the palette leaves below their level, one line for each flavor and surface."""
    groups = {}
    for key, f, s, ratio, low, verdict in contrasts(port):
        if verdict == "inherited":
            groups.setdefault((f, s), []).append(f"{key} {ratio:.2f}" + (f" of {low:.2f}" if ratio < low - 0.005 else f" (just under {low:.2f})"))
    return [f"{f} on {s}: {', '.join(x)}" for (f, s), x in groups.items()]


def check_computed(port, errs, notes):
    """The colors no key sets. A key that breaks a minimum has an input to change; these do not, so `limit` declares them."""
    for name, c in port.computed.items():
        what, limit = f"computed {name}", c.get("limit")
        renders = c.get("renders") or {}
        bad = [f for f in port.flavors if not re.fullmatch(r"#[0-9a-f]{6}", str(renders.get(f)))]
        if bad or not c.get("evidence"):
            errs.append(f"{what}: needs `renders`, a #rrggbb for each flavor, and `evidence`")
            continue
        if bool(c.get("on")) != bool(c.get("level")):
            errs.append(f"{what}: `on` and `level` go together")
            continue
        for f in port.flavors:
            hx, F, mins = renders[f], port.P[f], v.MINIMUMS[port.category(f)]
            if hx not in {h.lower() for h in v.all_hexes(F)} and not limit:
                errs.append(f"{what}, {f}: the target draws {hx}, not a token; declare a `limit`")
            for s in c.get("on", []):
                bg, level = surface(port, s, f), per_flavor(c["level"], f)
                if not bg or level not in LEVELS:
                    errs.append(f"{what}, {f}: {level!r} on {s} cannot be measured")
                    continue
                ratio, low = k.contrast(hx, bg), mins[LEVELS[level]]
                if ratio < low:
                    (notes if limit else errs).append(f"{what}, {f}: {ratio:.2f}:1 on {s}, its level needs {low:.2f}"
                                                      + (f" (limit of the target: {limit})" if limit else ""))


def check_contrast(port, errs, notes):
    for key, f, s, ratio, low, verdict in contrasts(port):
        if verdict == "unknown":
            errs.append(f"{key}, {f}: {s} is not a surface that can be measured")
        elif verdict == "low":
            errs.append(f"{key}, {f}: {ratio:.2f}:1 on {s}, its level needs {low:.2f}")
    notes += [f"inherited limit, {x}" for x in inherited(port)]


def check_documents(port, errs, notes):
    m = port.meta
    ids = [s.get("id") for s in m["sources"]]
    for s in m["sources"]:
        if s.get("kind") not in SOURCE_KINDS or not s.get("ref") or not s.get("version") \
                or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(s.get("consulted"))):
            errs.append(f"port.json: source {s.get('id')} needs kind ({', '.join(SOURCE_KINDS)}), ref, version and consulted (YYYY-MM-DD)")
    errs += [f"inventory.json: {key} names no source of port.json" for key, x in port.keys.items() if x.get("source") not in ids]
    errs += [f"inventory.json: {key} does not say where it acts" for key, x in port.keys.items() if not x.get("acts")]
    if port.inventory.get("target-version") != m["target-version"]:
        errs.append("inventory.json and port.json name different versions of the target")
    readme, log = (port.dir / n for n in ("README.md", "CHANGELOG.md"))
    text = readme.read_text() if readme.exists() else ""
    errs += [f"README.md: no section {s}" for s in README_SECTIONS if not re.search(rf"^## {s}\b", text, re.M)]
    errs += [f"README.md does not state {n} {m[n]}" for n in ("version", "target-version", "twilight") if m[n] not in text]
    found = re.search(r"^## (\d+\.\d+\.\d+)", log.read_text() if log.exists() else "", re.M)
    if not found or found.group(1) != m["version"]:
        errs.append(f"CHANGELOG.md: its latest version is not {m['version']}")
    current = port.files["palette"]["version"]
    if m["twilight"] != current:
        notes.append(f"built from Twilight Theme {m['twilight']}, the repository is at {current}: if check passes, only port.json has to change")


def check_screens(port, errs, notes):
    """screens/ against calm.py and interface.py."""
    paths = sorted((port.dir / "screens").glob("*.json"))
    if not paths:
        notes.append("screens/ is empty: accent amount, corners and movement were not measured")
    read = lambda p: Path(p).read_text()  # noqa: E731
    for path in paths:
        try:
            raw = load_json(path)
            if "motions" in raw or "elements" in raw:
                tokens = v.interface_tokens(lambda p: read(ROOT / p), port.P)
                found = {("", rule, msg) for rule, msg in interface.check(raw, tokens, v.MOTION_LIMITS)}
            else:
                found = {(f", {f}", rule, msg) for f in port.flavors
                         for rule, msg in calm.check(calm.load(read, str(path)), port.P[f], v.CALM_LIMITS)}
        except (ValueError, KeyError, TypeError, OSError) as e:
            errs.append(f"screens/{path.name}: cannot be read: {e!r}")
            continue
        if "views" in raw and not isinstance(port.meta.get("one-accent"), list) and (raw.get("accents") == "one") != bool(port.meta.get("one-accent")):
            errs.append(f"screens/{path.name}: \"accents\": \"one\" goes with one-accent in port.json, both or neither")
        forced = (port.meta.get("screen-limits") or {}).get(path.name, {})         # {"radius: save-button": "why"}
        used = set()
        for f, rule, msg in sorted(found):
            why = next((x for x in forced if forced[x] and ": " in x and f"{rule}: {msg}".startswith(x + ":")), None)
            used.add(why)
            (notes if why else errs).append(f"screens/{path.name}{f}: {rule}: {msg}" + (f" (limit of the target: {forced[why]})" if why else ""))
        errs += [f"port.json: screen-limits names {x!r} in {path.name}, which breaks nothing" for x in sorted(set(forced) - used)]


def check_peers(port, notes):
    """The same function takes the same role and value in every port, unless one declares a limit."""
    # A literal is written in the target's own terms (1, "opaque"), so it is not compared.
    pick = lambda e: (e.get("role"), json.dumps(e.get("value"), sort_keys=True))  # noqa: E731
    mine = {e["function"]: e for e in port.entries if e.get("status") == "assigned" and e.get("function") and "value" in e and not e.get("limit")}
    for other in sorted((ROOT / "ports").glob("*/map.json")):
        if other.parent.resolve() == port.dir.resolve():
            continue
        for e in load_json(other)["entries"]:
            m = mine.get(e.get("function"))
            if m and e.get("status") == "assigned" and "value" in e and not e.get("limit") and pick(e) != pick(m):
                notes.append(f"{e['function']} is {' '.join(pick(m))} here and {' '.join(pick(e))} in {other.parent.name}: the rules decide which is right")


# The map as a table --------------------------------------------------------------------------------
def map_document(port):
    cell = lambda x: str(x).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    def show(e):
        x = e.get("value", e.get("literal"))
        x = ", ".join(f"{f}: {y}" for f, y in x.items()) if isinstance(x, dict) else json.dumps(x) if not isinstance(x, str) else x
        extra = [f"opacity {e['opacity']}"] if "opacity" in e else []
        extra += [f"+ {e['plus']}"] if e.get("plus") else []
        # A value such as `[$x]($style)` reads as a link to a checker that does not skip code, so its brackets are entities.
        shown = f"<code>{html.escape(x).replace('](', ']&#40;')}</code>" if "](" in x else f"`{x}`"
        return shown + (f" ({', '.join(extra)})" if extra else "")
    def rule(e):
        file, _, anchor = e["rule"].partition("#")
        up = "../" * len(port.dir.resolve().relative_to(ROOT).parts) if port.dir.resolve().is_relative_to(ROOT) else ""
        return f"[{file}{' ' + anchor.split('-')[0] if anchor else ''}]({up}docs/design-system/{e['rule']})"
    by = {s: [e for e in port.entries if e.get("status") == s] for s in STATUS}
    count = {s: sum(len(e["keys"]) for e in by[s]) for s in STATUS}
    out = [f"# {port.meta['name']}: map", "", "Generated by `port.py build` from `map.json`. Do not edit by hand.", "",
           f"{len(port.keys)} keys: {count['assigned']} assigned, {count['omitted']} omitted, {count['unresolved']} unresolved.", "",
           "## Assigned", "", "| Key | Function | Role | Value | Rule |", "| --- | --- | --- | --- | --- |"]
    row = lambda e: f"| {cell(', '.join(f'`{x}`' for x in e['keys']))} | {cell(e['function'])} | {e['role']} | {cell(show(e))} | {rule(e)} |"  # noqa: E731
    out += [row(e) for e in by["assigned"]]
    for group, entries in port.overrides.items():
        files = ", ".join(f"`{o['path']}`" for o in port.meta["outputs"] if o.get("overrides") == group)
        out += ["", f"## Only in {files}", "", "The rest is as above.", "", "| Key | Function | Role | Value | Rule |", "| --- | --- | --- | --- | --- |"]
        out += [row(e) for e in entries]
    for s in ("omitted", "unresolved"):
        out += ["", f"## {s.capitalize()}", ""] + (["| Key | Reason |", "| --- | --- |"] if by[s] else ["None."])
        out += [f"| {cell(', '.join(f'`{x}`' for x in e['keys']))} | {cell(e['reason'])} |" for e in by[s]]
    if port.computed:
        out += ["", "## Computed by the target", "", "| Color | How | " + " | ".join(f.capitalize() for f in port.flavors) + " | Contrast |",
                "| --- | --- |" + " --- |" * (len(port.flavors) + 1)]
        for name, c in port.computed.items():
            ratios = [f"{s}: " + ", ".join(f"{k.contrast(c['renders'][f], surface(port, s, f)):.2f}" for f in port.flavors) for s in c.get("on", [])]
            out.append(f"| {cell(name)} | {cell(c['evidence'])} | " + " | ".join(f"`{c['renders'][f]}`" for f in port.flavors) + f" | {cell('; '.join(ratios) or '–')} |")
    notes = [f"`{e['keys'][0]}`: {e['limit']}" for e in port.all_entries if e.get("status") == "assigned" and e.get("limit")]
    said = {}
    for name, c in port.computed.items():
        if c.get("limit"):
            said.setdefault(c["limit"], []).append(name)
    notes += [f"{', '.join(names)}: {limit}" for limit, names in said.items()]
    notes += [f"Below their level, which the palette sets and not the port, {x}" for x in inherited(port)]
    out += ["", "## Limits", ""] + ([f"- {cell(x)}" for x in notes] or ["None."])
    return "\n".join(out) + "\n"


# Entry points ----------------------------------------------------------------------------------------
def build(folder):
    port = Port(folder)
    errs = []
    check_map(port, errs, [])                       # a file is never written from a map that breaks a rule
    check_computed(port, errs, [])
    need(not errs, "the map has errors, nothing was written:\n  - " + "\n  - ".join(errs))
    files = {**{p: text for p, (text, _, _) in outputs(port).items()}, "MAP.md": map_document(port)}
    for path, text in files.items():
        (port.dir / path).parent.mkdir(parents=True, exist_ok=True)
        (port.dir / path).write_text(text)
    return list(files)


def check(folder):
    """(errors, notes) of a port. Errors fail; notes are limits and open points that its README has to state."""
    port, errs, notes = Port(folder), [], []
    check_map(port, errs, notes)
    broken = bool(errs)
    check_contrast(port, errs, notes)
    check_computed(port, errs, notes)
    if broken:                                      # as in build: a map that breaks a rule gives no files to compare
        notes.append("the files were not checked: fix the map first")
    else:
        check_files(port, errs, notes)
        path = port.dir / "MAP.md"
        if not path.exists() or path.read_text() != map_document(port):
            errs.append("MAP.md differs from map.json (run port.py build)")
    check_documents(port, errs, notes)
    check_screens(port, errs, notes)
    check_peers(port, notes)
    return list(dict.fromkeys(errs)), list(dict.fromkeys(notes))


def diff(folder, new_path):
    port, new = Port(folder), {x["key"]: x for x in load_json(Path(new_path))["keys"]}
    gone, added = [x for x in port.keys if x not in new], [x for x in new if x not in port.keys]
    lines = []
    for old in list(gone):
        near = difflib.get_close_matches(old, added, 1, 0.75) or [a for a in added if new[a].get("acts") == port.keys[old].get("acts")][:1]
        if near:
            lines.append(f"renamed? {old} → {near[0]} (confirm it in a source)")
            gone.remove(old)
            added.remove(near[0])
    lines += [f"removed: {x} ({port.by_key.get(x, {}).get('function', 'not mapped')})" for x in gone] + [f"added: {x} ({new[x].get('acts')})" for x in added]
    lines += [f"changed: {x}: {field} was {port.keys[x].get(field)!r}, now {new[x].get(field)!r}"
              for x in new if x in port.keys for field in ("type", "acts", "path") if new[x].get(field) != port.keys[x].get(field)]
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("build").add_argument("port")
    c = sub.add_parser("check")
    c.add_argument("port", nargs="?")
    c.add_argument("--all", action="store_true", help="every port in ports/")
    d = sub.add_parser("diff")
    d.add_argument("port")
    d.add_argument("inventory")
    a = ap.parse_args()
    if a.do == "check" and bool(a.port) == a.all:
        ap.error("check takes one port, or --all")
    try:
        if a.do == "build":
            print("wrote", ", ".join(build(a.port)))
        elif a.do == "diff":
            print("\n".join(diff(a.port, a.inventory)) or "the inventories are the same")
        else:
            bad = False
            folders = sorted(p.parent for p in (ROOT / "ports").glob("*/port.json")) if a.all else [Path(a.port)]
            for folder in folders:
                errs, notes = check(folder)
                bad |= bool(errs)
                print("\n".join([f"{folder.name}: {'FAIL' if errs else 'pass'}"] + [f"  - {x}" for x in errs] + [f"  note: {x}" for x in notes]))
            if not folders:
                print("no ports")
            sys.exit(int(bad))
    except PortError as e:
        print(f"cannot read the port: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
