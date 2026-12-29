# Twilight Theme for Noctalia

Themes the Noctalia shell in Dusk (dark mode) and Dawn (light mode), and hands niri, GTK and Alacritty the file of the current mode.

## Install

These steps install the whole desktop: this port and those of [niri](../niri/README.md), [GTK](../gtk/README.md) and [Alacritty](../alacritty/README.md). To leave a program out, skip its step and delete its table from `twilight-theme.toml`.

`~/.config` stands for `$XDG_CONFIG_HOME`. Run the commands from the root of this repository. Colors and style are separate files, so either can be installed without the other.

**1. Save what you have.**

```
mkdir -p ~/twilight-backup
for d in noctalia niri alacritty gtk-3.0 gtk-4.0; do [ -d ~/.config/$d ] && cp -a ~/.config/$d ~/twilight-backup/; done
[ -f ~/.local/state/noctalia/settings.toml ] && cp -a ~/.local/state/noctalia/settings.toml ~/twilight-backup/
```

**2. Copy the files.**

```
C=~/.config
mkdir -p $C/noctalia/palettes $C/noctalia/twilight $C/niri $C/alacritty/themes $C/gtk-3.0 $C/gtk-4.0
cp ports/noctalia/themes/Twilight.json $C/noctalia/palettes/
cp ports/noctalia/themes/noctalia-theme.toml $C/noctalia/twilight-theme.toml
cp ports/noctalia/themes/noctalia-style.toml $C/noctalia/twilight-style.toml
cp ports/noctalia/themes/noctalia-colors-*.toml ports/niri/themes/niri-colors-*.kdl $C/noctalia/twilight/
cp ports/alacritty/themes/alacritty-colors-*.toml ports/gtk/themes/*.css $C/noctalia/twilight/
cp ports/niri/themes/niri-style.kdl $C/niri/twilight-style.kdl
cp ports/alacritty/themes/alacritty-style.toml $C/alacritty/themes/twilight-style.toml
```

Noctalia loads every `.toml` in its folder. From the files in `noctalia/twilight/` it writes `twilight-colors.*` and `twilight.css` for each program, and writes them again when the mode changes. Do not edit those.

| File | Holds | Without it |
| --- | --- | --- |
| `palettes/Twilight.json` | The palette | Nothing works |
| `twilight-theme.toml` | Chooses the palette and declares the templates | The palette must be chosen by hand, and no other program changes |
| `twilight-style.toml` | Corners, lines, opacity, shadows, movement | Noctalia keeps its own shapes; colors do not change |

**3. Turn off Noctalia's own templates** for the programs this port themes, or both will write to them. In `~/.config/noctalia/*.toml` and `~/.local/state/noctalia/settings.toml`, take `alacritty`, `niri`, `gtk3` and `gtk4` out of `[theme.templates] builtin_ids`.

**4. Connect the programs.** Replace the line that names Noctalia's file, where there is one.

- niri, at the end of `~/.config/niri/config.kdl`, so that it wins over what comes before. Replaces `include "noctalia.kdl"`:

  ```
  include optional=true "twilight-colors.kdl"
  include "twilight-style.kdl"
  ```

- Alacritty, in `~/.config/alacritty/alacritty.toml`. Replaces `themes/noctalia.toml`:

  ```
  [general]
  import = ["~/.config/alacritty/themes/twilight-colors.toml", "~/.config/alacritty/themes/twilight-style.toml"]
  ```

- GTK, as the first line of `~/.config/gtk-3.0/gtk.css` and of `~/.config/gtk-4.0/gtk.css`. Replaces `@import url("noctalia.css");`:

  ```
  @import url("twilight.css");
  ```

  GTK 3 also needs the `adw-gtk3` theme installed.

**5. Clear what wins over the port.** Noctalia reads `~/.local/state/noctalia/settings.toml` last, and it holds everything chosen in the Settings window. This prints each key of the port that something else overrides:

```
noctalia config export > /tmp/noctalia-now.toml
python3 - <<'PY'
import pathlib, tomllib
def flat(t, p=()):
    for k, v in t.items():
        if isinstance(v, dict): yield from flat(v, (*p, k))
        else: yield (*p, k), v
now = dict(flat(tomllib.loads(pathlib.Path("/tmp/noctalia-now.toml").read_text())))
for f in sorted((pathlib.Path.home() / ".config/noctalia").glob("twilight-*.toml")):
    for k, v in flat(tomllib.loads(f.read_text())):
        if now.get(k) != v: print(f.name, ".".join(k), "is", now.get(k), "and should be", v)
PY
```

Quit Noctalia, delete those keys from `settings.toml` and start it again. Repeat until nothing is printed. Other `.toml` files in Noctalia's folder load in alphabetical order, so one that sorts after `twilight-` also wins. The fragments theme the bar named `default`; if yours has another name, change `[bar.default]` in `twilight-style.toml` and in both `twilight/noctalia-colors-*.toml`.

**6. Set the mode, the wallpaper and the lock screen.**

