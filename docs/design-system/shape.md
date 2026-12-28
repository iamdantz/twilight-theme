# Twilight Theme design system: shape

Version 1.0 · Unit: CSS px

This document defines the corners of an interface: which ones are round, by how much, and how an element relates to the one that contains it. It applies wherever the design controls the shape: a desktop, a web page, an editor, a slide.

How the values were derived is in [construction/shape.md](../construction/shape.md). The value in machine-readable form is in [shape/twilight.json](../../shape/twilight.json).

## Contents

1. [What floats](#1-what-floats)
2. [Corners](#2-corners)
3. [Inside a floating layer](#3-inside-a-floating-layer)
4. [Focus rings and outlines](#4-focus-rings-and-outlines)
5. [Limited targets](#5-limited-targets)
6. [How not to apply](#6-how-not-to-apply)

## 1. What floats

An element floats when it is drawn over other content and is not joined to an edge. Everything else is in the flow. These are the two elevations of [color.md §12.2](color.md#122-nesting-and-elevation).

| Floats | In the flow |
|---|---|
| Menu, dropdown, dialog, notification, tooltip, hover, preview, completion list | Bar, panel, tab, card, code block, row, table |
| Free window | Tiled, maximized or full-screen window |
| Plate that carries text over an image ([color.md §11](color.md#11-rules), rule 17) | Button, field, checkbox, badge, also inside a floating layer |

A tiled window is in the flow even with a gap around it: it covers nothing and shares its plane with the other tiles.

## 2. Corners

1. **What floats has round corners of <!-- fact:s.radius -->8 px<!-- /fact -->**, the same on desktop and handheld. In points it is <!-- fact:s.points -->6 pt<!-- /fact -->.
2. **What is in the flow has square corners.** Every control is square, also inside a floating layer.
3. **A side joined to an edge has square corners.** A dropdown attached to its field is square on that side. A sheet as wide as the screen is square on all four corners.
4. **The active tab, bars, one-pixel lines and terminal cells are always square.**
5. **A radio button is round.** Its shape tells it from a checkbox without color.
6. **Content keeps its own shape.** Photos, covers, icons, letters and chart points are not cut or rounded by the theme.

In CSS the value is `--twl-radius-floating`, named as in [typography.md §3](typography.md#3-names).

## 3. Inside a floating layer

The distance from a corner is the larger of the distances to its two sides.

- A control, a card or a badge keeps <!-- fact:s.radius -->8 px<!-- /fact --> or more from each corner. At that distance a square corner is the right one: the radius that would follow the curve is 0.
- Text and terminal cells keep <!-- fact:s.inset -->2.3 px<!-- /fact --> or more.
- A region that reaches the corner, such as a title bar or a row, follows it: radius = max(0, outer radius − distance).

A menu with <!-- fact:s.radius -->8 px<!-- /fact --> of space above its first row and below its last one can fill its rows from side to side.

## 4. Focus rings and outlines

A ring follows the shape it goes around: radius = element radius + gap + thickness. Around a square element the ring is square.

## 5. Limited targets

| Limitation | Use |
|---|---|
| One radius for the whole interface | 0, or the smallest the platform accepts |
| One radius for windows, tiled or free | 0 |
| No round corners | Square. The Edge outline and the shadow still mark what floats |
| The outline is drawn outside the element | The element keeps its radius; the outline follows §4 |

## 6. How not to apply

| Misuse | What breaks | Instead |
|---|---|---|
| A button, field, badge or card with round corners | On a 1x screen its Control outline falls below 3:1 along the curve; it also reads as floating | Square (§2) |
| A radius on everything | The curve stops marking what floats | Only what floats (§1) |
| Concave corners where a bar or panel meets the edge of the screen | They draw a shape that belongs to no region | Square (§2) |
| Round corners on a side that touches an edge | A gap opens at the joint | Square on that side (§2) |
| A fill that passes the curve of its container | It is cut, or it shows outside the outline | The distances of §3 |
| A ring with the same radius as what it goes around | The space between them is uneven | The sum of §4 |
| Another radius for a larger or smaller floating layer | Size is not elevation | <!-- fact:s.radius -->8 px<!-- /fact --> |
