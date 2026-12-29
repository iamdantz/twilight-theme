# Motions

Lists of motions that prove the rules of [design-system/motion.md](../../docs/design-system/motion.md). They work as the [interface screens](../interface/README.md) do: `pass/` breaks nothing, `fail/` breaks exactly what it names, every rule has a file that breaks it, and `validate.py --screen FILE` checks any other list.

## Format

A file has a `name` and the `motions` of one view.

| Field | Meaning |
|---|---|
| `id`, `ms` | A name and a duration; for a loop, the duration of one cycle; for a spring, the time it takes to settle |
| `function` | `instant`, `state`, `leave`, `appear`, `move`, `screen` or `loop` |
| `ease` or `spring` | The four numbers of the curve, or `{"damping-ratio": n}` |
| `changes` | What changes: `color`, `opacity`, `position`, `size`, `rotation`, `blur` |
| `effects` | In place of `changes`, when the platform picks one of several |
| `joined` | `true` when the element is joined to an edge |
| `by` | `user` in a `move` that is a resize the user asked for; only then may it change `size` |
| `while`, `color` | In a loop: what is happening (`waiting` for an indicator), and its token |
| `reduced` | What is left with reduced motion: its `changes`, and `ms` if it differs |

| Rule | Broken by |
|---|---|
| `duration` | A duration other than that of its function; a spring that settles later |
| `ease` | A curve other than the one of the system; a spring that bounces |
| `effect` | More than one effect for an event; growing or turning, except a resize by the user; a slide without a place to come from |
| `loop` | A loop without a reason, in the accent, under 1 s per cycle, or a second waiting indicator |
| `reduced` | A slide or a loop that stays with reduced motion |

Functions are declared by whoever writes the list. The validator cannot tell that a movement confirms an action.
