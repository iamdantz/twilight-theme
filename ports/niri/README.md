# Twilight Theme for niri

Themes the borders, indicators, corners, shadows and animations of niri, in Dusk and Dawn.

## Install

With Noctalia, follow [its guide](../noctalia/README.md#install): it changes the colors with the mode.

Without it, from the root of this repository:

```
cp ports/niri/themes/niri-colors-dusk.kdl ~/.config/niri/twilight-colors.kdl
cp ports/niri/themes/niri-style.kdl ~/.config/niri/twilight-style.kdl
```

For Dawn, copy `niri-colors-dawn.kdl`. Then add at the end of `~/.config/niri/config.kdl`, so that it wins over what comes before:

```
include "twilight-colors.kdl"
include "twilight-style.kdl"
```

Run `niri validate`. The two files are independent. Open the applications again, since `prefer-no-csd` acts on new windows.

## Coverage

76 keys: 50 assigned, 26 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md).

The active window has a 2 px `accent-focus` border, the rest Edge, and one that asks for attention Sky. Tiled windows are square; floating ones have 8 px corners and a shadow. Windows fade in and out without growing.

Tried with niri built from the `v26.04` tag: `niri validate` accepts both flavors on top of the default configuration, and the borders of tiled windows and the background were seen on screen. Floating windows, the tab indicator, the insert hint, the window switcher and the animations were not watched.

## Limits

- **Inactive windows have a 2 px outline** where the rules ask for 1 px: one width serves every window.
- **The window switcher marks less.** niri draws the highlight at half strength over its own black backdrop, and fades the attention color too.
- **The overview zooms.** niri has no other effect for it.
- **The fade of windows is a custom shader.** niri does not promise that shaders keep working in later versions; if it fails, windows grow from 50 % again.
- **niri's own dialogs and hints** keep their colors: they are constants in its code.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| niri | 26.04 |
| Twilight Theme | 1.31.1 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| The default configuration of an installed system, for structure only | 26.04 | 2026-12-29 |
| [Documentation](https://github.com/niri-wm/niri/tree/v26.04/docs/wiki) | Tag v26.04 | 2026-12-29 |
| [Code](https://github.com/niri-wm/niri/tree/v26.04) | Tag v26.04 | 2026-12-29 |
