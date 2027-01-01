# Ports

Themes for applications, built from the [design system](../docs/design-system/README.md) with the [`twilight-port` skill](../.agents/skills/twilight-port/SKILL.md).

| Application | Version | Flavors | Port |
| --- | --- | --- | --- |
| Alacritty | 0.17.0 | Dusk, Dawn | [alacritty](alacritty/README.md) |
| Claude Code | 2.1.358 | Dusk, Dawn | [claude-code](claude-code/README.md) |
| Codex CLI | 0.180.0 | Dusk, Dawn | [codex](codex/README.md) |
| Ghostty | 1.4.0 | Dusk, Dawn | [ghostty](ghostty/README.md) |
| GTK | adw-gtk3 6.5, libadwaita 1.8 | Dusk, Dawn | [gtk](gtk/README.md) |
| niri | 26.04 | Dusk, Dawn | [niri](niri/README.md) |
| Noctalia | 5.8.0 | Dusk, Dawn | [noctalia](noctalia/README.md) |
| Starship | 1.28.1 | Dusk, Dawn | [starship](starship/README.md) |
| Warp | 0.2026.12.16.08.18 | Dusk, Dawn | [warp](warp/README.md) |
| zsh-syntax-highlighting | 0.8.0 | Dusk, Dawn | [zsh-syntax-highlighting](zsh-syntax-highlighting/README.md) |

Every port is a folder with the same files:

| File | Content |
| --- | --- |
| `README.md`, `CHANGELOG.md` | How to install it, what it covers, its limits, versions and sources |
| `port.json` | The application and its exact version, the flavors, the sources and the files to generate |
| `inventory.json` | Every key the application accepts, what it changes and which source says so |
| `map.json`, `MAP.md` | What each key does, its role, its token and the rule behind it; `MAP.md` is generated |
| `template/` | The application's syntax, with holes instead of values |
| `themes/` | The files to install, generated |
| `screens/` | What a window shows with the port, for the accent, shape and motion checks |

`port.py build` writes the generated files and `port.py check` measures the port. Neither `themes/` nor `MAP.md` is edited by hand.
