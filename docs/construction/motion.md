# Twilight Theme construction: motion

Version 1.0. How the rules of [design-system/motion.md](../design-system/motion.md) were decided and derived.

## 1. The question

Three systems were compared:

| System | For | Against |
|---|---|---|
| No animation | Nothing to reduce; the most sober | A change of workspace gives no direction, and a notification can pass unseen |
| Movement with a function | Says what changed and where it went | It has to be justified case by case |
| Expressive: springs, growth, bounce | More character | Movement repeats in every action, and reduced motion has to remove it first |

The second is used. No animation at all also meets every guarantee, so this is a decision.

## 2. Durations

| Duration | Class | Reason |
|---|---|---|
| 0 ms | Decided | Keyboard actions follow each other; none should wait for its picture |
| <!-- fact:m.state -->100 ms<!-- /fact --> | Measured | One cycle of perception is about 100 ms, with a range of 50 to 200 ms. A response within it seems immediate |
| <!-- fact:m.view -->200 ms<!-- /fact --> | Measured | The eye takes about 200 ms to jump to something new. A shorter change ends before it is looked at |
| <!-- fact:m.screen -->400 ms<!-- /fact --> | Decided | 200 ms for the eye to arrive and 200 ms to see the end |

Each step doubles the one before. That follows from the values; it is not the reason for them.

Colors between two tokens appear during a transition. It is an inference, not a measurement, that at <!-- fact:m.state -->100 ms<!-- /fact --> they are not read as a color of their own. No guarantee is claimed for them; the guarantees hold at rest.

## 3. Curve

`ease-out` is decided. It starts at its highest speed, so the response is seen at once, and its progress stays between 0 and 1. Its highest speed is 1.71 times the mean. Steeper curves reach 2.09 (quadratic), 2.91 (cubic) and 6.17 (exponential), so they show most of the movement in fewer frames.

A spring passes its end when its damping ratio is below <!-- fact:m.damping -->1.0<!-- /fact -->. At 1.0 the distance left is (1 + ωt) · e^(−ωt), with ω = √(stiffness ÷ mass). For a precision of 0.0001 this gives ωt = 11.76, so with a mass of 1 the stiffness that settles in *t* seconds is (11.76 ÷ *t*)²: 864 for <!-- fact:m.screen -->400 ms<!-- /fact -->.

## 4. The whole screen

Moving the point of view with an animation helped people rebuild the space, without making the task longer, in a study of 1998 (read in its abstract). That supports the slide between workspaces. A wallpaper or a lock screen has no direction, so it fades.

A fade through black or white adds two opposite changes of luminance to every transition. A direct fade has none beyond the difference between the two images.

## 5. Loops

- WCAG 2.2.2 asks for a way to stop what moves by itself for more than 5 s next to other content. A loop that ends with its cause, and no decoration that loops, keep the cases few. A visualizer stops with the music.
- WCAG 2.3.1 allows at most three flashes per second. A cycle of <!-- fact:m.cycle -->1 s<!-- /fact --> or more stays below it.
- A delay under 1 s is noticed but does not break the train of thought, so the indicator appears after <!-- fact:m.wait -->1 s<!-- /fact -->.

## 6. Reduced motion

WCAG 2.3.3 asks that movement started by an interaction can be turned off when it is not essential. The media query `prefers-reduced-motion` asks to remove or replace movement. Twilight Theme replaces a slide with a fade, because the change it announces still has to be seen.

## 7. Parameters

| Parameter | Value | Class |
|---|---|---|
| Functions that justify a movement | three (design-system §1) | Decided |
| `duration.state`, `duration.view` | <!-- fact:m.state -->100 ms<!-- /fact -->, <!-- fact:m.view -->200 ms<!-- /fact --> | Measured, from published studies (§2) |
| `duration.screen` | <!-- fact:m.screen -->400 ms<!-- /fact --> | Decided |
| `ease.default` | `ease-out` | Decided |
| Damping ratio | <!-- fact:m.damping -->1.0<!-- /fact --> or more | Solved: the smallest that does not pass its end |
| Loop cycle and wait | <!-- fact:m.cycle -->1 s<!-- /fact -->, <!-- fact:m.wait -->1 s<!-- /fact --> | Decided, within the limits of §5 |
| Accent never loops | – | Decided |

## 8. What is checked

`tests/motion` holds lists of motions that follow the rules and lists that break them. The validator checks `duration`, `ease`, `effect`, `loop` and `reduced`. Whether a movement has a function is declared by whoever writes the list, so it is a criterion and not a measurement.

## 9. Sources

- [WCAG 2.2, 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), [2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html) and [2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html).
- [Media Queries 5, prefers-reduced-motion](https://drafts.csswg.org/mediaqueries-5/#prefers-reduced-motion).
- [Human abilities](https://cs.calvin.edu/courses/cs/300hci/24fa/assets/readings/human_abilities/), a course reading: the cycle of perception and the limits of 0.1 s and 1 s. It is a secondary source.
- [Tian, Ying and Zee, 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3784029): latency of a reactive eye movement, about 200 ms.
- [Bederson and Boltman, 1998](https://drum.lib.umd.edu/handle/1903/984): animation and the memory of a space (abstract).
