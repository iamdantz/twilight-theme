# Twilight Theme design system: motion

Unit: ms

This document defines what moves in an interface, for how long and why. It applies wherever the design controls change over time: a desktop, a web page, an editor, a presentation.

How the values were derived is in [construction/motion.md](../construction/motion.md). The values in machine-readable form are in [motion/twilight.json](../../motion/twilight.json).

## Contents

1. [Why something moves](#1-why-something-moves)
2. [Durations](#2-durations)
3. [Curve](#3-curve)
4. [What changes](#4-what-changes)
5. [The whole screen](#5-the-whole-screen)
6. [Loops and the accent](#6-loops-and-the-accent)
7. [Reduced motion](#7-reduced-motion)
8. [Limited targets](#8-limited-targets)
9. [How not to apply](#9-how-not-to-apply)

## 1. Why something moves

A movement has one of three functions:

1. It confirms an action.
2. It shows where something comes from or goes.
3. It shows that the system is working.

What has none of them does not move.

## 2. Durations

| Name | Duration | Use |
|---|---|---|
| none | 0 ms | Focus, selection, typing, the cursor, jumps to an anchor, the content of a terminal |
| `state` | <!-- fact:m.state -->100 ms<!-- /fact --> | A change of state in place: hover, press, check. Anything that leaves |
| `view` | <!-- fact:m.view -->200 ms<!-- /fact --> | What appears or changes place within a view |
| `screen` | <!-- fact:m.screen -->400 ms<!-- /fact --> | A change of the whole screen, in both directions |

An animation never blocks the next action. A second action starts from what is on screen at that moment.

In CSS: `--twl-duration-state`, `--twl-duration-view`, `--twl-duration-screen` and `--twl-ease`, named as in [typography.md §3](typography.md#3-names).

## 3. Curve

- **One curve:** `ease-out`, <!-- fact:m.ease -->cubic-bezier(0, 0, 0.58, 1)<!-- /fact -->.
- **Nothing passes its end.** There is no bounce. A spring has a damping ratio of <!-- fact:m.damping -->1.0<!-- /fact --> or more, and settles within the duration of §2.
- **The same event has the same effect every time.** Nothing is picked at random.

## 4. What changes

- **Appearing and leaving are a change of opacity.**
- **Only what is joined to an edge, or changes place, slides.** A side panel slides in from its edge; a menu only fades in.
- **Nothing grows, shrinks or turns as it opens.**
- An element that the user resizes may change size as it moves, with the duration of a move.

While it appears or leaves, an element may be partly transparent. When the transition ends it is solid ([color.md §11](color.md#11-rules), rule 16).

## 5. The whole screen

| Change | Transition |
|---|---|
| Wallpaper, lock, unlock, flavor | One image fades into the other, never through black or white |
| Workspace, page of a presentation | It slides in the direction of navigation. With a gesture, it follows the finger |

## 6. Loops and the accent

- **A loop runs only while something happens**, and stops with it.
- **A wait of more than <!-- fact:m.wait -->1 s<!-- /fact --> shows an indicator:** Subtle, one per view, with cycles of <!-- fact:m.cycle -->1 s<!-- /fact --> or more.
- **An empty place for content that is loading** is a still Edge outline.
- **The accent never pulses or blinks.** The focus ring appears and disappears at once. Progress in the accent moves only when the progress does.
- **The cursor does not blink**, unless the user turns blinking on.

## 7. Reduced motion

When the user asks for reduced motion:

- every slide becomes a fade of the same duration;
- loops stop: a wait is told in text, and an audio visualizer is hidden;
- changes of color and opacity stay.

On the web, write the movement inside `@media (prefers-reduced-motion: no-preference)`, so that a page without the preference moves and any other does not.

## 8. Limited targets

| Limitation | Use |
|---|---|
| No `ease-out` | The nearest curve that starts at its fastest and never passes its end |
| Springs only | Damping ratio <!-- fact:m.damping -->1.0<!-- /fact -->, with the stiffness that settles within the duration |
| One duration for everything | `state` |
| A list of effects to pick from | A list with only the fade |
| No fade | No animation |

## 9. How not to apply

| Misuse | What breaks | Instead |
|---|---|---|
| A bounce, or a curve that passes its end | It keeps moving after it has arrived | The curve of §3 |
| An effect picked at random | People cannot learn what it means | One effect per event (§3) |
| A focus ring that slides or fades | Whoever uses the keyboard has to wait to see where they are | 0 ms (§2) |
| An accent that pulses to ask for attention | Its color already stands out | A badge or a notification |
| A shimmer over content that is loading | A loop, and a gradient ([color.md](color.md#11-rules), rule 15) | A still outline (§6) |
| Parallax, or scrolling the page for the user | It moves without a function; it can cause dizziness | Content that moves with the scroll |
| A control that grows on hover | Its neighbors move or are covered | The fills of [color.md §12.3](color.md#123-neutral-controls-and-rows) |
| A fade through black between two screens | It is a flash | A direct fade (§5) |
