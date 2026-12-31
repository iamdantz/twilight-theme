# Inventory, map and templates

1. [Port](#port)
2. [Inventory](#inventory)
3. [Map](#map)
4. [Conflicts](#conflicts)
5. [Templates](#templates)

All files are JSON in `ports/<target>/`. `<target>` is the application's name in lowercase with hyphens.

## Port

`port.json`:

| Field | Content |
|---|---|
| `target`, `name` | Folder name; the application's name as its authors write it |
| `version` | The port's own version, from 1.0.0. It does not follow the palette's |
| `target-version` | The exact version the inventory describes |
| `twilight` | The Twilight Theme version it was built from |
| `flavors`, `naming` | `naming` is `flavor` (*Twilight Dusk*, *Twilight Dawn*) or `single` (*Twilight*), for a target with one name for both variants |
| `one-accent` | `true` if the target has one accent color for text and fills. Every mark and fill then takes `accent-text`, and each calm screen declares `"accents": "one"`. If only some keys are shared that way, the list of those keys: the rest take their exact variant, and each screen declares what it shows |
| `color-format` | `#{r}{g}{b}` by default. Fields: `{r}` hex pairs, `{R}` 0 to 255, `{fr}` 0 to 1; the same for green and blue; `{a}` and `{A}` for alpha |
| `alpha-format` | The same, for entries with `opacity` |
| `screen-limits` | What the target draws against a rule and no key can change: `{"window.json": {"radius: save": "why"}}`, by screen, rule and element. See [verification.md](verification.md#screens) |
| `sources` | See [sources.md](sources.md) |
| `outputs` | The files to generate, below |

An output:

| Field | Content |
|---|---|
| `template`, `path` | `path` with `{flavor}` gives one file per flavor. Without it, the file holds every flavor |
| `format` | `json`, `toml`, `lines` (`key = value`, with `[section]` headers) or `text`. All but `text` are read back key by key |
| `separator`, `comment` | For `lines`: a regular expression between key and value; the comment mark |
| `split` | For `lines`: keys whose value holds several colors, as in `cursor=TEXT CURSOR`. Its parts are the keys `cursor[0]`, `cursor[1]` in the inventory |
| `variants` | In a file with both flavors: `{"dusk": "themes[0]", "dawn": "themes[1]"}`, where each one's keys start |
| `fixed` | `{"path": "why"}`: what the format needs and is not a theme choice, such as a name or a schema URL |
| `literals` | `{"text": "why"}`: text in the template that looks like a color and is not one. A key called `black` or `white` needs none |
| `overrides` | The name of a group of `overrides` in the map: entries that replace the usual ones in this file. For a second version of the same theme |
| `holes` | The marks of a hole, `["{{", "}}"]` by default. Name others, such as `["<<", ">>"]`, when the target uses those itself |

**Several programs that are used together,** such as a desktop. A port is one application, so each program has its own, with its version, map, limits and a guide that installs it alone. What connects two of them, such as a file that lets one change the colors of the other, belongs to the port whose colors change, as an optional step. A guide may recommend another port, as optional, only if both were seen working apart and they are used together by nature, not by the user's choice of tools.

A binary or packaged format needs its own step after `build`. Keep it in the port, and say so in its README.

## Inventory

`inventory.json` has `target-version` and `keys`. List every key the target accepts for color, type, corners, transparency, shadows and movement, also the ones the port will not set. For a large target, extract the list from its schema or code with a throwaway script; copying by hand loses keys.

| Field | Content |
|---|---|
| `key` | The name in the target, with its section: `colors.primary.background` |
| `path` | Where it is in the generated file, if it is not `key`: `tokenColors[3].settings.foreground` |
| `type` | `color`, `number`, `font`, `enum`, … |
| `acts` | What it paints or changes, from the source or a test, not from its name |
| `source` | The `id` of a source |

Look for six things while listing, in the code or by trying them:

- **One key, several uses.** Note all of them in `acts`; they are the conflicts of the next step.
- **Colors the target derives:** a hover it lightens, a border it fades, a text color it picks by luminance. The final color is what a reader sees, so it is what gets measured.
- **What it does with a missing key:** its default, another key's value, or nothing. An omitted key that falls back to a foreign color is not neutral.
- **Which variant it reads.** In a file with both flavors, a target may take some keys from the dark half while the light one is active. `check` cannot see it. Note it in `acts`, and declare it as a limit or give each flavor its own file.
- **Colors that no key sets.** List them in `computed`, in the map, not here.
- **What it draws only in one mode,** such as a dark cover during a search. It is not in the list of keys: read the drawing code or try the modes.

## Map

`map.json` has `entries`. Keys with the same function share an entry.

| Field | Content |
|---|---|
| `keys` | Keys of the inventory |
| `status` | `assigned`; `omitted` with a `reason`; `unresolved` with a `reason` |
| `function` | What it does, in the names of `assets/functions.json`, which point to the section with the answer. They let ports be compared, so reuse them. Add one, in the same change as the port, only for a function that is not there |
| `role` | How it uses its color or value, below |
| `value` | A token, or a value of a file: `shape:radius.floating`, `motion:duration.view`, `typography:fonts.mono.family`. `{"dusk": …, "dawn": …}` where a rule differs by category |
| `rule` | Section of the design system: `color.md#121-regions-by-function` |
| `on` | The surfaces under a foreground, all of them: tokens, or `key:NAME` for the color of another key |
| `level` | The minimum it must reach there |
| `reason` | The argument, when there was a choice |
| `limit` | What the target prevents. It is copied to the port's limits |

**Two versions of one theme.** `overrides`, next to `entries`, is `{"name": [entries]}`. An output that names the group takes those entries for their keys and the map's for the rest. They have the same fields, are always `assigned`, and are measured like any other. Use it when a key has another role in the second file, not to repeat a value.

Tokens are named as in the palette: `canvas`, `coral`, `selection`, `accent-focus`, `on-accent`, `coral.accent-text`, `ansi.4`, `scale.sequential.0`.

| Roles | `level` |
|---|---|
| `surface`, `background-state`, `structure`, `terminal`, `series`, `scale`, `shadow`, `image-layer`, `badge`, `main-action` | – |
| `text`, `icon` | `ink`, `body`, `subtle`, `faint`; `control` when disabled |
| `code` | `code`, or the text level of an uncolored category |
| `state` (icons, bars, markers) | `marker` |
| `state-text`, `link`, `match` | `accent-text` |
| `control` (boundaries) | `control` |
| `focus-ring`, `active-indicator`, `cursor`, `emblem`, `progress`, `main-action-boundary` | `focus` |
| `on-accent`, `chip-label` | The same name |

On an Edge fill, Ink, Body and Subtle have one minimum of their own, Subtle's ([§12.3](../../../../docs/design-system/color.md#123-neutral-controls-and-rows)). `check` applies it: give the text its real level and list `edge` in `on`.

Roles for what is not a color: `radius`, `duration`, `ease`, `spring`, `opacity`, `blur`, `offset`, `effect`, `font`, `size`, `leading`, `width`, `setting`. They take a `value`, with `times` to change its unit, `plus` for the distance of a ring, `format` (`{v}s`), and `join` for what separates the parts of a list, `", "` by default. `literal` is for what no value file holds: 0 or a switch. Any other literal needs a `limit`.

**Transparency.** `opacity` is the name of an opacity of the palette (`shadow`, `image-layer`, `disabled`), or a number with `over` and `result`, the tokens behind and after the blend. `check` computes the blend ([rule 14](../../../../docs/design-system/color.md#11-rules)).

**Colors the target computes.** `renders` gives the final hex per flavor, and `evidence` the formula in the source or the capture it was read from. Contrast is measured on it.

A color that no key sets, such as a fill the target mixes from two others, goes in `computed`, a list next to `entries`:

| Field | Content |
|---|---|
| `name` | How the target names it, or what it paints |
| `renders`, `evidence` | As above |
| `on`, `level` | For a foreground: its surfaces, which can also be `computed:NAME`, and its level |
| `limit` | What is seen. Needed if the color is not a token or stays below its level: no key can change it, so `check` reports it as a limit of the target and not as an error |

Do not use it for a color that some key can change.

**An omission has a reason that a reader can check:** the key repeats another, the rules ask for nothing there, or the target cannot do what they ask. "Not needed" is not one. If the target's default already does what the rules ask, assign the key anyway: a default can change.

## Conflicts

When a key serves two roles:

1. Write the uses and the token each would take alone.
2. Discard any option that breaks a minimum or a row of [How not to apply](../../../../docs/design-system/color.md#13-how-not-to-apply).
3. Of the rest, take the first that applies:
   - The key that the target documents as its accent or primary color takes the accent of [§12.5](../../../../docs/design-system/color.md#125-limited-targets), whatever else it paints.
   - A key with a semantic meaning takes the color of [§8](../../../../docs/design-system/color.md#8-semantic-states).
   - Any other key takes the token of the function that its documentation names first.

   What the result gets wrong is a declared limit, never a reason to change the token.
4. Look at *Limited targets* and at the other ports before inventing an answer.
5. Record the options and the argument in `reason`, and what is lost in `limit`.

These steps leave one answer. If two are left, the rules have a gap: mark the key `unresolved` and report the gap with the text that would close it. Do not offer the user a choice of looks.

Where the rules themselves do not answer, mark the key `unresolved`, leave the target's default, and report the gap. Do not write a new rule inside a port.

## Templates

A template is a file in the target's syntax with holes:

- `{{key}}`: the value of a key for the flavor of the file. `{{dusk|key}}` names the flavor, in a file with both.
- `{{@name}}`, `{{@flavor}}`, `{{@category}}` (`dark` or `light`), `{{@version}}`, `{{@twilight}}`.

It holds no color, size or duration of its own. Quotes and commas are the template's; the hole is only the value. For a large JSON or TOML theme, write the template from `inventory.json` and `map.json` with a throwaway script.
