# Twilight Theme for Starship

A two-line prompt for any shell that Starship supports, for Dusk and Dawn. The styles name the sixteen colors of the terminal and no hex value, so one file serves both flavors and follows the terminal's theme.

There are two versions with icons: a calm one, where only a few things have color, and one with more color. A third file has words instead of icons.

```
~/projects/shop  git main  modified +25 -16  1m34s  aws prod
›
```

The first line is the context and the second one is for the command:

| Part | When it shows |
| --- | --- |
| Full path, with `~` for the home folder | Always |
| Branch, commits to push `↑` and to pull `↓` | In a repository |
| Marks for the changed files, then lines added and removed | With uncommitted changes |
| Duration | After a command of two seconds or more |
| AWS profile | With an AWS profile that has credentials |
| Active environment: Python, Conda, Nix and similar | While it is active |
| User and host | Over SSH. The user also shows as root |
| Container | Inside one |

Uncommitted changes are the usual state of a repository at work, so they stay quiet: one mark for each state that is present, with no count. It is Faint, except in the version with more color. The lines keep their color in all three.

| State | `twilight-icons.toml`, `twilight-color.toml` | `twilight-words.toml` |
| --- | --- | --- |
| Deleted | A square with a minus | `deleted` |
| New | A square with a plus | `new` |
| Modified, or its type changed | A square with a dot | `modified`, `type changed` |
| Renamed | A square with an arrow | `renamed` |
| Staged | The commit mark, a circle on a line | `staged` |
| In conflict | `1 conflicted`, in color | The same |

A conflict stops the work until someone solves it, so it is the only state with a count and a word, and it has color in every version.

`›` becomes `×` after a command that fails, so the error does not depend on color.

## Install

The terminal needs a Twilight Theme palette, from its own port: without it, the colors are the ones the terminal already has.

**1. Choose a file.** The three show the same things:

