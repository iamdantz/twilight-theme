# Twilight Theme for zsh-syntax-highlighting

Colors for what you type in zsh, for Dusk and Dawn. The styles name the sixteen colors of the terminal and no hex value, so one file serves both flavors and follows the terminal's theme.

## Install

The terminal needs a Twilight Theme palette, from its own port. From the root of this repository:

```
mkdir -p ~/.config/zsh
cp ports/zsh-syntax-highlighting/themes/twilight.zsh ~/.config/zsh/
```

In `~/.zshrc`, next to the line that loads the plugin:

```
source ~/.config/zsh/twilight.zsh
```

The order of the two does not matter: the plugin only fills the styles that are not set. A style your `~/.zshrc` sets after this line wins. Open a new shell to see it.

Brackets are colored only if you turn that highlighter on, before the plugin loads: `ZSH_HIGHLIGHT_HIGHLIGHTERS=(main brackets)`. Comments need `setopt INTERACTIVE_COMMENTS`.

To remove it, delete the line and the file.

## Coverage

61 keys: 48 assigned, 13 omitted with a reason, none unresolved. The full table is in [MAP.md](MAP.md).

The plugin's defaults use the same sixteen colors with other meanings: strings in yellow, commands in green, comments in bold black, which is Edge and has 1.57:1 on Canvas in Dusk.

Tried with zsh 5.9.3 and the plugin at 0.8.0, reading the colors zsh writes to the terminal: commands, unknown commands, reserved words, strings, a parameter inside a string, command substitution, globs, options, redirections, comments and existing paths. Nested brackets, history expansion and Dawn were not seen on screen.

## Limits

- **Options have no color.** Ember, the color of parameters, is not one of the sixteen.
- **Separators and redirections take the default text** and not Subtle: white is a surface in Dawn.
- **Inside double quotes, a parameter keeps the color of the string,** and so does the plain text of a command substitution: zsh ignores the default color over another one.
- **Comments are not italic:** the styles of zsh 5.9 have no italic.
- **The matching bracket is in reverse video:** the sixteen colors have no word highlight, and a cell has no outline.

## Versions

| | Version |
| --- | --- |
| This port | 1.0.0 |
| zsh-syntax-highlighting | 0.8.0 |
| Twilight Theme | 1.34.1 |

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| [Styles of the main highlighter](https://github.com/zsh-users/zsh-syntax-highlighting/blob/0.8.0/docs/highlighters/main.md) | 0.8.0 | 2026-12-30 |
| [Styles of the brackets highlighter](https://github.com/zsh-users/zsh-syntax-highlighting/blob/0.8.0/docs/highlighters/brackets.md) | 0.8.0 | 2026-12-30 |
| [Code of the highlighters](https://github.com/zsh-users/zsh-syntax-highlighting/tree/0.8.0/highlighters) | 0.8.0 | 2026-12-30 |
| [Character highlighting](https://zsh.sourceforge.io/Doc/Release/Zsh-Line-Editor.html#Character-Highlighting), read as `zshzle(1)` | zsh 5.9 | 2026-12-30 |
