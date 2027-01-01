# Twilight Theme for Codex CLI

Dusk and Dawn for Codex CLI, the terminal application. Each flavor is one theme file with the colors of code, diffs, formatted answers and the status line, and the few parts of the interface that follow a theme. The Codex desktop application uses another format and is not covered.

## Install

You need a terminal with 24-bit color. Codex does not paint the background of the window, so use Dusk in a dark terminal and Dawn in a light one. The terminal does not need Twilight.

**1. Note your current theme.** Type `/theme` in Codex. The mark `(current)` shows it. Press `Esc` to leave.

**2. Copy the themes,** from the root of this repository. On Linux and macOS:

```
mkdir -p ~/.codex/themes
cp ports/codex/themes/twilight-*.tmTheme ~/.codex/themes/
```

On Windows, in PowerShell:

```
New-Item -ItemType Directory -Force "$HOME\.codex\themes"
Copy-Item ports\codex\themes\twilight-*.tmTheme "$HOME\.codex\themes"
```

If you set `CODEX_HOME`, use the `themes` folder inside it.

**3. Choose the theme.** Type `/theme` again and pick `twilight-dusk (custom)` or `twilight-dawn (custom)`. The choice is saved in `config.toml`, in the same folder:

```toml
[tui]
theme = "twilight-dusk"
```

If you write the name by hand, check it in `/theme`. With a wrong name or a damaged file, Codex uses one of its own themes and shows no warning.

### Change between Dusk and Dawn

Codex cannot follow the light or dark mode with custom themes. Without `tui.theme` it chooses between two of its own, and a custom file with the name of one of them is ignored. Change the flavor with `/theme`, or choose it when you open a session, without changing your settings:

```
codex -c 'tui.theme="twilight-dawn"'
```

### Go back

Type `/theme` and pick the theme you noted in step 1. If you had never chosen one, delete the `theme` line from `config.toml` instead, and Codex chooses by the background of the terminal again. Then you can delete the two files:

```
rm ~/.codex/themes/twilight-dusk.tmTheme ~/.codex/themes/twilight-dawn.tmTheme
```

## This port or `ansi`

Codex includes a theme called `ansi`, which uses the sixteen colors of the terminal. If your terminal already has Twilight, both are possible:

| | `ansi` | This port |
| --- | --- | --- |
| Strings and comments | The same green | Grove and Faint |
| Types and constants | The same yellow | Sea Salt and Gold |
| HTML tags | Red, the color of errors | Orchid |
| Backgrounds of diffs | Those of Codex | Those of Twilight |
| Lowest contrast of code on them, Dusk | 4.81:1 | 8.20:1 |
| Lowest contrast of code on them, Dawn | 5.09:1 | 4.91:1 |
| Accent | The blue of Codex | Afterglow, where Codex allows it |
| Light and dark mode | Follows the terminal | Changed by hand |

Choose `ansi` if you often change between light and dark. Choose this port to tell the parts of the code apart.

## Coverage

162 keys: 105 assigned, 57 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md). They are every name that Codex asks a theme for, the syntax roles of Twilight and the settings of the format. The port sets colors only: no status line, shortcut, plugin, hook or behavior.

### Seen on screen

Tried on Linux with Codex CLI 0.180.0, in an empty `CODEX_HOME` and with a local server in place of the API. The test terminal answered with a dark background for Dusk and a light one for Dawn. The colors that Codex sends were compared with the map. All of them are colors of the theme, or one of those under [Limits](#limits). In both flavors:

- the start, and `/theme` with its sample diff, where the theme is listed and marked as current;
- an answer with headings, bold text, a link, a quote, lists, a table, a code block, a `diff` block and a Mermaid diagram;
- an edit with its diff, and a permission prompt;
- the status line with the model, the folder and the name of the conversation;
- `/keymap` with a changed shortcut, whose asterisk has `codex.accent`.

The roles of the syntax were also checked with the grammars that Codex includes, on samples in 17 languages.

### Only in the code

These did not appear in the trials. Their colors follow the source of 0.180.0:

- **The rest of `codex.accent`:** loading marks, MCP servers that are starting, the figures and tabs of `/usage`, which needs an account, pending questions, and the line between panes while it is dragged.
- **Extensions:** badges, which use the other five `codex.` names, and the surface under their inline code.
- **The status line** with the branch, the state, usage, limits and progress.

### Not tried

macOS, Windows, and how each terminal draws the colors it receives.

## Limits

**What the terminal decides**

- **Normal text and the background are the terminal's.** So are the signs of a diff, errors and warnings, which use its sixteen colors.
- **The input box, menus and sent messages** have a fill that Codex mixes from the background of the terminal. In Dusk, text on the input box is 9.20:1, below the 10.89:1 that Twilight asks of text on Canvas.

**What Codex decides**

- **Most of the interface keeps the blue of Codex:** the sign at the start, the selected row, the arrows of menus, the questions that stop the work, notices and names of tools. No key changes it, so that blue and Afterglow appear together.
- **Line numbers in a Dawn diff** have a brighter fill than their line, `#aceebb` or `#ffcecb`.
- **Some grays are mixed or fixed by Codex:** the names of keys, the active tab of a menu and the word *Working*, with a light that moves over it, which `animations = false` under `[tui]` stops. The star at the start and other drawings also have their own colors.
- **The warning count** is always `#c4a767` on dark and `#8b6214` on light.
- **Italics and underlines of a theme are discarded.** Emphasis looks like the text around it, unless Codex marks it on its own.
- **Changed words in a diff are not marked.** Codex paints whole lines.

**What one name for several uses costs**

- **The status line has the colors of code.** The model takes the color of types, the folder that of strings and the branch that of functions, with 85 % of their saturation. The lowest contrast is 5.23:1. To remove the color, set `status_line_use_colors = false` under `[tui]`.
- **The titles of tables and the boxes of Mermaid diagrams** take the color of types.
- **The text of a pending question has the accent.** From about 110 characters it passes the 2 % of a 1280 × 800 window that Twilight allows.

**What the grammars decide**

- **In Rust and C, built-in types** such as `u32` or `int` have the color of keywords, because they share a name with them.
- **Some word operators,** such as `as` in Rust and `instanceof` in JavaScript, have the color of punctuation.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| Codex CLI | 0.180.0 |
| Twilight Theme | 1.38.0 |

## Sources

The documentation pages on [customization](https://learn.chatgpt.com/docs/cli-customization) and [configuration](https://learn.chatgpt.com/docs/config-file/config-reference) could not be opened. The schema and the source of the same version were read instead.

| Source | Version | Consulted |
| --- | --- | --- |
| [Source of the terminal interface](https://github.com/openai/codex/tree/rust-v0.180.0/codex-rs/tui) | rust-v0.180.0 | 2026-12-31 |
| [Schema of `config.toml`](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/config.schema.json) | rust-v0.180.0 | 2026-12-31 |
| [syntect, the parser of the format](https://github.com/trishume/syntect/blob/v5.3.0/src/highlighting/theme.rs) | 5.3.0 | 2026-12-31 |
| The grammars of two-face, with samples in 17 languages | 0.5.1 | 2026-12-31 |
| The application | 0.180.0 | 2026-12-31 |
