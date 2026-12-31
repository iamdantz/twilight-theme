# Twilight Theme for Ghostty

Dusk and Dawn for Ghostty on Linux and macOS. Each flavor is one theme file with its colors, cursor, opacity, margin, line height, title bar, bell and motion. On Linux, an optional style sheet per flavor gives the tabs, menus, search box and dialogs the same look.

## Install

Run the commands from the root of this repository.

**1. Copy the themes.** Linux and macOS use the same folder:

```
mkdir -p ~/.config/ghostty/themes
cp ports/ghostty/themes/twilight-dusk ports/ghostty/themes/twilight-dawn ~/.config/ghostty/themes/
```

If you set `XDG_CONFIG_HOME`, use that folder instead of `~/.config`, here and below.

**2. On Linux, copy the style sheets.** The themes look for them in this folder and work without them:

```
mkdir -p ~/.config/ghostty/twilight
cp ports/ghostty/themes/*.css ~/.config/ghostty/twilight/
```

They need the main configuration to be in `~/.config/ghostty`, since the path is relative to it.

**3. Choose the theme.** In `~/.config/ghostty/config.ghostty`, or in the configuration file you already have:

```
theme = dark:twilight-dusk,light:twilight-dawn
```

Ghostty then follows the dark or light mode of the system. For a single flavor, write `theme = twilight-dusk` or `theme = twilight-dawn`. With a single flavor on macOS, the title bar text and the menus still follow the mode of the system.

**4. Reload the configuration,** from Ghostty's menu, or open Ghostty again.

Ghostty reads the theme first, so anything your configuration sets wins over it. To see the whole theme, remove your own colors, `background-opacity`, `window-theme` and similar options. To change one thing, set it in your configuration.

**To remove it,** delete the `theme` line, both files in `themes/` and the `twilight` folder.

### Font

The port sets no font. The recommended one is Twilight Crystal Mono at 14 px:

```
font-family = Twilight Crystal Mono
font-size = 10.5
```

On macOS, where a point is a pixel, use `font-size = 14`. [typography.md](../../docs/design-system/typography.md) names the alternatives.

The line height is 1.5 times the text. The theme sets it as 16 % over the line of Twilight Crystal Mono, so another font may need another percentage: set `adjust-cell-height`.

**Ligatures.** Twilight Crystal Mono has the programming ligatures of Fira Code, and they are off, because they hide characters: `!=` is drawn as one sign. To turn them on, add this line to your configuration:

```
font-feature = ss01
```

Ghostty applies it to every font it uses. The [font's guide](../../fonts/README.md#optional-ligatures) lists what they join.

### Margin on macOS

The theme sets a margin of 9 points, 12 px on Linux. On macOS a point is a pixel, so add this to your configuration:

```
window-padding-x = 12
window-padding-y = 12
```

## Coverage

178 keys: 103 assigned, 75 omitted with a reason, none unresolved. Of these, 51 belong to the style sheets. The full table is in [MAP.md](MAP.md). The port sets appearance only: no command, shortcut or behavior.

Tried on Linux with Ghostty 1.4.0 and libadwaita 1.10.0. `ghostty +validate-config` accepts a configuration with both flavors. Seen on screen:

- **In both flavors:** the margin, the line height, joined box drawing, the bar cursor and the icons of Twilight Crystal Mono, at 14 px; the sixteen colors, bold and dimmed text, the cursor with and without focus, tabs, splits, the search box and its matches, the command palette, and the change of flavor while Ghostty runs.
- **In Dusk only:** all of the first group at a scale of 2, the overview of tabs, the progress bar and the notice of a failed command.
- **In Dawn only:** a dialog.

**Not tried:**

- macOS. Everything about it comes from the code of 1.4.0.
- On Linux: menus, the bell border, notices, the size shown while resizing, the address of a link, the read-only mark, the scroll bar, dragging a split, a window without focus, and a background image.

## Limits

On both systems:

- **Dimmed text looks like the rest.** Ghostty can only fade it, which would lower its contrast.
- **Bold text in a color takes its bright variant:** one option does both.
- **The current search match has no Gold outline:** a cell has no border.
- **Links have no color.** Ghostty underlines them under the pointer.
- **A program can still make the cursor blink** with the sequence that sets its shape (DECSCUSR), but not with DEC mode 12.
- **The bar cursor is 2 device pixels at any scale,** so it looks thinner on a HiDPI screen. Set `adjust-cursor-thickness` to add more.
- **A background image** is covered by a layer of Canvas, not Shell, and the text keeps its colors, so contrast is not guaranteed.
- **In Dawn, the letter under the block cursor has 4.26:1,** under 4.5:1. The palette sets it, not the port.

On Linux:

- **Without the style sheets,** menus are Shell, like the title bar, and controls keep the round shapes of libadwaita and the accent of the system.
- **Movement and window shadow** are those of libadwaita: some transitions last longer than the 100 to 400 ms of the design system, and the shadow is black.

On macOS:

- **The title bar is Canvas** and not Shell. Its tabs, the menus, the search box and the command palette have the colors of the system.
- **The window keeps the shadow and the corners of the system.**
- **The quick terminal** moves with an ease-in curve, in 100 ms both ways, and Ghostty has no option for reduced motion. `quick-terminal-animation-duration = 0` stops it.

## Versions

| | Version |
| --- | --- |
| This port | 1.1.0 |
| Ghostty | 1.4.0 |
| Twilight Theme | 1.37.0 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| [Options, `Config.zig`](https://github.com/ghostty-org/ghostty/blob/v1.4.0/src/config/Config.zig), the source of the [option reference](https://ghostty.org/docs/config/reference), and the code that draws each one | v1.4.0 | 2026-12-30 |
| [GTK interface](https://github.com/ghostty-org/ghostty/tree/v1.4.0/src/apprt/gtk) | v1.4.0 | 2026-12-30 |
| [libadwaita style sheet](https://github.com/GNOME/libadwaita/tree/1.10.0/src/stylesheet) | 1.10.0 | 2026-12-30 |
| [Themes](https://ghostty.org/docs/features/theme), read in the [source of the page](https://github.com/ghostty-org/website/blob/main/docs/features/theme.mdx) | main on 2026-12-30 | 2026-12-30 |
| `ghostty +show-config --default --docs` | 1.4.0 | 2026-12-30 |
