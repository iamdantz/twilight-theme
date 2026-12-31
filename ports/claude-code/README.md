# Twilight Theme for Claude Code

Dusk and Dawn for Claude Code, the terminal application. Each flavor is one theme file with the colors of the interface: text, states, modes, diffs, messages, selection, side panel and subagents.

## Install

You need a terminal with 24-bit color. Claude Code does not paint the background of the window, so use Dusk in a dark terminal and Dawn in a light one. The terminal does not need Twilight.

**1. Note your current theme.** Type `/theme` in Claude Code. The mark `✔` shows it. Press `Esc` to leave.

**2. Copy the themes,** from the root of this repository. On Linux and macOS:

```
mkdir -p ~/.claude/themes
cp ports/claude-code/themes/twilight-*.json ~/.claude/themes/
```

On Windows, in PowerShell:

```
New-Item -ItemType Directory -Force "$HOME\.claude\themes"
Copy-Item ports\claude-code\themes\twilight-*.json "$HOME\.claude\themes"
```

If you set `CLAUDE_CONFIG_DIR`, use the `themes` folder inside it.

**3. Choose the theme.** Type `/theme` again and pick *Twilight Dusk* or *Twilight Dawn*. If they are not in the list, restart Claude Code once. The choice is saved in your settings as `custom:twilight-dusk` or `custom:twilight-dawn`.

### Change between Dusk and Dawn

Claude Code cannot follow the light or dark mode with custom themes. Its *Auto* option only uses the factory ones. Change the flavor with `/theme`, or choose it when you open a session, without changing your settings:

```
claude --settings '{"theme":"custom:twilight-dawn"}'
```

### Go back

Type `/theme` and pick the theme you noted in step 1. Then you can delete the two files:

```
rm ~/.claude/themes/twilight-dusk.json ~/.claude/themes/twilight-dawn.json
```

If you delete them first, Claude Code shows its factory colors until you pick a theme.

### In tmux

Claude Code uses 256 colors inside tmux, and the colors of the theme become approximate. If your tmux has 24-bit color, set `CLAUDE_CODE_TMUX_TRUECOLOR=1` before you open Claude Code.

## Coverage

72 tokens, all those in the editor of `/theme`: all assigned, none omitted or unresolved. The full table is in [MAP.md](MAP.md). The port sets colors only: no shortcut, status line, hook or behavior.

### Seen on screen

Tried on Linux with Claude Code 2.1.358, in an empty configuration folder and with a local server in place of the API. First, a theme with a different color in each token showed what each one paints: 43 of the 72 appeared.

Then both flavors were loaded and the colors that Claude Code sends to the terminal were compared with the map. All of them are colors of the theme, or one of those under [Limits](#limits) that no token changes. The screens:

- the start with its mascot, `/theme` with its sample diff, the theme editor and `/config`;
- plan mode, auto mode, and the input box with `!`;
- an answer with inline code and code blocks, and a permission prompt;
- an edit with its diff and changed words, a failed command and a request in progress;
- the word `ultrathink`, eight subagents, the diff panel and selected text.

### Only in the documentation

These tokens did not appear in the trials. Their colors follow what the documentation says they paint:

- **Usage meter:** `rate_limit_fill` and `rate_limit_empty`. It needs an account.
- **Labels:** `ide`, `merged`, `remember`, `briefLabelYou` and `briefLabelClaude`.
- **Backgrounds:** `memoryBackgroundColor` and `userMessageBackgroundHover`.
- **Rejected edits:** `diffAddedDimmed` and `diffRemovedDimmed`. The diff of a rejected edit used the colors of a normal one.
- **Shimmer variants:** those of `inactive`, `permission`, `promptBorder`, `fastMode`, `warning` and the rainbow.

### Without documentation

Six tokens are in the editor of `/theme`, but the documentation does not describe them and they did not appear: `background`, `chromeYellow`, `professionalBlue`, `skill`, `claudeBlue_FOR_SYSTEM_SPINNER` and its shimmer. They take Subtle, a neutral that can be read as text.

### Not tried

macOS, Windows, and how each terminal draws the colors it receives.

## Limits

**What the terminal decides**

- **Most text and the background are the terminal's:** the text of answers, what you type, titles, most menus and line numbers. Their contrast depends on its colors.
- **A code block with a language** uses the sixteen colors of the terminal. In a shell command, most words keep the default color, so the block can look like the text around it. A fenced block without a language is Grove, like inline code, and one made only with indentation is plain text.
- **Paths that Claude writes without code marks** look like any other text.
- **The border of the input box can fall below 3:1** on a dark background that is lighter than Dusk's: 2.74:1 on `#282c34`. On Twilight's own backgrounds it is 3.53:1 or more.

**What Claude Code decides**

- **Code in diffs and files has the colors of Claude Code,** Monokai Extended in Dusk and GitHub in Dawn. No token changes them. On the diff backgrounds of Twilight, code keeps at least 7.49:1 in Dusk and 4.72:1 in Dawn.
- **On unchanged lines and new files, in Dusk,** keywords reach 5.41:1 and numbers 6.83:1, under the 7:1 of Twilight. In `/theme`, `Ctrl+T` turns these colors off.
- **The name of Opus in `/model`** has a fixed color: 5.74:1 in Dusk and 2.72:1 in Dawn.
- **No code block has a background or an outline.** Claude Code has no token for them.
- **The mascot is three lines tall,** over the 24 px that Twilight sets for an emblem, and nothing changes its size.

**What one token for several uses costs**

- **Auto mode is Gold,** like a warning, because both share a token. Its name is always beside it.
- **The activity indicator has the accent,** as Claude Code calls that token its accent. With the mascot in view, it takes about 0.5 % of a 1280 × 800 window, under the limit of 2 %.
- **The indicator does not shimmer.** Its two colors are equal, and only the symbol moves. To stop it, set `prefersReducedMotion` to `true` in your settings.
- **The other modes and `ultrathink` have no color of their own.** They are in Ink and differ by their name.
- **The line and the title of permission prompts are Grove,** because they share a token with inline code. It does not mean success there.
- **Red and pink subagents look the same.** Twilight has six series colors and Claude Code has eight names. Both take Faint, and the name is written on it.
- **In Dawn, the end of the usage meter is 2.32:1 from its track.** The palette sets it, and the view also writes the value.

## Versions

| | Version |
| --- | --- |
| This port | 1.1.0 |
| Claude Code | 2.1.358 |
| Twilight Theme | 1.38.0 |

Claude Code ignores tokens it does not know, without a message. A later version can add tokens, which keep the factory color until the port is updated.

## Sources

| Source | Version | Consulted |
| --- | --- | --- |
| [Create a custom theme](https://code.claude.com/docs/en/terminal-config#create-a-custom-theme) | read on 2026-12-31 | 2026-12-31 |
| [Settings reference](https://code.claude.com/docs/en/settings-reference) and [environment variables](https://code.claude.com/docs/en/env-vars) | read on 2026-12-31 | 2026-12-31 |
| [Fullscreen rendering](https://code.claude.com/docs/en/fullscreen) | read on 2026-12-31 | 2026-12-31 |
| The editor of `/theme` and the application | 2.1.358 | 2026-12-31 |
