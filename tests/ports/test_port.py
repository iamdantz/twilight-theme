"""Checks of twilight-port's port.py on an invented target: a port that follows the rules passes, and each change
that breaks one is found. Every error port.py promises to find has a case here.

    .agents/skills/twilight-auditor/.venv/bin/python tests/ports/test_port.py
"""
import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/twilight-port/scripts"))
import port as p  # noqa: E402

VERSION = json.loads((ROOT / "palette/twilight.json").read_text())["version"]
REGIONS, ROWS, ACCENT = "color.md#121-regions-by-function", "color.md#123-neutral-controls-and-rows", "color.md#where-the-accent-goes"


def entry(key, function, role, value=None, rule=REGIONS, **more):
    return {"keys": [key], "status": "assigned", "function": function, "role": role, "rule": rule,
            **({"value": value} if value is not None else {}), **more}


ENTRIES = [
    entry("ui.background", "content.background", "surface", "canvas"),
    entry("ui.text", "content.text", "text", "body", level="body", on=["canvas", "selection"]),
    entry("ui.syntax", "code.string", "code", "grove", "color.md#7-syntax-roles", level="code", on=["canvas", "selection"]),
    entry("ui.focus", "focus.ring", "focus-ring", "accent-focus", ACCENT, level="focus", on=["canvas", "raised"]),
    entry("ui.button", "main-action.background", "main-action", "accent", ACCENT),
    entry("ui.shadow", "floating.shadow", "shadow", {"dusk": "shell", "dawn": "body"}, "color.md#11-rules", opacity="shadow"),
    entry("ui.radius", "radius.floating", "radius", "shape:radius.floating", "shape.md#2-corners"),
    entry("ui.fade", "motion.appear", "duration", "motion:duration.view", "motion.md#2-durations"),
    entry("ui.opacity", "opacity.surface", "opacity", None, "color.md#11-rules", literal=1),
    {"keys": ["ui.sparkle"], "status": "omitted", "reason": "A decoration without a function (motion.md §1)."},
]
SCREEN = {"name": "Sample", "geometry": "desktop", "size": [1280, 800], "views": [{"id": "window", "kind": "window", "elements": [
    {"id": "ring", "role": "focus-ring", "color": "accent-focus", "box": [10, 10, 100, 32], "stroke": 2},
    {"id": "save", "role": "main-action", "color": "accent", "boundary": "accent-focus", "box": [200, 10, 100, 32]}]}]}


