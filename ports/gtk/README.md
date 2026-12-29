# Twilight Theme for GTK

Colors for GTK 3 applications with the adw-gtk3 theme, and for GTK 4 applications with libadwaita, in Dusk and Dawn.

## Install

With Noctalia, follow [its guide](../noctalia/README.md#install): it changes the colors with the mode.

Without it, install `adw-gtk3` and, from the root of this repository:

```
mkdir -p ~/.config/gtk-3.0 ~/.config/gtk-4.0
cp ports/gtk/themes/gtk3-dusk.css ~/.config/gtk-3.0/twilight.css
cp ports/gtk/themes/gtk4-dusk.css ~/.config/gtk-4.0/twilight.css
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
gsettings set org.gnome.desktop.interface gtk-theme adw-gtk3-dark
```

For Dawn, use the `dawn` files, `prefer-light` and `adw-gtk3`. Put this line first in both `gtk.css` files, and open the applications again:

```
@import url("twilight.css");
```

## Coverage

98 keys: 80 assigned, 18 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md). It themes colors only: the port adds no rules of its own to the widgets.

Tried in Dusk with the libadwaita 1.9.0 demo and the GTK 3 widget factory with adw-gtk3 6.5, and in Dawn with the libadwaita demo. Accent area was not measured.

## Limits

- **More than one accent fill in a view:** GTK fills switches, check boxes, sliders and progress with the accent color. In both flavors it is `accent-text`, since the same color marks and fills.
- **Selected rows** are a 25 % tint of the accent, not `selection`.
- **Round corners** in buttons, fields and cards: no color key changes them.
- **Buttons have no outline,** so their edge is only a slightly different fill.
- **Secondary text looks like the rest:** GTK has no color for it, and fading it would lower its contrast.
- **A card inside a dialog is Canvas** and not Raised: there is one card color.
- **The line under the header bar** is a mix of Ink and Shell, not Edge.
- **Applications with their own stylesheet** may ignore some colors.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| GTK themes | adw-gtk3 6.5, libadwaita 1.8 |
| Twilight Theme | 1.31.1 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| Noctalia's GTK templates from an installed system, for structure only | Noctalia 5.8.0 | 2026-12-29 |
| [adw-gtk3 styles](https://github.com/lassekongo83/adw-gtk3/tree/v6.5/src/sass) | v6.5 | 2026-12-29 |
| [libadwaita CSS variables](https://github.com/GNOME/libadwaita/blob/1.8.0/doc/css-variables.md) | 1.8.0 | 2026-12-29 |