```
noctalia msg theme-mode-set dark
noctalia msg wallpaper-set "color:#090c0f"
```

Dawn is `light`, with `color:#dcdee0`. The wallpaper does not follow the mode: change both.

For the box on the lock screen, quit Noctalia and write the values of [`noctalia-login-box.toml`](themes/noctalia-login-box.toml) in the entry `[lockscreen_widgets.widget."lockscreen-login-box@<monitor>".settings]` that `settings.toml` already has. The entry appears after the first start. Do not copy that file into Noctalia's folder: it would create a second box.

**7. Check.** `noctalia config validate` and `niri validate` must both succeed. Then open the applications again: GTK reads its colors when it starts, and `prefer-no-csd` acts on new windows.

**To remove it,** delete the files named `twilight*` from those five folders and `palettes/Twilight.json`, and restore the backup.

**Fonts.** The port sets none. The recommended ones are Twilight Crystal for the interface and Twilight Crystal Mono for the terminal; [typography.md](../../docs/design-system/typography.md) names the alternatives. The choice is yours.

## Coverage

219 keys: 158 assigned, 61 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md). Of the omitted ones, 36 are colors that Noctalia computes and no key sets.

`primary` and `secondary` are `accent-text`, because Noctalia uses each of them for text and for fills. Panels are Raised and the bar is Shell. The current workspace is Ink, the others Subtle, and one that asks for attention is Sky.

Tried with Noctalia built from the `v5.8.0` tag, inside niri 26.04, at 1920×1080 and 100 %, in both flavors:

- `noctalia config validate` accepts the fragments, and `noctalia theme --both` printed the final colors that this document quotes.
- Seen on screen: the bar, control center, launcher, a notification with two buttons, session panel, Settings and, in Dusk, the lock screen.
- A change of mode rewrote the files of Noctalia, niri, Alacritty and GTK.
- The contrast check of `community-palettes` passes its 14 pairs. The lowest is 5.48:1.

Not tried: the dock, the clipboard, the screenshot tool, the volume and brightness indicators, or a computer with sound, battery and network. Their keys come from the documentation and the code.

Accent on a 1920×1080 screen, where the limit is 2 %:

| View | Accent | How |
| --- | --- | --- |
| Control center with its six shortcuts on, the worst case | 1.96 % | [Screen](screens/bar-and-panel.json) |
| Settings, over its own window | 1.57 % | Pixels of a capture |
| Launcher | 0.36 % | [Screen](screens/launcher.json) |
| Notification | 0.05 % | [Screen](screens/notification.json) |

## Limits

What Noctalia prevents, and what is seen:

- **Several accent fills in a panel.** Everything on or chosen is filled with `primary`: shortcuts, tabs, switches, the current page. §5 of the color rules allows one fill per view. The area stays under its limit.
- **Accent on text that is not interactive.** Panel titles, the clock of the control center, weekend days and graphs.
- **The chosen result in the launcher** is on a brown that Noctalia mixes, `#604736` in Dusk and `#c3ae9a` in Dawn, instead of `selection`. Its title has 4.52:1 and 4.51:1, where Dusk asks accent text for 7:1. Results have no second line, because Noctalia would draw it at 3.06:1.
- **Hint text in fields** is faded to 4.01:1 in Dusk and 3.36:1 in Dawn, under 4.5:1.
- **Accent text on a hovered row** has 5.27:1 in Dusk and 3.47:1 in Dawn.
- **The focus is not visible on a switch or check box that is on:** the ring and the fill are the same color.
- **The main button turns Edge under the pointer,** like the rest, and not `accent-pressed`.
- **Square panels, notifications and menus,** where the rules give 8 px. One multiplier serves every corner, and buttons, fields and cards must be square. Switches and sliders keep their curve.
- **No shadows.** Noctalia's are black, with a fixed offset and blur.
- **Cards have a Control outline** and not an Edge one: one color serves dividers and the edges of controls.
- **Panels that float.** The ones attached to the bar draw concave corners.
- **Some panels and notifications slide as they appear,** with Noctalia's own curve. Only the speed can be set.
- **Empty workspaces are hidden.** Noctalia fades them to 3.66:1 in Dawn. The keyboard still reaches them.
- **A bar thicker than 40 px** shows Raised in the middle: it is painted Shell with its border, which goes up to 20 px on each side.
- **A terminal themed by Noctalia's own template** gets `accent-text` in the cursor. The Alacritty port has the exact one.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| Noctalia | 5.8.0 |
| Twilight Theme | 1.31.1 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| A palette, templates and configuration of an installed system, for structure only | 5.8.0 | 2026-12-29 |
| [Documentation](https://github.com/noctalia-dev/noctalia-docs), `src/content/docs/noctalia/v5.8.0/` | Commit 6b733b1 | 2026-12-29 |
| [Code](https://github.com/noctalia-dev/noctalia/tree/v5.8.0) | Tag v5.8.0, commit 102ad37 | 2026-12-29 |
| [Contrast check of the community palettes](https://github.com/noctalia-dev/community-palettes) | Commit e67cef0 | 2026-12-29 |
