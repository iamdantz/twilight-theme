# Twilight Theme design system: shape

Unit: CSS px

This document defines the shape of an interface: which corners are round and by how much, how an element relates to the one that contains it, how thick lines are, and how focus rings and shadows are drawn. It applies wherever the design controls the shape: a desktop, a web page, an editor, a slide.

How the values were derived is in [construction/shape.md](../construction/shape.md). The values in machine-readable form are in [shape/twilight.json](../../shape/twilight.json).

## Contents

1. [What floats](#1-what-floats)
2. [Corners](#2-corners)
3. [Inside a floating layer](#3-inside-a-floating-layer)
4. [Lines](#4-lines)
5. [Focus rings and outlines](#5-focus-rings-and-outlines)
6. [Shadow](#6-shadow)
7. [Limited targets](#7-limited-targets)
8. [How not to apply](#8-how-not-to-apply)

## 1. What floats

An element floats when it is drawn over other content and is not joined to an edge. Everything else is in the flow. These are the two elevations of [color.md §12.2](color.md#122-nesting-and-elevation).

| Floats | In the flow |
|---|---|
| Menu, dropdown, dialog, notification, tooltip, hover, preview, completion list | Bar, panel, tab, card, code block, row, table |
| Free window | Tiled, maximized or full-screen window |
| Plate that carries text over an image ([color.md §11](color.md#11-rules), rule 17) | Button, field, checkbox, badge, also inside a floating layer |

A tiled window is in the flow even with a gap around it, because it covers nothing.

## 2. Corners

1. **What floats has round corners of <!-- fact:s.radius -->8 px<!-- /fact -->**, the same on desktop and handheld. In points it is <!-- fact:s.points -->6 pt<!-- /fact -->.
2. **What is in the flow has square corners.** Every control is square, also inside a floating layer.
3. **A side joined to an edge has square corners.** A dropdown attached to its field is square on that side. A sheet as wide as the screen is square on all four corners.
4. **The active tab, bars, one-pixel lines and terminal cells are always square.**
5. **A radio button is round.** Its shape, not a color, sets it apart from a checkbox.
6. **Content keeps its own shape.** Photos, covers, icons, letters and chart points are not cut or rounded by the theme.

In CSS the value is `--twl-radius-floating`, named as in [typography.md §3](typography.md#3-names).

## 3. Inside a floating layer

The distance from a corner is the larger of the distances to its two sides.

- A control, a card or a badge keeps <!-- fact:s.radius -->8 px<!-- /fact --> or more from each corner. At that distance a square corner is the right one: the radius that would follow the curve is 0.
- Text and terminal cells keep <!-- fact:s.inset -->2.3 px<!-- /fact --> or more. It is what the curve needs, not a margin: the text of an editor or a terminal keeps the larger one of [typography.md §9](typography.md#editors-and-terminals), in every window.
- A region that reaches the corner, such as a title bar or a row, follows it: radius = max(0, outer radius − distance).

A menu with <!-- fact:s.radius -->8 px<!-- /fact --> of space above its first row and below its last one can fill its rows from side to side.

## 4. Lines

A line has one of three widths, by what it says:

| Width | Token | Use |
|---|---|---|
| <!-- fact:s.line.structure -->1 px<!-- /fact --> | `structure` | Dividers, outlines, the boundary of a control, the current line, indent guides |
| <!-- fact:s.line.active -->2 px<!-- /fact --> | `active` | The line of the active item, the focus ring, a cursor drawn as a line |
| <!-- fact:s.line.state -->3 px<!-- /fact --> | `state` | A bar in a semantic color, such as a changed line |

A progress track may be up to 4 px thick, the limit of a mark ([color.md §5](color.md#how-much-accent-a-view-carries)). In CSS the names are `--twl-line-structure`, `--twl-line-active` and `--twl-line-state`.

## 5. Focus rings and outlines

- A focus ring is <!-- fact:s.line.active -->2 px<!-- /fact --> thick and leaves a gap of <!-- fact:s.gap -->2 px<!-- /fact --> around the element, where the surface shows. Without the gap, a ring on the main button cannot be seen: in Dusk both are the same color. In CSS: `outline` with `outline-offset: var(--twl-ring-gap)`.
- A ring follows the shape it goes around: radius = element radius + gap + thickness. Around a square element the ring is square.
- A row or a tab that fills its container from side to side has no room outside. Its ring is drawn inside, along its own edge, with no gap.

## 6. Shadow

A floating layer has one shadow, in the color of [color.md rule 13](color.md#11-rules): the shape of the layer moved down <!-- fact:s.offset -->8 px<!-- /fact -->, with a blur of <!-- fact:s.blur -->24 px<!-- /fact --> and no spread. It is the same for every layer, large or small. In CSS the values are `--twl-shadow-offset` and `--twl-shadow-blur`, and the blur is the one of `box-shadow`.

## 7. Limited targets

| Limitation | Use |
|---|---|
| One radius for the whole interface | 0, or the smallest the platform accepts |
| One radius for windows, tiled or free | 0 |
| The cursor is a line one pixel thick | The setting that makes it 2 px, if there is one. Its shape is the user's choice; its thickness is not |
| One outline width for active and inactive windows | 2 px, the width of the active one. The color still tells them apart. |
| No round corners | Square. The Edge outline and the shadow still mark what floats |
| The outline is drawn outside the element | The element keeps its radius; the outline follows §5 |
| A focus ring with no gap | The ring inside the element, along its edge, except on an accent fill, where it goes outside |
| Shadows cannot be adjusted | No shadow. The Edge outline still marks what floats |

## 8. How not to apply

| Misuse | What breaks | Instead |
|---|---|---|
| A button, field, badge or card with round corners | On a 1x screen its Control outline falls below 3:1 along the curve; it also reads as floating | Square (§2) |
| A radius on everything | The curve stops marking what floats | Only what floats (§1) |
| Concave corners where a bar or panel meets the edge of the screen | They look like a region that does not exist | Square (§2) |
| Round corners on a side that touches an edge | A gap opens at the joint | Square on that side (§2) |
| A fill that passes the curve of its container | It is cut, or it shows outside the outline | The distances of §3 |
| A ring with the same radius as what it goes around | The space between them is uneven | The sum of §5 |
| A focus ring that touches the main button | In Dusk it is the same color as the button | The gap of §5 |
| A thicker line to give something more weight | Width says what kind of line it is (§4) | Tone, or a text level |
| A larger shadow for a layer above another one | There are two elevations, not a scale | The shadow of §6 |
| Another radius for a larger or smaller floating layer | Size is not elevation | <!-- fact:s.radius -->8 px<!-- /fact --> |
