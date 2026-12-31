# Twilight Theme construction: typography

How the typographic values were derived and measured.

The companion document, [design-system/typography.md](../design-system/typography.md), states the type rules. This one derives the numbers they are built on: the size of body text, the smallest size of each weight, the scale, leading, the prose container, figures and the size of code in editors. Every number below is printed by [`fonts/scripts/typography.py`](../../fonts/scripts/typography.py) from the built fonts and the decided parameters of §11, which also writes them to [typography/twilight.json](../../typography/twilight.json); the font workflow runs it on every change to the fonts. Names follow [design-system/typography.md §3](../design-system/typography.md#3-names): steps `xs` to `6xl`, with `base` for body text.

---

## 1. Method in one page

1. **Sizes are set by visual angle, not by habit.** Reading speed is at its maximum only when the x-height subtends at least the critical print size, 0.2°. On screens and slides, `base` is the smallest size that reaches it, and on screens never smaller than the reader's default size. Pages take the size style guides set for them, 12 pt, which reaches it on paper.
2. **Floors are set by the pixel.** Each weight has a smallest size, the first whole pixel size at which both its stems and its narrowest counters are at least one pixel wide. Below it, strokes blur into partial pixels, so the text shows a lower contrast than its color guarantees, or counters fill in. Where there are no pixels, on slides, the floor is the angle the Regular floor subtends on a desktop screen.
3. **The scale is the strongest one the floors allow.** `base` is body text and `xs` sits on the floor, two steps below; the ratio follows from those two sizes. Every step is then checked against the top of the fluent range and against the narrowest screen.
4. **Leading is taken from the font and from WCAG.** `tight` is the font's own line, so box drawing taken from the font joins across lines; `default` is WCAG's 1.5; no leading is allowed at which two lines can touch.
5. **The prose container is counted in characters of real text**, then converted to em, because Twilight Crystal's zero is wider than its average character.
6. **Code editors and terminals** get two font sizes for their settings: the smallest at which the Mono grid lands on whole pixels, and one at least as large as each system's default editor shows code, on the cleanest grid. Their leading is `default`, and their margin the smallest space of the rules that is wider than the gap between two words.

Designer decisions and their sources are listed in §11; everything else is measured.

---

## 2. The fonts' own numbers

| | Twilight Crystal | Twilight Crystal Mono |
|---|---|---|
| x-height | 0.496 em | 0.496 em |
| Cap height | 0.668 em | 0.668 em |
| Natural line (ascender to descender, no line gap) | 1.300 | 1.300 |
| Lines touch below (tallest letter ĺ over deepest letter Ģ) | 1.153 | 1.129 |
| Figures by default | proportional, 0.407 to 0.648 em | tabular, 0.632 em |
| Tabular figures (`tnum`) | 0.632 em | 0.632 em |
| Zero (the CSS `ch` unit) | 0.648 em | 0.632 em |

The two fonts share x-height and cap height, so code set inside text at the same size matches it with no adjustment. Twilight Crystal's tabular figures are exactly one Mono cell wide, so numbers in a table line up with numbers set in Twilight Crystal Mono.

---

## 3. Viewing geometry

The same CSS pixel covers a different angle depending on the device and how far away it is read. Four geometries are measured:

| Geometry | Unit | Angle of one unit | Basis |
|---|---|---|---|
| `desktop` | CSS pixel | 0.02132° | The CSS reference pixel: one pixel at 96 dpi seen from 28 inches |
| `handheld` | CSS pixel | 0.02842° | A pixel of 1/160 inch (the density-independent pixel of handheld systems) at 32 cm, the measured mean distance at which people read web pages on a phone |
| `page` | point | 1/72 inch at 40 cm on paper; 4/3 px on a desktop screen at 100 % zoom | Pages read printed or on screen |
| `slide` | percentage of the slide's height | seen from 6 slide heights | The farthest viewer for content that must be read, by the 4/6/8 rule of audiovisual room design |

A CSS pixel on a phone covers a third more angle than on a desktop screen, so the same size in pixels looks larger on a phone. The width of the viewport does not tell the two geometries apart: a phone in landscape and a narrow desktop window can have the same width.

A slide is one case of text read from a distance. For any such text (a poster, a sign) seen from at most D, the critical print size is an x-height of D × tan 0.2°, a Twilight Crystal size of **<!-- fact:t.distance.base -->0.704 %<!-- /fact --> of D**; the floor angle of §5 gives <!-- fact:t.distance.floor -->0.446 %<!-- /fact --> of D, and the ratio is <!-- fact:t.distance.ratio -->1.2556<!-- /fact -->.

---

## 4. Body text

Body text needs an x-height of at least 0.2°, the critical print size, below which reading slows. On screens and slides the size is the smallest that reaches it, rounded up to whole pixels on screens and hundredths of a percent on slides; on screens it is never smaller than the browser's default of 16 px:

| Geometry | x-height needed | Smallest size | `base` | x-height at `base` |
|---|---|---|---|---|
| `desktop` | 9.38 px | 19 px | **19 px** | 0.201° |
| `handheld` | 7.04 px | 15 px | **16 px** (the default) | 0.226° |
| `page` | 1.40 mm on paper | 8 pt | **12 pt** (decided) | 0.301° on paper |
| `slide` | 2.09 % of the slide height | 4.23 % | **4.23 %** | 0.200° |

The browser default of 16 px meets the critical print size on handhelds but not on desktop screens, where it gives 0.169°. On a slide 7.5 inches high (540 pt), 4.23 % is 22.8 pt.

Pages are read on paper of every size and on screens at every zoom, so no single viewing distance fits them. They take the size style guides give body text, 12 pt (the size APA Style gives Aptos and Times New Roman, the largest it lists), which is 1.5 times the critical print size on a page held at 40 cm. On a desktop screen at 100 % zoom, 12 pt is 16 px, 0.169°; a zoom of 119 % reaches the critical print size there.

---

## 5. Floors: size × weight

A stroke narrower than one pixel is drawn as a partly covered pixel, so on a 1x screen it is lighter than its color: the contrast of the text drops below the contrast the color guarantees. A counter (the white inside e, a, s, B, g, 8, m, n, H) narrower than one pixel fills in. The floor of a weight is the smallest whole pixel size at which its lowercase stems and its narrowest counter are both at least one pixel. It is measured on the outlines, unhinted, at 1x, the worst case.

<!-- generated:floors -->
| Weight | Stem | Narrowest counter | Sans | Sans italic | Mono | Mono italic |
| --- | --- | --- | --- | --- | --- | --- |
| ExtraLight (200) | 0.054 em | 0.141 em (g) | 19 px | 19 px | 19 px | 19 px |
| Light (300) | 0.067 em | 0.135 em (g) | 15 px | 16 px | 15 px | 15 px |
| Regular (400) | 0.084 em | 0.128 em (g) | **12 px** | 13 px | 12 px | 12 px |
| Medium (500) | 0.106 em | 0.121 em (s) | 10 px | 10 px | 10 px | 10 px |
| SemiBold (600) | 0.122 em | 0.109 em (s) | 10 px | 9 px | 10 px | 10 px |
| Bold (700) | 0.139 em | 0.096 em (s) | 11 px | 11 px | 11 px | 11 px |
| ExtraBold (800) | 0.165 em | 0.077 em (s) | 13 px | 13 px | 14 px | 14 px |
<!-- /generated -->

Stems and counters are those of upright Twilight Crystal; the other styles differ by at most 0.006 em. Italic glyphs are uprighted by their angle before their counters are measured, and stems are measured across, as the pixel rows meet them, so a slanted stem counts at its horizontal width. Twilight Crystal Italic's stem, 0.083 em, is 0.0003 em short of one pixel at 12 px, which puts its floor at 13. Mono's narrowest counter in the heavier weights is m, compressed into one cell, which raises its ExtraBold floor to 14 px.

Light weights are limited by their stems and heavy weights by their counters, so the floors are lowest in the middle of the range. From each floor to 20 px, the confusable pairs I-l, l-1, I-1, O-0, rn-m and cl-d stay apart: their worst pixel distinction, hinted or not, is 0.21 or more in Twilight Crystal and 0.14 or more in Mono (the metric of `fonts/scripts/hintcheck.py`; 0 would be identical).

Pages are also read on screens at 100 % zoom, where a point is 4/3 px, so their floors are the pixel floors in points: 9 pt for Regular. Slides have no pixels to measure, so their floor is an angle: the x-height of the Regular floor on a desktop screen, 12 px, subtends 0.1269°, which is 2.68 % of the slide height. On a handheld screen the same angle gives 10 px, under the pixel floor of 12 px, which stays. On slides, a weight whose pixel floor is f px has the floor of Regular multiplied by f / 12.

The **lowest step** of a style is the smallest step of the scale (§6) that is at or above its floor in every geometry:

<!-- generated:lowest-steps -->
| Weight | Sans | Sans italic | Mono | Mono italic |
| --- | --- | --- | --- | --- |
| ExtraLight | `xl` | `xl` | `xl` | `xl` |
| Light | `base` | `base` | `base` | `base` |
| Regular | `xs` | `sm` | `xs` | `xs` |
| Medium | `xs` | `xs` | `xs` | `xs` |
| SemiBold | `xs` | `xs` | `xs` | `xs` |
| Bold | `xs` | `xs` | `xs` | `xs` |
| ExtraBold | `sm` | `sm` | `base` | `base` |
<!-- /generated -->

---

## 6. Scale

`base` is body text (§4). `xs`, the smallest step, sits on the Regular floor (§5), because any text may be set in Regular. With steps spaced by a constant ratio, these two sizes fix it:

ratio = √(`base` / `xs`)

This is the largest ratio, so the strongest hierarchy, whose smallest step is still legible. Each geometry has its own; the numbers in parentheses are each step's distance from `base`:

<!-- generated:scale-by-geometry -->
| Step | `xs` (−2) | `sm` (−1) | `base` (0) | `lg` (+1) | `xl` (+2) | `2xl` (+3) | `3xl` (+4) | `4xl` (+5) | `5xl` (+6) | `6xl` (+7) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Desktop, ratio 1.2583 (px) | 12 | 15.10 | 19 | 23.91 | 30.08 | 37.85 | 47.63 | 59.94 | 75.42 | 94.90 |
| Handheld, ratio 1.1547 (px) | 12 | 13.86 | 16 | 18.48 | 21.33 | 24.63 | 28.44 | 32.84 | 37.93 | 43.79 |
| Page, ratio 1.1547 (pt) | 9 | 10.39 | 12 | 13.86 | 16 | 18.48 | 21.33 | 24.63 | 28.44 | 32.84 |
| Slide, ratio 1.2563 (% of height) | 2.68 | 3.37 | 4.23 | 5.31 | 6.68 | 8.39 | 10.54 | 13.24 | 16.63 | 20.90 |
<!-- /generated -->

Adjacent steps differ in x-height by at least 1.54 device pixels on a desktop screen and 1.84 on a handheld one (at 2 device pixels per CSS pixel or more), so no two steps render alike. `page` is the `handheld` scale in points: 12 pt is 16 px and 9 pt is 12 px. On `slide` the ratio differs from that of text read from a distance, <!-- fact:t.distance.ratio -->1.2556<!-- /fact --> (§3), only by rounding.

---

## 7. Upper bounds

- **Fluent range.** Reading speed falls when the x-height passes about 2°. On a desktop screen that is 189 px, about twice `6xl`, so every step reads at full speed.
- **Narrowest screen.** WCAG 1.4.10 requires content to fit 320 CSS px without horizontal scrolling. The widest word of the corpus (§9), *desconocimiento*, is 7.94 em wide in Bold. With 16 px gutters it fits 320 px up to 36.25 px. `5xl` and `6xl` on `handheld` (37.93 and 43.79 px) do not fit, so the largest sizes need a bound, `fit`, that depends on the width W of the viewport:

  size ≤ (W − 32 px) / 7.94

---

## 8. Leading

| Leading | Value | Basis |
|---|---|---|
| `default`, body text, editors and terminals | at least 1.5 | WCAG 1.4.8; for editors and terminals, §10.1 |
| `tight`, headings, one-line UI text and code blocks | 1.3 | The font's natural line: its box drawing, block elements and Powerline separators fill the line, so they join with the next line without a gap only at this height |
| Lower bound for any text | above 1.153 (Twilight Crystal), 1.129 (Mono) | Below these, an accented letter of one line can touch a descender of the line above |

---

## 9. The prose container

WCAG 1.4.8 limits body text to 80 characters per line. The CSS unit `ch` is the width of the zero, which in Twilight Crystal is wider than an average character, so 80ch would hold about 120 characters. The `prose` container is therefore counted on real text: the mean advance of a character, spaces and punctuation included, in the Universal Declaration of Human Rights, shaped with kerning in Regular.

<!-- generated:measure -->
| Language | Mean character | 80 characters |
| --- | --- | --- |
| English | 0.433 em | 34.6 em |
| Spanish | 0.440 em | 35.2 em |
<!-- /generated -->

The narrower language sets the limit: **<!-- fact:t.prose.em -->34.6 em<!-- /fact -->**, which is 53.4ch. At `base` on `handheld`, a 320 px screen holds about 41 characters per line.

---

## 10. Code in editors and terminals

Code is set by the reader in an editor or a terminal, for hours at a time, and needs many columns, so it does not take `base` on `desktop` (19 px). Terminals round the cell to whole pixels, and editors at 1x draw on them, so a size whose x-height (0.496 em), cell (0.632 em) and line (1.5 em, or 1.3 em where the boxes come from the font) fall between pixels renders uneven columns or blurred letters. The largest of these roundings, from the Mono floor to `base` on `desktop`:

<!-- generated:code-grid -->
| Size (px) | 12 | 13 | **14** | 15 | **16** | 17 | 18 | 19 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Largest rounding | 5.5 % | 7.0 % | **1.7 %** | 5.9 % | **1.1 %** | 5.1 % | 3.3 % | 4.5 % |
<!-- /generated -->

- **The usual size, <!-- fact:t.editors.size -->14 px<!-- /fact -->.** The smallest size at which all land within 2 % of whole pixels: an x-height of 6.94 px and a cell of 8.85 px, next to 7 and 9; a line of 18.2 px at 1.3, next to 18, and of exactly 21 px at 1.5. Its x-height is at least that of code in the default editor on Windows and macOS.
- **The larger size, <!-- fact:t.editors.size-lg -->16 px<!-- /fact -->.** The size, from the x-height of the default editor on every system up to `base` on `desktop`, whose grid lands closest to whole pixels. The defaults it is measured against:

<!-- generated:editor-defaults -->
| System | Default | x-height of the font | x-height |
| --- | --- | --- | --- |
| Windows | Consolas, 14 px | 0.490 em | 6.86 px |
| macOS | Menlo, 12 px | 0.547 em | 6.56 px |
| Linux | Droid Sans Mono, 14 px | 0.536 em | 7.51 px |
<!-- /generated -->

  Twilight Crystal Mono reaches the largest of these x-heights, 7.51 px, at 15.13 px. At 16 px its x-height, cell and line at 1.3 are 7.94, 10.11 and 20.8 px, all within 1.1 % of 8, 10 and 21, and its line at 1.5 is exactly 24 px: the cleanest grid of any size from the floor to `base`. It is also the browser default and `base` on `page`.

Both meet the rules, and the user chooses in the application's settings. 14 px is the usual size; 16 px reduces fatigue over long sessions and suits anyone who prefers larger text.

### 10.1 Leading

Until 1.35 editors and terminals took the font's own line, 1.3, because box drawing joins only there. That is true only when the characters come from the font.

**Who draws them.** Each terminal showed six rows of vertical lines, full and half blocks and Powerline separators in Twilight Crystal Mono at 14 px, with its own line (18 to 19 px) and with 2 or 3 px more. A line joins when its longest unbroken run covers the six rows.

| Terminal | Who draws the boxes by default | With a taller cell |
|---|---|---|
| Ghostty 1.4.0, kitty 0.32.2, Alacritty 0.13.2, foot 1.16.2, Konsole 23.08.5, VTE 0.76.0 | The terminal | Join |
| xterm.js 6.0.0, the terminal of VS Code, drawn by the GPU | The terminal | Join |
| xterm.js 6.0.0, drawn without the GPU | The font | Gaps |
| Alacritty 0.13.2 with `builtin_box_drawing` off | The font | Gaps |
| xterm 390 | Only some lines; the blocks come from the font | Gaps between blocks |
| A web page, Chromium | The font | Gaps |

Not tried, from their own documents or source: Windows Terminal, WezTerm and iTerm2 draw them; the terminal of Zed draws the blocks, takes the lines from the font and recommends 1.3 for programs that use them.

**What the evidence says about lines.**

- WCAG 1.4.8 (AAA) asks that blocks of text, more than one sentence, can have at least 1.5 between lines. Its technique C21 gives 1.5 to 2. The answer of a tool in a terminal is a block of text.
- In central vision, reading speed grows with the vertical distance between words up to 1.2 to 1.5 times the standard one, and then stays (Chung, 2004). Single spacing is below that point.
- Wider spacing gave more accurate and faster searches on web pages, with 65 people (Ling and van Schaik, 2007).
- Too much also harms: with 104 people, the extremes 0.8 and 1.8 tended to read worse (Rello and others, 2016). A study of margins and leading found no effect of leading on performance, only on preference (Chaparro and others, 2004).

These studies were read in their abstracts or in summaries of them, not in full. None used a terminal or code, and no study was found that varies the leading of code and measures the result.

**The value.** 1.5 is the leading the system already has for text that wraps, and it meets WCAG. It also puts the line on a whole pixel at both sizes, <!-- fact:t.editors.line -->21 px<!-- /fact --> and <!-- fact:t.editors.line-lg -->24 px<!-- /fact -->, which 1.3 does not (18.2 and 20.8 px) and 1.4 does not (19.6 and 22.4 px). For the terminal, the evidence is about sentences. For code it is a decision: the same text would otherwise change its rhythm between the editor and the terminal beside it.

**What it costs.** One line in seven: a text area 1080 px high holds 51 lines of 14 px text instead of 60.

**Boxes in an editor.** Editors take them from the font, so a drawing in a comment shows gaps between its vertical lines. In the 34 packages of the syntax study ([color.md §8](color.md#8-syntax-roles)), none of the 452,924 lines in 3,378 JavaScript, TypeScript and Python files has a vertical line, a corner or a block. The rule accepts the gap in the editor. In a terminal, whole programs are made of these characters, so a terminal that takes them from the font keeps 1.3.

**A taller box in the font** was rejected. It would join at 1.5 and overlap at 1.3, and half and quarter blocks would no longer be a half and a quarter of the cell.

**In other units.** The font's own line is 18 or 19 px at 14 px, and 21 or 22 px at 16 px: some programs round the whole line and others its two parts, above and below the baseline. The extra is therefore 2 or 3 px at both sizes. As a share of the font's own line it is 1.5 ÷ 1.3 = 1.154, <!-- fact:t.editors.percent -->116 %<!-- /fact --> rounded up. Programs also round the result in different ways: xterm.js cuts the decimals, so over 18 px 1.16 gives 20 px and only 1.17 reaches 21. The cell decides, not the setting.

### 10.2 Margin

The corner of a floating layer needs 2.3 px ([shape.md §3](shape.md#3-derived-values)). That keeps a letter from being cut. It says nothing about reading, and in a tiled window there is no corner.

**What it is for.** Things that are close together are read as one group. If the edge is nearer to a letter than the next word, the frame, the focus outline or the text of the window beside it joins the line.

**The bound.** The white between two words is the space, plus what the last letter leaves on its right and the first on its left. The first letter of a line brings its own left side with it, so the margin has to cover the other two. Measured over the corpus of §9 in Twilight Crystal Mono Regular, that is 0.730 em in English and 0.736 em in Spanish.

**The value.** The smallest space of the rules that covers it, and a margin made of a space that already exists adds no new measure:

| Space | In em | At 14 px | Covers <!-- fact:t.editors.gap -->0.736 em<!-- /fact --> |
|---|---|---|---|
| The corner's distance | 0.167 | 2.3 px | No |
| **Half a line** | **0.75** | **10.5 px** | **Yes** |
| One line | 1.5 | 21 px | Yes, at twice the cost |

Two results follow. Two panes side by side leave one line between their texts, the space the rules put between any two blocks. And 10.5 px clears a round corner of up to 10.5 ÷ 0.293 = <!-- fact:t.editors.radius -->35 px<!-- /fact -->, so the margin holds when the platform sets a radius other than 8 px.

**What it costs.** At 14 px, 22 px of width and of height per pane: about two and a half columns and one line.

**What is evidence and what is not.** One study compared pages with and without margins: the margins changed both speed and comprehension, and people were more satisfied with them (Chaparro and others, 2004, read in its abstract). No study was found on the distance between text and the edge of a window. The width of the gap between words is measured. That the edge must be at least that far is a decision, by proximity.

**In points.** 9 pt are 12 px where a point is 4/3 px. Some programs count a point as one pixel on some systems, and there the number is 12.

### 10.3 Icons

An icon in a terminal is a character, and the simplest size for it is the cell: a square of 0.632 em, 8.85 px at 14 px. Twilight Crystal Mono 1.007 used it.

**The bound.** §5 asks that strokes keep one pixel, so a mark shows the contrast its color guarantees. The same bound applies to icons. Each of the 81 icons of the font was drawn at 1000 px and the local thickness of its ink taken along its middle; the thin parts are the first quartile.

| Square, at 14 px | Icons whose thin parts keep 1 px |
|---|---|
| 8.85 px, the cell | 34 of 81 |
| 11 px | 55 |
| **12 px** | **58** |
| 13 px | 59 |
| 14 px | 61 |
| 18 px | 63 |

The outlined icons of files and git states have strokes of 0.094 to 0.108 of the square and need 9.3 to 10.7 px. From 12 px on, a larger square gains almost nothing: what is still missing are logos with very fine detail.

**The value.** <!-- fact:t.editors.icon -->12 px<!-- /fact --> at 14 px, <!-- fact:t.editors.icon-em -->0.857 em<!-- /fact -->. It is the size of the smallest text, `xs`, and leaves 5.7 px between the icon and the next word; 14 px would leave 3.7. An icon that labels a word has to stay apart from it and closer to it than to the word before.

**The cell.** The advance is still one cell, so columns do not move. The square is 1.36 cells wide and starts at the left edge of its own, so it covers 3.1 px of the space that follows. In a terminal that cuts what leaves the cell, the icon loses its right side.

**Tried** with the prompt of the Starship port, icons and all, at 14 px and with a space after each icon:

| Terminal | The icon |
|---|---|
| Ghostty 1.4.0, kitty 0.32.2, Alacritty 0.17.0, foot 1.16.2, Konsole 23.08.5, VTE 0.76.0, xterm.js 6.0.0 with and without the GPU | Whole |
| xterm 390 | Whole if the space has the color of the icon; if not, the space is painted over its right side |

With no space after it, Ghostty and kitty shrink the icon to the cell, and the others draw it over the next character.

**What does not fit.** Some logos cannot be recognized in this square: the thin parts of one with small letters would need 23 px. They are replaced by a word, which reads at any size.

---

## 11. Parameters: Decided vs derived

### Decided (with sources)

| Parameter | Value | Source |
|---|---|---|
| Critical print size | 0.2° of x-height | Legge and Bigelow, [Does print size matter for reading?](https://legge.dl8.umn.edu/sites/legge.psych.umn.edu/files/2020-08/Legge%20Bigelow%202011%20Does%20size%20matter%20for%20reading%3F%20A%20review%20of%20findings%20from%20vision%20science%20and%20typography.pdf), Journal of Vision, 2011 |
| Top of the fluent range | 2° of x-height | The same |
| Desktop pixel | 0.02132° | [CSS Values 4, the reference pixel](https://www.w3.org/TR/css-values-4/#reference-pixel) |
| Handheld pixel | 1/160 inch at 32 cm | Bababekova et al., Font size and viewing distance of handheld smart phones, Optometry and Vision Science, 2011 (web pages read at 32 cm on average) |
| Paper distance | 40 cm | Legge and Bigelow, as above |
| `base` on `page` | 12 pt | [APA Style, font](https://apastyle.apa.org/style-grammar-guidelines/paper-format/font): 12-point Aptos or Times New Roman |
| Slide distance | 6 slide heights | The 4/6/8 rule of audiovisual design: 6 image heights is the farthest viewer for content that must be read |
| Handheld density | at least 2 device pixels per CSS pixel | Checked only for the distance between steps (§6); floors are taken at 1x |
| Default size | 16 px | The default font size of browsers; `base` on screens is never smaller |
| Floor criterion | stems and counters at least 1 px, at 1x; on slides, the angle of the Regular floor on a desktop screen | Text keeps the contrast its color guarantees |
| Editor grid tolerance | 2 % | The usual editor size: x-height, cell and line within 2 % of whole pixels |
| Leading of editors and terminals | `default` | The evidence of §10.1 for sentences; for code, one rhythm in the editor and the terminal |
| Boxes taken from the font | `tight` in a terminal, `default` in an editor | A terminal program is made of them; in source code they do not appear (§10.1) |
| What the margin must cover | the gap between two words | The edge is never nearer than the next word (§10.2) |
| Square of an icon in a terminal | <!-- fact:t.editors.icon -->12 px<!-- /fact --> at 14 px | The size of `xs`, above the bound of its strokes; a larger one gains few icons and touches the next word (§10.3) |
| Editor defaults | §10 | The default font and size of the most used code editor on each system; x-heights measured on the fonts as each system installs them |
| `default` leading | 1.5 | [WCAG 1.4.8](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation) |
| `prose` container | 80 characters | WCAG 1.4.8 |
| Narrowest viewport | 320 CSS px | [WCAG 1.4.10](https://www.w3.org/WAI/WCAG22/Understanding/reflow) |
| Gutter | 16 px each side | The same as the default size |
| Corpus | Universal Declaration of Human Rights, English and Spanish | NLTK data, pinned by SHA-256 in `typography.py` |

### Derived (everything else)

`base` on screens and slides (§4), floors and lowest steps (§5), scale ratios and steps (§6), `fit` (§7), the touching line heights and `tight` (§8), the `prose` container (§9), the two editor sizes (§10), the extra pixels and the percentage of their leading (§10.1), the gap between two words, and the margin, resolved over the spaces of the rules (§10.2).

### Sources of §10.1 and §10.2

- WCAG 2.2, [1.4.8 Visual presentation](https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation) and [technique C21](https://www.w3.org/WAI/WCAG22/Techniques/css/C21).
- Chung, [Reading speed benefits from increased vertical word spacing in normal peripheral vision](https://pmc.ncbi.nlm.nih.gov/articles/PMC2734885/), Optometry and Vision Science, 2004 (abstract).
- Ling and van Schaik, [The influence of line spacing and text alignment on visual search of web pages](https://research.tees.ac.uk/en/publications/the-influence-of-line-spacing-and-text-alignment-on-visual-search/), Displays, 2007 (abstract).
- Rello, Pielot and Marcos, [Make it big! The effect of font size and line spacing on online readability](https://researchr.org/publication/RelloPM16), CHI 2016 (abstract).
- Chaparro and others, [Reading online text: a comparison of four white space layouts](https://portfolio.erau.edu/en/publications/reading-online-text-a-comparison-of-four-white-space-layouts/), Usability News, 2004 (abstract).
- Who draws the boxes in terminals that were not tried: the settings of [Windows Terminal](https://github.com/microsoft/terminal/blob/main/doc/cascadia/profiles.schema.json) (`builtinGlyphs`), [WezTerm](https://github.com/wezterm/wezterm/blob/main/docs/config/lua/config/custom_block_glyphs.md) (`custom_block_glyphs`) and [Zed](https://github.com/zed-industries/zed/blob/main/assets/settings/default.json) (`terminal.line_height`), and the source of [Zed](https://github.com/zed-industries/zed/blob/main/crates/terminal_view/src/terminal_element.rs) (`BlockElementLayoutRect`) and [iTerm2](https://github.com/gnachman/iTerm2) (`iTermBoxDrawingBezierCurveFactory`).

---

## 12. Reproducing

Build the fonts (`fonts/scripts/build.py`), then run `python fonts/scripts/typography.py`; `--write` writes the tokens and `--json` prints every number above. The corpus is downloaded once and verified against its SHA-256.
