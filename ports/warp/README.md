# Twilight Theme for Warp

Dusk and Dawn for the Warp terminal. Each flavor is one theme file with its colors and cursor. A short settings file, the same for both, adds the line height, margin, steady cursor and contrast that a Warp theme cannot hold.

## Install

Run the commands from the root of this repository.

**1. Copy the themes** to the folder of your system.

Linux:

```
mkdir -p ~/.local/share/warp-terminal/themes
cp ports/warp/themes/*.yaml ~/.local/share/warp-terminal/themes/
```

macOS:

```
mkdir -p ~/.warp/themes
cp ports/warp/themes/*.yaml ~/.warp/themes/
```

Windows, in PowerShell:

```
mkdir -Force $env:APPDATA\warp\Warp\data\themes
cp ports\warp\themes\*.yaml $env:APPDATA\warp\Warp\data\themes\
```

**2. Choose the theme.** Open the command palette, run *Open Theme Picker* and pick Twilight Dusk or Twilight Dawn. If they are not in the list, open Warp again.

To follow the dark or light mode of the system, open the settings file with *Open settings file*, at the bottom of Warp's settings, and write this under `[appearance.themes]`, in place of the same keys:

```
system_theme = true
selected_system_themes = { light = { custom = { name = "Twilight Dawn", path = "twilight-dawn.yaml" } }, dark = { custom = { name = "Twilight Dusk", path = "twilight-dusk.yaml" } } }
```

**3. Add the settings.** Copy the keys of [twilight-settings.toml](themes/twilight-settings.toml) into the same settings file. Warp cannot include another file. If a section such as `[appearance.text]` is already there, put the keys inside it, because a section cannot appear twice. Warp applies the change when you save.

**To remove it,** choose another theme, delete both theme files and take those keys out of the settings.

### Font

The port sets no font. The recommended one is Twilight Crystal Mono at 14 px, under `[appearance.text]`:

```
font_name = "Twilight Crystal Mono"
font_size = 14.0
```

[typography.md](../../docs/design-system/typography.md) names the alternatives.

**Line height.** Warp takes box drawing from the font, so the line is the font's own: 18 px for a text of 14. Warp's default ratio, 1.2, leaves a gap of 1 px between the boxes of Twilight Crystal Mono at that size, and 1.18 closes it. Another font may need another number in `line_height_ratio`.

**Ligatures** are off in Warp by default. `ligature_rendering_enabled = true`, under `[appearance.text]`, turns them on.

## Coverage

61 keys: 36 assigned, 25 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md). The port sets appearance only: no shortcut, command or agent option.

Tried on Linux with Warp built from its public source code, at the last commit before the build of 0.2026.12.16.08.18, without an account. Both theme files load and the settings apply on save. Seen on screen, with Twilight Crystal Mono at 14 px:

- **In both flavors:** the sixteen colors, bold, dimmed and reversed text, joined boxes, the input with its cursor and its suggestion, a failed block, a selected block, tabs, two panes, the context menu, the command palette, the search bar and the settings page.
- **In Dusk only:** the matches of a search.
- **In Dawn only:** the block cursor, and the margin in a full-screen program.

**Not tried:**

- macOS and Windows. Everything about them comes from the code and the documentation of Warp.
- The official build of 0.2026.12.16.08.18.
- The agent, Warp Drive and anything else that needs an account.
- The change of flavor with the system. Warp accepts the two keys, but the test machine had no system mode to follow.

## Limits

Warp takes four colors and the sixteen of the terminal, and mixes the rest itself. No key changes any of this:

- **Panels, menus and borders are mixes of Canvas and Body,** not Rail, Raised and Edge.
- **Interface text is faded.** Main text has 8.5:1 or more, under the 10.89:1 of Body. In Dawn, secondary text has 3.97:1 on Canvas and 3.69:1 in menus, under 4.5:1, and disabled text 2.35:1, under 3:1. What programs print is not affected.
- **The accent fills more than one thing.** It paints the chosen row of a menu or the palette, the current section of the settings and the main button, and it tints the selected block. In a window smaller than about 1280 × 800, the chosen row of the palette alone can pass the 2 % that the rules allow.
- **Some colors are fixed in Warp:** the blue of selected text, the yellow and orange of search matches, the blue of a link under the pointer, and the warnings and errors of the interface. In Dawn that link has 2.06:1, though it is also underlined.
- **Dimmed text is not Faint.** Warp darkens it, so in Dawn it stands out more than normal text.
- **The cursor of the input is a darker orange in Dawn.** Warp moves it to 4.5:1. It is 3 px wide with round ends.
- **The placeholder of the input is Faint,** because it shares its key with the suggestion.
- **Corners are round,** 5 px in menus and 4 in buttons, and shadows and backdrops are black.
- **The margin is 12 px only in full-screen programs.** Blocks and the input keep Warp's own, 16 px at the left.
- **A command of several lines in the input is tighter,** at 1.18 times the text, because one setting does both.

The Warp Agent CLI has its own themes and does not read these files.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| Warp | 0.2026.12.16.08.18 |
| Twilight Theme | 1.38.0 |

## Sources

Warp's public repository has no tag for this version. The code was read at [8eaa8d4](https://github.com/warpdotdev/warp/tree/8eaa8d4), of 2026-12-16 at 02:35 UTC, the last commit before the build.

| Source | Version | Consulted |
| --- | --- | --- |
| [Theme format](https://github.com/warpdotdev/warp/blob/8eaa8d4/crates/warp_core/src/ui/theme/mod.rs), and the code that mixes its colors | 8eaa8d4 | 2027-01-01 |
| [Settings](https://github.com/warpdotdev/warp/tree/8eaa8d4/app/src/settings), and the code that draws the terminal | 8eaa8d4 | 2027-01-01 |
| The application, built from that code | 8eaa8d4 | 2027-01-01 |
| [Custom themes](https://docs.warp.dev/terminal/appearance/custom-themes), for the folders; read through a search engine, not on the page | Not stated | 2027-01-01 |
