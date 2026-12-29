# Twilight Theme for niri

Themes the borders, indicators, corners, shadows and animations of niri, in Dusk and Dawn.

## Install

This port needs only niri. Two other ports go well with it, both optional and with their own guide:

- [Noctalia](../noctalia/README.md): the bar, panels and notifications, if you use that shell.
- [GTK](../gtk/README.md): the colors of GTK applications.

Run the commands from the root of this repository.

**1. Copy the files.** For Dawn, use `niri-colors-dawn.kdl`.

```
cp ~/.config/niri/config.kdl ~/.config/niri/config.kdl.before-twilight
cp ports/niri/themes/niri-colors-dusk.kdl ~/.config/niri/twilight-colors.kdl
cp ports/niri/themes/niri-style.kdl ~/.config/niri/twilight-style.kdl
```

**2. Include them** at the end of `~/.config/niri/config.kdl`, so that they win over what comes before:

```
include "twilight-colors.kdl"
include "twilight-style.kdl"
```

The first has the colors, the second the corners, shadows and animations. Either works without the other.

**3. Check.** `niri validate` must succeed. Then open the applications again: `prefer-no-csd` acts on new windows.

**To remove it,** delete both lines and both files.

### Optional: change with Noctalia's mode

If you use Noctalia, with or without its Twilight port, it can write `twilight-colors.kdl` for the current mode: Dusk in dark mode, Dawn in light mode.

```
mkdir -p ~/.config/noctalia/twilight
cp ports/niri/themes/niri-colors-*.kdl ~/.config/noctalia/twilight/
cp ports/niri/themes/niri-noctalia.toml ~/.config/noctalia/twilight-niri.toml
```

Take `niri` out of `[theme.templates] builtin_ids` in Noctalia's configuration, and `include "noctalia.kdl"` out of `config.kdl`, or its own template will compete with this one. To undo it, delete `twilight-niri.toml` and `twilight/niri-colors-*.kdl`.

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
| This port | 1.1.0 |
| niri | 26.04 |
| Twilight Theme | 1.34.0 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| The default configuration of an installed system, for structure only | 26.04 | 2026-12-29 |
| [Documentation](https://github.com/niri-wm/niri/tree/v26.04/docs/wiki) | Tag v26.04 | 2026-12-29 |
| [Code](https://github.com/niri-wm/niri/tree/v26.04) | Tag v26.04 | 2026-12-29 |
| [Noctalia documentation](https://github.com/noctalia-dev/noctalia-docs), user templates | 5.8.0, commit 6b733b1 | 2026-12-29 |
