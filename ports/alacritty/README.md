# Twilight Theme for Alacritty

Colors, opacity, margin, line height, bell and cursor for Alacritty, in Dusk and Dawn.

## Install

From the root of this repository:

```
mkdir -p ~/.config/alacritty/themes
cp ports/alacritty/themes/alacritty-colors-dusk.toml ~/.config/alacritty/themes/twilight-colors.toml
cp ports/alacritty/themes/alacritty-style.toml ~/.config/alacritty/themes/twilight-style.toml
```

For Dawn, copy `alacritty-colors-dawn.toml`. In `~/.config/alacritty/alacritty.toml`:

```
[general]
import = ["~/.config/alacritty/themes/twilight-colors.toml", "~/.config/alacritty/themes/twilight-style.toml"]
```

What `alacritty.toml` sets itself wins over an import: remove its `[colors]`, and any `[window] opacity` or `padding`, `[font] offset` or `[cursor]` that repeats the style file. If another program writes your Alacritty colors, turn that off and remove its import.

To remove it, delete the import and both files. Alacritty does not follow the dark or light mode of the desktop: to change flavor, copy the other file.

The port sets no font. The recommended one is Twilight Crystal Mono at 14 px, 10.5 pt; [typography.md](../../docs/design-system/typography.md) names the alternatives. The choice is yours.

### On a screen at 2x

The line height is 1.5 times the text, and Alacritty takes it as extra pixels that do not follow the scale of the screen. At 2x, set 5 in `alacritty.toml`:

```
[font]
offset = { x = 0, y = 5 }
```

With another font, use the number that makes the line 1.5 times the size of the text.

## Coverage

75 keys: 59 assigned, 16 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md).

The keys are those of the 0.17.0 documentation. They were tried in Alacritty 0.16.1, the version at hand: the 16 colors, bold, dim and the cursor in Dusk, and the background and cursor in Dawn. The margin, the line height and the bar cursor were tried in Alacritty 0.17.0, in Dusk, with Twilight Crystal Mono at 14 px: a line of 21 px and joined box drawing. Search, hints and the vi mode were not opened.

## Limits

- **The extra 2 px between lines are for Twilight Crystal Mono at 1x.** A denser screen or another font needs its own number ([above](#on-a-screen-at-2x)).
- **The current search match has no Gold outline:** a cell has no border.
- **Bold text in a color takes its bright variant:** one switch does both.
- **A title bar drawn by the window** has the toolkit's colors; only dark or light can be chosen.
- **In Dawn, the letter under the block cursor has 4.26:1,** under 4.5:1. The palette sets it, not the port.

## Versions

| | Version |
| --- | --- |
| This port | 1.2.0 |
| Alacritty | 0.17.0 |
| Twilight Theme | 1.37.0 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| Noctalia's Alacritty template from an installed system, for structure only | Noctalia 5.8.0 | 2026-12-29 |
| [Manual, `alacritty.5.scd`](https://github.com/alacritty/alacritty/tree/v0.17.0/extra/man) | v0.17.0 | 2026-12-31 |
