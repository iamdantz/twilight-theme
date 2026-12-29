# Verification

## With code

`port.py check ports/<target>` fails on:

| Error | Measured on |
|---|---|
| A color that is not a token of its flavor, pure black or white | The map, the templates and `renders` |
| Two flavors in one theme | The holes of each file; in a file with both, each half |
| Text, icons, boundaries and marks below the minimum of their level | Each `on` surface, with the minimums of twilight-auditor's `validate.py` |
| A color of `computed` that is not a token, or is below its level, without a `limit` | Its `renders`, on each `on` |
| An accent variant in the wrong role, or the accent where it never goes | The role table of `calm.py` |
| A token of another role | The role of the entry |
| A radius, opacity, duration, curve or blur the system does not have | The value files and `MOTION_LIMITS` |
| Keys without an entry, entries without a key, assigned keys that no file writes, written keys the target does not list | Inventory, map and files. A file of format `text` cannot be read back: validate it in the target |
| Files that differ from the map and the current values | A rebuild in memory |
| Screens and motions that break a rule | `screens/`, with `calm.py` and `interface.py` |
| A document without a section, a version or a source; a port installed with another whose guides do not link each other | `README.md`, `CHANGELOG.md`, `port.json` |

It also prints notes. An **inherited limit** is a pair below its level that no port can improve: code or semantic text on a selection or a search match, and the letter under the cursor in Dawn. Both are declared limits of the design system ([color.md §9](../../../../docs/design-system/color.md#9-background-states) and [§10](../../../../docs/design-system/color.md#10-terminal-colors)). The palette sets it, not the port. It goes to the port's limits; do not change a token to avoid it. A note about another port means one of the two is wrong: check both against the rules.

Never make an error disappear by editing `on`, `level` or `role` to something less true. Those three are what the measurement rests on.

## Screens

`screens/` holds what a real window of the target shows with this port, in the formats of [tests/calm](../../../../tests/calm/README.md), [tests/interface](../../../../tests/interface/README.md) and [tests/motion](../../../../tests/motion/README.md). Write:

- a calm screen, with the accent marks that can be on at the same time;
- an interface screen, if the target draws floating layers or lets the port set corners, opacity or shadows;
- a motion list, if the port sets any movement.

Take sizes from the target, not from the samples. Include what the target draws on its own, also when it breaks a rule: a black shadow, a rounded button, a second accent. `check` then finds it. If a key can change it, change it; if none can, name it in `screen-limits` of `port.json`, which turns that one error into a note, and state it in the README. A screen that leaves it out hides a limit. These files describe the application, they are not the application: passing shows that the design meets the rules, not that the target draws it so.

## In the target

Run what the target offers: a schema, a `validate` command, a linter, loading the theme and reading its log for unknown keys. Then load each flavor and look at it. Record the command, the version and the result under *Coverage* in the README. If the application cannot run here, say it was not tried.

## Visual list

What no script can tell. Go through it on a capture of each flavor, or hand it to the user as pending:

- [ ] Each key paints what the inventory says.
- [ ] Shell frames, Rail docks, Canvas holds content, Raised floats.
- [ ] The active tab merges with its content.
- [ ] One accent fill per view, on its main action, and one active mark per container.
- [ ] Nothing colored without a role: icons, tags, status bar.
- [ ] Every state also has an icon, a letter, a label or a position.
- [ ] Links in prose have an underline or an icon.
- [ ] What has round corners floats, and what floats has them, if the target can draw them.
- [ ] Each movement confirms an action, shows a direction or shows work in progress. With reduced motion, nothing slides or loops.
- [ ] No color the target adds on its own went unnoticed.
- [ ] Text on selections and search matches can be read.
- [ ] In a terminal, dimmed text is Faint and is not faded, and colored text on a highlighted row takes the default foreground.