class Sample:
    """The invented target, in a folder of its own. Change `meta`, `inventory` or `map`, then write, build, check."""

    def __init__(self, folder):
        self.dir = Path(folder) / "sample"
        self.meta = {"target": "sample", "name": "Sample", "version": "1.0.0", "target-version": "4.2", "twilight": VERSION,
                     "flavors": ["dusk", "dawn"], "naming": "flavor", "alpha-format": "#{r}{g}{b}{a}",
                     "sources": [{"id": "docs", "kind": "docs", "ref": "https://example.com/4.2", "version": "4.2", "consulted": "2026-12-28"}],
                     "outputs": [{"template": "template/theme.toml", "path": "themes/twilight-{flavor}.toml", "format": "toml",
                                  "fixed": {"name": "The name of the theme"}}]}
        self.map = {"entries": copy.deepcopy(ENTRIES)}
        self.inventory = {"target-version": "4.2", "keys": [{"key": e["keys"][0], "type": "any", "acts": "x", "source": "docs"} for e in ENTRIES]}
        self.template = 'name = "{{@name}}"\n[ui]\n' + "".join(
            f'{key[3:]} = ' + (f"{{{{{key}}}}}" if e["role"] in p.VALUE_ROLES else f'"{{{{{key}}}}}"') + "\n"
            for e in ENTRIES if e["status"] == "assigned" for key in e["keys"])
        self.readme = f"# Sample\n\n## Install\n\n## Coverage\n\n## Limits\n\n## Versions\n\n1.0.0, 4.2, {VERSION}\n\n## Sources\n"
        self.screen = copy.deepcopy(SCREEN)

    def entry(self, key):
        return next(e for e in self.map["entries"] if key in e["keys"])

    def write(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        for name in ("template", "screens"):
            (self.dir / name).mkdir(parents=True)
        for name in ("meta", "inventory", "map"):
            (self.dir / f"{'port' if name == 'meta' else name}.json").write_text(json.dumps(getattr(self, name)))
        (self.dir / self.meta["outputs"][0]["template"]).write_text(self.template)
        (self.dir / "README.md").write_text(self.readme)
        (self.dir / "CHANGELOG.md").write_text("# Changelog\n\n## 1.0.0\n")
        (self.dir / "screens/window.json").write_text(json.dumps(self.screen))


class PortTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s = Sample(self.tmp.name)

    def check(self, build=True):
        if build:
            self.s.write()
            try:
                p.build(self.s.dir)
            except p.PortError:
                pass                                        # a map with errors is not built; check still names them
        return p.check(self.s.dir)

    def fails(self, words, build=True):
        errs, _ = self.check(build)
        self.assertTrue(any(words in e for e in errs), f"no error says {words!r}: {errs}")

    def passes(self, words=""):
        errs, notes = self.check()
        self.assertEqual(errs, [])
        self.assertTrue(any(words in n for n in [*notes, ""]), f"no note says {words!r}: {notes}")

    def test_passes_and_reports_inherited_limits(self):
        errs, notes = self.check()
        self.assertEqual(errs, [])
        self.assertTrue(any("inherited limit, dawn on selection" in n and "ui.syntax 4.15 of 4.50" in n for n in notes))
        self.assertIn("Below their level", (self.s.dir / "MAP.md").read_text())
        self.assertIn('name = "Twilight Dusk"', (self.s.dir / "themes/twilight-dusk.toml").read_text())

    def test_not_a_token(self):
        self.s.entry("ui.background")["value"] = "#123456"
        self.fails("'#123456' is not a color token")

    def test_pure_black(self):
        self.s.entry("ui.background")["value"] = "#000000"
        self.fails("pure black or white")

    def test_color_typed_in_the_template(self):
        self.s.template = self.s.template.replace("{{ui.background}}", "#ffffff")
        self.fails("written by hand (pure black or white)")

    def test_mixed_flavors(self):
        self.s.template = self.s.template.replace("{{ui.text}}", "{{dawn|ui.text}}")
        self.s.write()
        with self.assertRaisesRegex(p.PortError, "names a flavor in a file of one flavor"):
            p.build(self.s.dir)

    def test_low_contrast(self):
        self.s.entry("ui.text").update(value="faint")
        self.fails("its level needs 10.89")

    def test_cursor_pair_named_by_the_rules(self):
        s = self.s
        s.entry("ui.focus").update(function="cursor", role="cursor", rule="color.md#what-the-accent-does-not-change")
        s.entry("ui.text").update(function="cursor.text", role="on-accent", value="on-accent", level="on-accent", on=["key:ui.focus"],
                                  rule="color.md#what-the-accent-does-not-change")
        self.passes("inherited limit, dawn on key:ui.focus: ui.text 4.26")

    def test_low_contrast_still_checks_the_files(self):
        self.s.entry("ui.syntax").update(on=["canvas", "edge"])
        self.s.write()
        p.build(self.s.dir)
        path = self.s.dir / "themes/twilight-dusk.toml"
        path.write_text(path.read_text().replace("fade", "fading"))
        errs = "\n".join(p.check(self.s.dir)[0])
        self.assertIn("its level needs", errs)
        self.assertIn("differs from the map", errs)

    def test_text_on_an_edge_fill(self):
        self.s.entry("ui.text")["on"] = ["edge"]
        self.passes()
        self.s.entry("ui.text").update(value="faint", level="faint")
        self.fails("ui.text, dusk:")

    def test_low_contrast_on_another_key(self):
        self.s.entry("ui.text").update(value="faint", level="faint", on=["edge"])
        self.fails("its level needs 4.50")

    def test_accent_variant(self):
        self.s.entry("ui.focus")["value"] = "accent"
        self.fails("focus-ring takes accent-focus, not accent")

    def test_accent_on_content(self):
        self.s.entry("ui.text")["value"] = "accent-text"
        self.fails("the accent never goes on text")

    def test_one_accent_target(self):
        self.s.entry("ui.button")["value"] = "accent-text"
        self.s.screen["views"][0]["elements"][1]["color"] = "accent-text"
        self.fails("main-action takes accent or accent-pressed, not accent-text")
        self.s.meta["one-accent"] = True
        self.fails("both or neither")
        self.s.screen["accents"] = "one"
        self.s.screen["views"][0]["elements"][0]["color"] = "accent-text"
        self.fails("focus-ring takes accent-text, not accent-focus")
        self.s.entry("ui.focus").update(value="accent-text")
        self.assertEqual(self.check()[0], [])

    def test_one_accent_only_in_some_keys(self):
        self.s.meta["one-accent"] = ["ui.button"]
        self.fails("main-action takes accent-text, not accent")
        self.s.entry("ui.button")["value"] = "accent-text"
        self.passes()                                           # the focus ring keeps accent-focus
        self.s.entry("ui.focus")["value"] = "accent-text"
        self.fails("focus-ring takes accent-focus, not accent-text")
        self.s.meta["one-accent"] = ["ui.ghost"]
        self.fails("one-accent names ui.ghost")

    def test_color_no_key_sets(self):
        mixed = {"name": "chosen row", "renders": {"dusk": "#604736", "dawn": "#c3ae9a"}, "evidence": "code: mix"}
        title = {"name": "its title", "renders": {"dusk": "#ffa871", "dawn": "#703400"}, "evidence": "code: moved",
                 "on": ["computed:chosen row"], "level": "accent-text", "limit": "The target mixes it"}
        self.s.map["computed"] = [mixed, title]
        self.fails("computed chosen row, dusk: the target draws #604736, not a token")
        mixed["limit"] = "The target mixes it"
        self.passes("computed its title, dusk: 4.52:1 on computed:chosen row, its level needs 7.00 (limit of the target")
        self.assertIn("## Computed by the target", (self.s.dir / "MAP.md").read_text())
        title["renders"] = {"dusk": "#ff944d", "dawn": "#994900"}   # tokens, still too low, and nobody says so
        del title["limit"]
        self.fails("computed its title, dusk:")
        title["on"] = ["computed:nothing"]
        self.fails("cannot be measured")
        del title["evidence"]
        self.fails("computed its title: needs `renders`")

    def test_list_separator(self):
        self.s.entry("ui.fade").update(function="motion.ease", role="ease", value="motion:ease.default", rule="motion.md#3-curve", join=" ")
        self.s.template = self.s.template.replace("{{ui.fade}}", '"{{ui.fade}}"')
        self.passes()
        self.assertIn('fade = "0 0 0.58 1"', (self.s.dir / "themes/twilight-dusk.toml").read_text())

    def test_overrides(self):
        first = self.s.meta["outputs"][0]
        self.s.meta["outputs"].append({**copy.deepcopy(first), "path": "themes/twilight-color-{flavor}.toml", "overrides": "color"})
        new = {**copy.deepcopy(self.s.entry("ui.syntax")), "value": "sky"}
        self.s.map["overrides"] = {"color": [new]}
        self.passes()
        read = lambda name: (self.s.dir / f"themes/{name}-dusk.toml").read_text()  # noqa: E731
        self.assertIn('syntax = "#99d086"', read("twilight"))
        self.assertIn('syntax = "#78aee6"', read("twilight-color"))
        self.assertIn("## Only in `themes/twilight-color-{flavor}.toml`", (self.s.dir / "MAP.md").read_text())
        new.update(value="accent")                                      # measured by the same rules
        self.fails("ui.syntax, dusk: the accent never goes on code")
        new.update(value="sky", keys=["ui.sparkle"])                    # omitted in the map
        self.fails("ui.sparkle is not assigned in the map")
        self.s.meta["outputs"].pop()
        self.s.write()
        with self.assertRaisesRegex(p.PortError, "no output uses the overrides color"):
            p.build(self.s.dir)

    def test_other_marks_for_holes(self):
        o = self.s.meta["outputs"][0]
        o["holes"] = ["<<", ">>"]
        o["fixed"]["hook"] = "The target fills it"
        self.s.template = 'hook = "{{ mode }}"\n' + self.s.template.replace("{{", "<<").replace("}}", ">>")
        self.passes()
        self.assertIn('hook = "{{ mode }}"', (self.s.dir / "themes/twilight-dusk.toml").read_text())
        o["holes"] = ["<<"]
        self.s.write()
        with self.assertRaisesRegex(p.PortError, "the mark that opens a hole"):
            p.build(self.s.dir)

    def test_slot_called_black(self):
        self.assertIsNone(p.LITERAL.search('"black": "{{terminal.black}}"'))
        self.assertIsNone(p.LITERAL.search("'white' = 1"))
        for line in ('"text": "black"', "color = 'white'", '["black", "white"]'):
            self.assertIsNotNone(p.LITERAL.search(line), line)

    def test_borrowed_color(self):
        self.s.entry("ui.background")["value"] = "selection"
        self.fails("would borrow a color from another role")

    def test_text_faded_to_control(self):
        self.s.entry("ui.text").update(value="control", level="control")
        self.fails("only for disabled items")

    def test_radius(self):
        e = self.s.entry("ui.radius")
        del e["value"]
        e["literal"] = 12
        self.fails("radius 12 is not in the system")

    def test_duration(self):
        e = self.s.entry("ui.fade")
        del e["value"]
        e["literal"] = 350
        self.fails("duration 350 is not in the system")

    def test_duration_from_another_file(self):
        self.s.entry("ui.fade")["value"] = "shape:radius.floating"
        self.fails("duration does not take shape:radius.floating")

    def test_translucent_surface(self):
        e = self.s.entry("ui.opacity")
        e["literal"] = 0.9
        self.fails("opacity 0.9 is not in the system")

    def test_blend_that_is_not_its_token(self):
        self.s.entry("ui.background").update(value="raised", opacity=0.5, over="canvas", result="raised")
        self.fails("not raised")

    def test_gradient(self):
        self.s.entry("ui.background")["value"] = ["canvas", "raised"]
        self.fails("a gradient from canvas to raised")

    def test_computed_color(self):
        self.s.entry("ui.background").update(renders={"dusk": "#222222", "dawn": "#dddddd"}, evidence="docs: lighten(5 %)")
        self.fails("the target draws #222222, not a token")
        self.s.entry("ui.background").update(limit="The target lightens it.")
        self.s.entry("ui.text")["on"] = ["key:ui.background"]
        self.s.entry("ui.text")["renders"] = {"dusk": "#777777", "dawn": "#777777"}
        self.s.entry("ui.text").update(evidence="docs: fades it", limit="The target fades it.")
        self.fails("on key:ui.background, its level needs")

    def test_key_without_an_entry(self):
        self.s.inventory["keys"].append({"key": "ui.new", "type": "color", "acts": "x", "source": "docs"})
        self.fails("ui.new is in the inventory but not in the map")

    def test_key_the_target_does_not_know(self):
        self.s.template += 'ghost = "1"\n'
        self.fails("ui.ghost is not in the inventory")

    def test_assigned_key_that_no_file_writes(self):
        self.s.template = self.s.template.replace('focus = "{{ui.focus}}"\n', "")
        self.fails("ui.focus is assigned in the map but no file writes it")

    def test_hole_of_another_key(self):
        self.s.template = self.s.template.replace("{{ui.background}}", "{{ui.focus}}")
        self.fails("ui.background is #ff7d00, the map gives")

    def test_omission_without_a_reason(self):
        del self.s.entry("ui.sparkle")["reason"]
        self.fails("omitted without a reason")

    def test_edited_by_hand(self):
        self.check()
        path = self.s.dir / "themes/twilight-dusk.toml"
        path.write_text(path.read_text().replace("#11171b", "#12181c"))
        self.fails("themes/twilight-dusk.toml:3: differs from the map", build=False)

    def test_map_document_out_of_date(self):
        self.check()
        (self.s.dir / "MAP.md").write_text("old")
        self.fails("MAP.md differs", build=False)

    def test_source_without_a_date(self):
        self.s.meta["sources"][0]["consulted"] = "today"
        self.fails("source docs needs")

    def test_readme_without_limits(self):
        self.s.readme = self.s.readme.replace("## Limits", "## Notes")
        self.fails("no section Limits")

    def test_rule_that_does_not_exist(self):
        self.s.entry("ui.text")["rule"] = "color.md#99-nothing"
        self.fails("is not a section of docs/design-system")

    def test_screen_with_two_fills(self):
        self.s.screen["views"][0]["elements"].append({"id": "other", "role": "main-action", "color": "accent", "box": [400, 10, 100, 32]})
        self.fails("2 accent fills")

    def test_screen_limit_of_the_target(self):
        elements = self.s.screen["views"][0]["elements"]
        elements[1]["color"] = "accent-text"
        self.s.meta["screen-limits"] = {"window.json": {"variant: save": "It has one color for both"}}
        self.passes("limit of the target: It has one color for both")
        elements[0]["color"] = "accent"                         # another element that breaks the same rule is still found
        self.fails("variant: ring")

    def test_screen_limit_that_excuses_nothing(self):
        self.s.meta["screen-limits"] = {"window.json": {"variant: save": "Not needed"}}
        self.fails("which breaks nothing")

    def test_unresolved_is_a_note(self):
        self.s.map["entries"][-1] = {"keys": ["ui.sparkle"], "status": "unresolved", "reason": "No rule for it."}
        errs, notes = self.check()
        self.assertEqual(errs, [])
        self.assertTrue(any(n.startswith("unresolved: ui.sparkle") for n in notes))

    def test_both_flavors_in_one_file(self):
        body = self.s.template.split("[ui]\n")[1]
        self.s.meta["naming"] = "single"
        self.s.meta["outputs"][0].update(path="themes/twilight.toml", variants={"dusk": "dark", "dawn": "light"})
        self.s.template = 'name = "{{@name}}"\n' + "".join(f"[{v}.ui]\n" + body.replace("{{", "{{" + f + "|") for f, v in (("dusk", "dark"), ("dawn", "light")))
        self.assertEqual(self.check()[0], [])
        self.assertIn('name = "Twilight"\n', (self.s.dir / "themes/twilight.toml").read_text())
        self.s.template = self.s.template.replace("{{dawn|ui.text}}", "{{dusk|ui.text}}")
        self.fails("themes/twilight.toml: ui.text is #d6dadb")

    def test_diff(self):
        self.s.write()
        new = copy.deepcopy(self.s.inventory)
        new["keys"][0]["key"] = "ui.background_color"
        new["keys"][1]["acts"] = "titles"
        new["keys"].pop()
        path = Path(self.tmp.name) / "new.json"
        path.write_text(json.dumps(new))
        text = "\n".join(p.diff(self.s.dir, path))
        for words in ("renamed? ui.background → ui.background_color", "removed: ui.sparkle", "changed: ui.text: acts"):
            self.assertIn(words, text)

    def test_functions_point_to_sections(self):
        self.assertEqual([f for f, rule in p.FUNCTIONS.items() if not p.check_rule(rule)], [])

    def test_line_width_and_shadow(self):
        e = self.s.entry("ui.radius")
        e.update(function="line.active", role="width", value="shape:line.active", rule="shape.md#4-lines")
        self.passes()
        e.update(function="shadow.blur", role="blur", value="shape:shadow.offset", rule="shape.md#6-shadow")
        self.fails("blur does not take shape:shadow.offset")
        del e["value"]
        e["literal"] = 12
        self.fails("blur 12 is not in the system")

    def test_two_colors_in_one_key(self):
        got = dict(p.read_lines("[colors]\ncursor=11171b c45e00\nurls=994900\n", {"split": ["colors.cursor"]}))
        self.assertEqual(got, {"colors.cursor[0]": "11171b", "colors.cursor[1]": "c45e00", "colors.urls": "994900"})

    def test_lines_format(self):
        o = {"separator": r"\s*=\s*", "path": "x", "format": "lines"}
        self.assertEqual(p.read_back("a = 1\n[s]\npalette = 0=#111\npalette = 1=#222\n# c\n", o),
                         {"a": "1", "s.palette[0]": "0=#111", "s.palette[1]": "1=#222"})


if __name__ == "__main__":
    unittest.main()
