# Calm screens

Screens that prove the accent rules of [design-system/color.md §5](../../docs/design-system/color.md#how-much-accent-a-view-carries). The validator draws each one in Dusk and in Dawn and measures it on every run:

- a screen in `pass/` must break no rule;
- a screen in `fail/` must break exactly the rules its `breaks` names, in both flavors;
- every rule must have a screen in `fail/` that breaks it.

Check any other screen, and draw it to look at it, with:

```
python .agents/skills/twilight-auditor/scripts/validate.py --screen my-screen.json --draw /tmp/screens
```

It exits with status 1 when the screen breaks a rule, and 2 when the file is not a screen.

## Format

| Field | Meaning |
|---|---|
| `geometry` | `desktop` or `handheld`; it selects the accent area limit |
| `size` | The window, in CSS px |
| `accents` | `one` when the target has a single accent color for text and fills ([§12.5](../../docs/design-system/color.md#125-limited-targets)); every mark and fill then takes `accent-text`. `all` when absent |
| `views` | The window first, then any `dialog` or `notification` over it |
| `elements` | What a view draws, in order |
| `from`, `breaks`, `add` | In `fail/`: a passing screen, the rules broken, and the elements that break them, by view |

An element has an `id`, a `role`, a `color` and a `box` (`[x, y, width, height]`). `stroke` draws only an outline, `text` is a line of text, `font` its size, `in` names the container of an active indicator, and `boundary` the token of the 1 px outline of a filled main action. `color` is a token, never a hex value.

| Roles that may carry the accent | Roles that never do |
|---|---|
| `focus-ring`, `active-indicator`, `cursor`, `emblem`, `badge`, `progress`, `main-action`, `link`, `match` | `surface`, `control`, `structure`, `text`, `code`, `state`, `series` |

| Rule | Broken by |
|---|---|
| `palette` | A color that is not a token |
| `placement` | The accent on a role that never carries it |
| `variant` | An accent variant other than the one its role takes |
| `boundary` | A filled main action without its `accent-focus` boundary |
| `fill` | More than one accent fill in a view, or one that is not the main action. A main action in the accent counts as a fill even when it is only outlined |
| `active-mark` | More than one active indicator in a container |
| `small-mark` | A badge, emblem or cursor that is too large |
| `area` | Too much accent in the window |

Roles are declared by whoever writes the screen. The validator measures sizes, counts and pixels, but it cannot tell that a text called `link` is not a link.