| File | Color | Labels | Font |
| --- | --- | --- | --- |
| `twilight-icons.toml` | Calm | Icons | Twilight Crystal Mono 1.008 or later, one with the icons of Nerd Fonts 3, or Symbols Nerd Font as a second font of the terminal |
| `twilight-color.toml` | [More color](#the-version-with-more-color) | Icons | The same |
| `twilight-words.toml` | Calm | Words: `git`, `aws` | Any |

[Twilight Crystal Mono](../../fonts/README.md#icons) has every icon of these files; in 1.007 they are smaller. If you see empty boxes, the font of the terminal lacks them: change it, or use the file with words.

AWS, Kubernetes, Helm, Java and PureScript have a word in every file. Their logos cannot be recognized at the size of a letter.

**2. Keep your configuration.** Starship reads one file, `~/.config/starship.toml`, and the next step replaces it. If you have one, copy it first:

```
cp ~/.config/starship.toml ~/.config/starship.backup.toml
```

**3. Copy the file,** from the root of this repository:

```
mkdir -p ~/.config
cp ports/starship/themes/twilight-icons.toml ~/.config/starship.toml
```

For another version, change the name of the first file.

To try it without replacing anything, set `STARSHIP_CONFIG` to the path of the file instead. On Windows, `~` is your user folder, and the same path applies.

The next prompt already uses it. If Starship is not yet in your shell, its [guide](https://starship.rs/guide/) has the line to add for each one.

**To go back,** copy the backup over `~/.config/starship.toml`, or delete the file if you had none.

### The version with more color

`twilight-color.toml` gives color to what has a meaning in the [design system](../../docs/design-system/color.md#6-colors), and leaves the rest as it is:

| Color | Meaning | In the prompt |
| --- | --- | --- |
| Cyan, Sea Salt | Auxiliary information, renamed | Branch, commit, environments, containers, versions of languages; renamed files |
| Blue, Sky | Remote references | Host, AWS and other clouds, Kubernetes, Docker, Terraform; commits to push and to pull |
| Green, Grove | Success, added | `›` after a command that ends well; new and staged files; lines added |
| Yellow, Gold | Warning, modified | Modified files; an operation in progress, such as a merge |
| Red, Coral | Error, removed | `×` after a command that fails; deleted files; lines removed |
| Magenta, Orchid | Conflict | Files in conflict |
| None | Titles, text and metadata | The path, in bold; the user; the duration; the labels in words |

An icon has the color of the value it labels. No state depends on color: each has its own icon or character.

### Turn modules on

Kubernetes, other clouds, Docker, Terraform, the exit code, background jobs, the time and the version of each language are off, with their format and colors ready. To see one, find its section and change one line:

```toml
[kubernetes]
disabled = false
```

Versions are off because they take space on every line and rarely change what you type.

### Add your own

Starship gives its own colors to the variables and commands you add, and one of them is a dimmed black that cannot be read. Set the style:

```toml
[env_var.STAGE]
format = '  [stage ](bright-black)[$env_value]($style)'
style = 'none'
```

For a `[custom.name]` module, use the same `style` and a `format` that starts with two spaces.

## Coverage

Starship has 111 modules, and all of them are in the inventory: 496 keys, 364 assigned, 132 omitted with a reason and none unresolved. The full table is in [MAP.md](MAP.md). It covers styles, formats, symbols and state texts. What a module detects, its time limits and its version format keep Starship's defaults.

In the calm versions, icons and labels are Faint, values take the default text and the path is bold. Color is only for lines added and removed, a conflict, an operation in progress and an error, and for a few warnings in modules that are off.

`twilight-color.toml` changes 166 of those keys. All its colors reach 5:1 or more on the background of the terminal, in both flavors.

Tried with Starship 1.28.1 on Linux, with the three files and no warning from Starship:

- **Prompts:** clean repository, changes, failed command, slow command, AWS, Kubernetes turned on, Python environment, SSH, merge conflict, detached HEAD, read-only folder and vi mode.
- **Modules one by one,** all turned on: 89 of them drew their text. The rest had nothing to show there, such as Mercurial, Jujutsu, Azure, Google Cloud or a battery, so their format was not seen.
- **Shells:** an interactive session in bash. The others were not tried. The vi mode was seen through Starship's own command.

Both versions with icons were seen in Ghostty 1.4.0 with its Twilight Theme port, in Dusk and Dawn, with Twilight Crystal Mono 1.008 at 14 px. The calm one was also seen in Alacritty, kitty, foot, Konsole, xterm and the terminals based on VTE and xterm.js.

## Limits

- **No total of changed files.** Starship counts them only by state. For a count, write `$count` in the texts of `[git_status]`.
- **The lines of new files do not count** until they are staged.
- **A root session has no color:** the rules have no role for it. The name `root` shows it.
- **Secondary text takes the default text** and not Subtle, since white is a surface in Dawn.
- **Bold text in a color may be brighter:** some terminals give it the bright variant. Only `×` uses it.
- **The words are in English.** They are the strings of `[git_status]` and `[git_state]`.
- **In a large repository,** counting files and lines takes time. If Starship warns about it, raise `command_timeout` or set `disabled = true` in `[git_metrics]`.
- **In xterm, the marks for changed files lose their right side:** it paints the next space over them. Use the file with words there.
- **The icons of `MAP.md`** need the same font as the prompt to be seen.

## Versions

| | Version |
| --- | --- |
| This port | 1.1.0 |
| Starship | 1.28.1 |
| Twilight Theme | 1.37.0 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| [Configuration schema](https://github.com/starship/starship/blob/v1.28.1/docs/public/config-schema.json) | 1.28.1 | 2026-12-30 |
| [Configuration](https://github.com/starship/starship/blob/v1.28.1/docs/config/README.md), the source of the [page](https://starship.rs/config/) | 1.28.1 | 2026-12-30 |
| [Style strings](https://github.com/starship/starship/blob/v1.28.1/docs/advanced-config/README.md#style-strings) | 1.28.1 | 2026-12-30 |
| [Code of the modules](https://github.com/starship/starship/tree/v1.28.1/src) | 1.28.1 | 2026-12-30 |
| [Icons of the Nerd Font preset](https://github.com/starship/starship/blob/v1.28.1/docs/public/presets/toml/nerd-font-symbols.toml) | 1.28.1 | 2026-12-30 |
| [Names of the glyphs](https://github.com/ryanoasis/nerd-fonts/blob/v3.5.1/glyphnames.json) | 3.5.1 | 2026-12-30 |
| `starship print-config --default` | 1.28.1 | 2026-12-30 |
