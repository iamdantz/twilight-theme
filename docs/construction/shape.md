# Twilight Theme construction: shape

How the corner, line, focus ring and shadow rules of [design-system/shape.md](../design-system/shape.md) were decided and derived.

## 1. The question

Color gives an interface two elevations, in the flow and floating ([design-system/color.md §12.2](../design-system/color.md#122-nesting-and-elevation)). Surfaces differ by little on purpose, 1.04:1 to 1.28:1, so an Edge outline and a shadow show what floats. Three systems were compared:

| System | Outline of a control on a 1x screen | What the curve says |
|---|---|---|
| Every corner square | 3:1 along all of it | Nothing; there is no curve |
| One radius, 4 px, on everything | Below 3:1 on 8.4 % of it | Nothing; everything has it |
| 8 px on what floats, the rest square | 3:1 along all of it | This element floats |

The third is used. It keeps the outline of every control and adds a sign of elevation that does not depend on color.

## 2. What a curve does to a one-pixel outline

A curve that falls between pixels is drawn with partly covered ones, and they have less contrast than the token. The same reason sets the lowest step of each weight in [typography.md](typography.md).

Measurement: Chromium draws a button of 104 × 32 px with a 1 px Control outline on Raised. Each step along the outline counts as below 3:1 when no pixel across the line reaches it. The table shows the worse of the two flavors.

| Radius | Outline below 3:1, 1x | 2x |
|---|---|---|
| 0 px | 0 % | 0 % |
| 4 px | 8.4 % | 0.4 % |
| 8 px | 18.5 % | 2.7 % |
| 12 px | 29.1 % | 1.1 % |

WCAG measures the specified color and not the smoothing of an edge, so no radius fails the standard. Twilight Theme is stricter because Control has no margin: it is solved at 3.00:1.

A floating layer is outlined with Edge, which has no 3:1 minimum. Its curve affects no guarantee.

## 3. Derived values

- **Nested radius**: max(0, outer radius − distance). Two arcs are parallel when they share their center. CSS uses the same relation between the outer and the inner edge of a border.
- **Ring radius**: element radius + gap + thickness, the same relation outward. A square corner stays square, as in CSS.
- **Distance of a control**: the radius. At that distance the nested radius is 0, so a square control is correct.
- **Distance of text**: (1 − 1/√2) × radius = <!-- fact:s.share -->0.293<!-- /fact --> × <!-- fact:s.radius -->8 px<!-- /fact --> = <!-- fact:s.inset -->2.3 px<!-- /fact -->. It is how far the arc enters a square corner, measured on each side. The margin of editors and terminals comes from their text and is larger ([typography.md §10.2](typography.md#102-margin)).
- **The larger of two distances**: a corner whose distance to one side is at least the radius is outside the arc, whatever its distance to the other side.

- **Line widths**: <!-- fact:s.line.structure -->1 px<!-- /fact -->, <!-- fact:s.line.active -->2 px<!-- /fact --> and <!-- fact:s.line.state -->3 px<!-- /fact -->, consecutive whole pixels from the thinnest line a 1x screen draws. They were already the widths of the color rules; here they become tokens.
- **Cursor drawn as a line**: that of an active line. It marks where the user is, in the same color as a focus ring. It is a decision: no study was found that compares cursors of one and two pixels in a terminal.
- **Ring thickness**: that of an active line. WCAG 2.4.13 asks for an area at least as large as a perimeter 2 px thick.
- **Ring gap**: <!-- fact:s.gap -->2 px<!-- /fact -->, the smallest whole number that always leaves one complete device pixel of surface between ring and element. A band of *w* device px contains a complete pixel at any position only if *w* ≥ 2. At a scale of 1.25 or 1.5, a gap of 1 px is 1.25 or 1.5 device px and can be drawn as two blended ones.
- **Shadow offset**: the radius, <!-- fact:s.offset -->8 px<!-- /fact -->.
- **Shadow blur**: <!-- fact:s.blur -->24 px<!-- /fact -->, the smallest multiple of the radius at which the shadow shows on all four sides in Dawn. CSS draws a blur *b* as a Gaussian with σ = *b* / 2, so at the edge of a large layer the shadow has its opacity × Φ(*d* / σ), where *d* is the offset below the layer, 0 at its sides and minus the offset above it.

| Offset, blur | Dawn, below | Sides | Above | Dusk, below |
|---|---|---|---|---|
| 8, 16 px | 4.69 to 5.21 JND | 2.77 to 3.06 | 0.91 to 0.95 | 0.69 to 2.69 |
| 8, 24 px | 4.21 to 4.60 JND | 2.77 to 3.06 | 1.38 to 1.55 | 0.64 to 2.44 |

The ranges cover Rail, Canvas and Raised. In Dusk the shadow is close to the surfaces whatever its size, because nothing is darker than Shell. There the Edge outline carries the elevation and the shadow only helps.

## 4. What the evidence does not decide

No study was found that measures whether square corners distract less in an interface. A meta-analysis of 61 studies finds a small preference for curved shapes (g = 0.39). It falls to 0.13 in experts and to −0.04 in spatial designs, neither significant. This allows a curve; it does not ask for one.

The 8 px are a decision. They match the container radius that one desktop platform documents, which is a comparison and not a derivation.

## 5. Parameters

| Parameter | Value | Class | Reason |
|---|---|---|---|
| Which elements are round | What floats | Decided | The curve marks elevation; controls keep their outline (§1, §2) |
| Radius | <!-- fact:s.radius -->8 px<!-- /fact --> | Decided | One value, so size never changes the meaning of the curve |
| Radio button | Round | Decided | Told from a checkbox by shape |
| Nested radius, ring radius, distances | §3 | Solved | Geometry |
| Line widths | 1, 2 and 3 px | Decided | One width per meaning, the thinnest three that differ by a whole pixel |
| Ring thickness | That of an active line | Decided | Both mark where the user is; it meets WCAG 2.4.13 |
| Cursor drawn as a line | That of an active line | Decided | The same mark as a focus ring, on the text (§3) |
| Ring gap | <!-- fact:s.gap -->2 px<!-- /fact --> | Solved | One complete device pixel at any scale from 1x (§3) |
| Ring inside a row or a tab | No gap | Decided | There is no room outside; `accent-focus` keeps 3:1 on every fill of a row |
| Shadow offset | The radius | Decided | One measure for what floats |
| Shadow blur | <!-- fact:s.blur -->24 px<!-- /fact --> | Resolved | Multiples of the radius: the smallest at 1 JND or more on every side in Dawn (§3) |
| Outline below 3:1 | §2 | Measured | Chromium, 1x and 2x |

## 6. What is checked

`tests/interface` holds screens that follow the rules and screens that break them. The validator checks each corner (`radius`) the distance to a round corner (`nested`), the thickness of a line (`line`), the thickness, gap and place of a focus ring (`ring`), and the offset, blur and shape of a shadow (`shadow`). Whether an element really floats is declared by whoever writes the screen, so it is a criterion and not a measurement.

## 7. Sources

- [CSS Backgrounds and Borders 3](https://drafts.csswg.org/css-backgrounds-3/#corner-shaping): inner radius, and square corners that stay square.
- [WCAG 2.2, 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html): 3:1 for the boundary of a control.
- [WCAG 2.2, 2.4.13](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html): focus indicators around rounded shapes.
- [Chuquichambi and others, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC10091794): meta-analysis of the preference for curved shapes.
- [Windows 11, geometry](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/geometry): 8 px for containers, 0 where edges touch.
