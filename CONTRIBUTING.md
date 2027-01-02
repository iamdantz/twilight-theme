# Contributing

This repository holds the definition of Twilight Theme (the palette, the rules and the documents) and its ports, the themes for applications.

## What is useful right now

- **Errors in the numbers.** If a value in the documents or in the token files of `palette/`, `typography/`, `shape/` or `motion/` is not what it claims, open an issue with what you measured and how. For a contrast, give the two colors and the ratio.
- **Gaps in the rules.** If you tried to map Twilight Theme onto a tool and a region had no clear role, describe the region and the tool.
- **Ports.** A theme for a tool you use, as described in [Building a theme for a tool](#building-a-theme-for-a-tool).
- **Questions about the method.** If a step in [construction/color.md](docs/construction/color.md) is unclear or looks wrong, ask.

## Proposing a change to a color

Colors are not adjusted by eye. A proposal should name the rule it changes, or the parameter in [construction/color.md, section 12](docs/construction/color.md#12-parameters-decided-vs-derived), and show that every guarantee in [design-system/color.md, section 14](docs/design-system/color.md#14-guarantees) still holds afterwards. A guarantee may go down only under the conditions in [construction/color.md, section 10.1](docs/construction/color.md#101-quality-floors): never below its category minimum, named in the changelog, and with a loss that is imperceptible or well inside the standard.

## Proposing a change to a rule

The [`twilight-director` skill](.agents/skills/twilight-director/SKILL.md) holds the vision of Twilight Theme and decides what should exist; the other skills decide whether it is well made. A new rule fixes a weak point seen in a real application, and its justification is a calculation or a study, not taste. An existing rule can be corrected or removed on the same terms, and so can a category minimum, as long as contrast still meets the WCAG level its use requires.

## Before opening a pull request

For a change to the definition, run the `twilight-auditor` skill on your branch and include its report. It must return APPROVED. Palette, rules, documents, version and changelog are audited together; what it checks is defined in [the skill](.agents/skills/twilight-auditor/SKILL.md). A pull request that only touches `ports/` includes the output of `port.py check` instead.

Every pull request to `main` also runs the [Validate workflow](.github/workflows/validate.yml):

- **validate** runs the skill's validator against the base branch, rebuilding every flavor. It must pass before merging. The report is in the job summary.
- **robust** rebuilds with twice the optimizer restarts when the change touches `construct.py`, `validate.py`, `requirements.txt` or the palette.
- **validate** also checks every port and runs the tests of the port tools.
- When the change edits the validator, the base branch's copy also runs on it. That step never blocks; a difference there needs a reviewer to confirm that no check was loosened.

The same checks run locally with `python .agents/skills/twilight-auditor/scripts/validate.py --compare main`, adding `--robust` for construction changes. The workflow does not replace the audit. A passing validator is necessary but not sufficient.

Pull requests are merged with a merge commit or a rebase, so each version stays its own commit.

## Fonts

Twilight Crystal and Twilight Crystal Mono are built from the upstream sources in `fonts/upstream/`, which are never edited: every change is a step in `fonts/scripts/build.py`, recorded in [FONTLOG.txt](fonts/FONTLOG.txt). A pull request that touches `fonts/` runs the [Fonts workflow](.github/workflows/fonts.yml). The same steps run locally:

```
python -m venv .venv-build && .venv-build/bin/pip install -r fonts/scripts/requirements.txt
python -m venv .venv-bakery && .venv-bakery/bin/pip install -r fonts/scripts/requirements-bakery.txt
python fonts/scripts/upstream.py verify
.venv-build/bin/python fonts/scripts/build.py
python fonts/scripts/upstream.py reference /tmp/reference
.venv-build/bin/python fonts/scripts/check.py /tmp/reference
.venv-build/bin/python fonts/scripts/boxcheck.py
.venv-build/bin/python fonts/scripts/arrowcheck.py
.venv-build/bin/python fonts/scripts/symbolcheck.py
.venv-build/bin/python fonts/scripts/iconcheck.py
.venv-build/bin/python fonts/scripts/ligacheck.py
.venv-build/bin/python fonts/scripts/hintcheck.py /tmp/reference
.venv-bakery/bin/python fonts/scripts/bakery.py /tmp/reference
```

`check.py` fails on any difference from the upstream fonts that `fonts/changes.json` does not declare, `boxcheck.py` on a box drawing line that stops short of its cell edge or breaks between cells, `arrowcheck.py` on an arrow whose stroke, axis or spacing departs from the plus and equal signs, `symbolcheck.py` on a shape, derived sign or braille pattern that breaks its rule, `iconcheck.py` on an icon that leaves its cell or departs from its source, `ligacheck.py` on an optional ligature that shapes unlike Fira Code, leaves the grid or departs from the hyphen's weight and axis, `hintcheck.py` on hinting worse than upstream's or box drawing that leaves its cell, and `bakery.py` on any Font Bakery failure the upstream fonts do not have. A step that adds characters declares their code points in `fonts/changes.json`, and one that adds an optional feature declares its tag there.

Each family has its own version, in `fonts/upstream.json`. A change to the built fonts raises it and adds an entry to FONTLOG.txt; without a new version the change would never be released, so the Fonts workflow compares the build with the published archive (`published.py`) and fails if they differ. A new version of a build tool that changes the fonts counts as a change.

Twilight Crystal Mono's ligatures are added by [tools/ligaturizer](tools/ligaturizer), under the GNU GPL 3, which the build runs as a separate program; `fonts/ligatures.json` chooses which of Fira Code's rules it takes. Code that changes the tool stays in its directory and under its license; Twilight Theme's own scripts must not import it.

Its icons are the ones the ports use, listed in `fonts/icons.json` by source and license. A port that needs another one can ask for it in an issue: it is added only if its license is clear, with its notice in [ICONS.txt](fonts/ICONS.txt), and in a new version of the font. `iconcheck.py` names the icons that a port uses and the font lacks.

## Versions

- **Patch**: wording, documentation fixes, tooling.
- **Minor**: added rules or tokens, and values regenerated by the documented method after a change to the method.
- **Major**: a token removed or renamed.

1.24.0 is the one exception: it renamed typography tokens in a minor version, before the first release. Every later rename or removal is a major version.

`palette/`, `typography/`, `shape/` and `motion/twilight.json` carry the version of the latest CHANGELOG entry. It covers the whole repository; documents have no version of their own.

Each port has its own version and its own changelog, and states the version of Twilight Theme it was built from. A change to a port does not add an entry to the root CHANGELOG.

## Releases

A version is published by pushing a tag `v<version>` on `main` that matches `palette/twilight.json`. The [Release workflow](.github/workflows/release.yml) publishes it with the version's changelog entry and the fonts. It takes from an earlier release each family whose version is already published, and builds and checks the fonts only when a family has a new one, so a problem in the font tools cannot stop a release that leaves the fonts alone. A published version cannot be taken back, so only the maintainer decides when to tag. Not every version is released.

A branch is deleted once its pull request is merged.

## Building a theme for a tool

Ports follow [Applying the system](docs/design-system/color.md#12-applying-the-system). They are named *Twilight {Flavor}*, or *Twilight* where [one name covers both variants](docs/design-system/color.md#125-limited-targets), with Afterglow as the accent.

They are made with the [`twilight-port` skill](.agents/skills/twilight-port/SKILL.md), so every port has the same structure, sources and checks ([ports/README.md](ports/README.md)). To be accepted, a port:

- comes in its own pull request;
- passes `python .agents/skills/twilight-port/scripts/port.py check ports/<target>`;
- names the exact version of the tool and a source for every key;
- states its limits, and what was tried in the tool and what was not.

A port changes no color and no rule. If a tool shows that a rule is missing or wrong, open an issue.

## Licensing of contributions

A contribution is licensed as the part of the repository it changes: the fonts and their design data under the SIL Open Font License 1.1, `tools/ligaturizer` under the GNU General Public License 3, everything else, ports included, under the MIT License (see the [README](README.md#license)). By opening a pull request you agree to license your change that way.

## Writing

Documents are in English. Keep sentences short and claims measurable.
