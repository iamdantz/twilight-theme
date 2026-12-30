# Twilight Theme for GTK

Colors for GTK 3 applications with the adw-gtk3 theme, and for GTK 4 applications with libadwaita, in Dusk and Dawn.

## Install

This port needs only GTK, on any desktop. GTK 3 applications also need the `adw-gtk3` theme installed.

Run the commands from the root of this repository.

**1. Copy the files.** For Dawn, use the `dawn` files, `prefer-light` and `adw-gtk3`.

```
mkdir -p ~/.config/gtk-3.0 ~/.config/gtk-4.0
cp ports/gtk/themes/gtk3-dusk.css ~/.config/gtk-3.0/twilight.css
cp ports/gtk/themes/gtk4-dusk.css ~/.config/gtk-4.0/twilight.css
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
gsettings set org.gnome.desktop.interface gtk-theme adw-gtk3-dark
```

**2. Import them.** Put this line first in `~/.config/gtk-3.0/gtk.css` and in `~/.config/gtk-4.0/gtk.css`. Create the files if they do not exist:

```
@import url("twilight.css");
```

**3. Set the desktop's accent color.** Chromium browsers such as Brave, with the GTK theme chosen in their settings, draw their focus ring from it. It is blue by default.

```
gsettings set org.gnome.desktop.interface accent-color orange
```

**4. Open the applications again.** GTK reads its colors when it starts.

**To remove it,** delete that line and both `twilight.css`, and choose another theme. The accent color goes back with `gsettings reset org.gnome.desktop.interface accent-color`.

### Optional: change with Noctalia's mode

If you use Noctalia, with or without its Twilight port, it can write both `twilight.css` for the current mode: Dusk in dark mode, Dawn in light mode.

```
mkdir -p ~/.config/noctalia/twilight
cp ports/gtk/themes/gtk*.css ~/.config/noctalia/twilight/
cp ports/gtk/themes/gtk-noctalia.toml ~/.config/noctalia/twilight-gtk.toml
```

Take `gtk3` and `gtk4` out of `[theme.templates] builtin_ids` in Noctalia's configuration, and `@import url("noctalia.css");` out of both `gtk.css`, or its own templates will compete with this one. To undo it, delete `twilight-gtk.toml` and `twilight/gtk*.css`.

## Coverage

98 keys: 80 assigned, 18 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md). It themes colors only. Its two rules for widgets, the outline of a card in GTK 4 and the background of a menu bar in GTK 3, use those same colors.

Tried in Dusk with the libadwaita 1.9.0 demo and the GTK 3 widget factory with adw-gtk3 6.5, and in Dawn with the libadwaita demo. The tab strip was tried in both flavors with Brave Origin 1.101.68. Accent area was not measured.

## Limits

- **More than one accent fill in a view:** GTK fills switches, check boxes, sliders and progress with the accent color. In both flavors it is `accent-text`, since the same color marks and fills.
- **Selected rows** are a 25 % tint of the accent, not `selection`.
- **Round corners** in buttons, fields and cards: no color key changes them.
- **Buttons have no outline,** so their edge is only a slightly different fill.
- **Secondary text looks like the rest:** GTK has no color for it, and fading it would lower its contrast.
- **A card inside a dialog is Canvas** and not Raised: there is one card color.
- **The line under the header bar** is a mix of Ink and Shell, not Edge.
- **Chromium browsers** make their own shades from the desktop's accent color, so the focus ring is a darker orange and their settings pages have a brown background. The tab strip and the toolbar do take the port's colors.
- **Applications with their own stylesheet** may ignore some colors.

## Versions

| | Version |
| --- | --- |
| This port | 1.2.0 |
| GTK themes | adw-gtk3 6.5, libadwaita 1.8 |
| Twilight Theme | 1.34.0 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| Noctalia's GTK templates from an installed system, for structure only | Noctalia 5.8.0 | 2026-12-29 |
| [adw-gtk3 styles](https://github.com/lassekongo83/adw-gtk3/tree/v6.5/src/sass) | v6.5 | 2026-12-29 |
| [libadwaita CSS variables](https://github.com/GNOME/libadwaita/blob/1.8.0/doc/css-variables.md) | 1.8.0 | 2026-12-29 |
| [Noctalia documentation](https://github.com/noctalia-dev/noctalia-docs), user templates | 5.8.0, commit 6b733b1 | 2026-12-29 |
