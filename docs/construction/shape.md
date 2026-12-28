# Twilight Theme construction: shape

Version 1.0. How the corner rules of [design-system/shape.md](../design-system/shape.md) were decided and derived.

## 1. The question

Color gives an interface two elevations, in the flow and floating ([design-system/color.md §12.2](../design-system/color.md#122-nesting-and-elevation)). Surfaces differ by little on purpose, 1.04:1 to 1.28:1, so elevation rests on an Edge outline and a shadow. Three systems were compared:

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

A floating layer is outlined with Edge, which has no 3:1 minimum. Its curve touches no guarantee.

## 3. Derived values

- **Nested radius**: max(0, outer radius − distance). Two arcs are parallel when they share their center. CSS uses the same relation between the outer and the inner edge of a border.
- **Ring radius**: element radius + gap + thickness, the same relation outward. A square corner stays square, as in CSS.
- **Distance of a control**: the radius. At that distance the nested radius is 0, so a square control is correct.
- **Distance of text**: (1 − 1/√2) × radius = <!-- fact:s.share -->0.293<!-- /fact --> × <!-- fact:s.radius -->8 px<!-- /fact --> = <!-- fact:s.inset -->2.3 px<!-- /fact -->. It is how far the arc enters a square corner, measured on each side.
- **The larger of two distances**: a corner whose distance to one side is at least the radius is outside the arc, whatever its distance to the other side.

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
| Outline below 3:1 | §2 | Measured | Chromium, 1x and 2x |

## 6. What is checked

`tests/interface` holds screens that follow the rules and screens that break them. The validator checks each corner (`radius`) and the distance to a round corner (`nested`). Whether an element really floats is declared by whoever writes the screen, so it is a criterion and not a measurement.

## 7. Sources

- [CSS Backgrounds and Borders 3](https://drafts.csswg.org/css-backgrounds-3/#corner-shaping): inner radius, and square corners that stay square.
- [WCAG 2.2, 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html): 3:1 for the boundary of a control.
- [WCAG 2.2, 2.4.13](https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html): focus indicators around rounded shapes.
- [Chuquichambi and others, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC10091794): meta-analysis of the preference for curved shapes.
- [Windows 11, geometry](https://learn.microsoft.com/en-us/windows/apps/design/signature-experiences/geometry): 8 px for containers, 0 where edges touch.
