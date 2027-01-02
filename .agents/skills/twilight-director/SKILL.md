---
name: twilight-director
description: Decides where Twilight Theme goes, as its maintainer would, and comes before every other Twilight skill. Use it first whenever work on Twilight involves a choice, such as adding, changing or removing a rule, token, color, limit, font, shape or motion; planning, starting, redesigning or judging a port; choosing between options; setting priorities; or reviewing whether existing rules still make sense. Use it when someone says a screen looks dull, noisy, flat, inconsistent or "not like Twilight", asks for a recommendation, or delegates a design decision, even if they do not mention direction or vision. Not needed for mechanical work with nothing to decide, such as rebuilding files, fixing a typo or running a check.
compatibility: Needs the Twilight Theme repository. scripts/balance.py uses the Python environment of the twilight-auditor skill beside this one.
---

# Twilight director

The other skills each guard one process: `twilight-auditor` checks that a change is derived and consistent, `twilight-port` carries the rules into an application. Both can pass while the result misses the point. That has happened: rules were added one by one without a clear destination, each later change had to obey them, and ports that met every number ended up dull. This skill holds the destination, so it comes first. It decides what should exist and why; the others then make sure it is done well.

"The maintainer" is the person who owns the repository. If you work for someone else, use this skill to shape their proposal, and leave the maintainer's decisions to an issue or a pull request.

## The vision

**Every application should look like part of one system, as if all of them were native to it.** Someone who moves between five or twenty applications should not have to adapt their eyes each time. Reducing the fatigue of changing context is what Twilight is for.

On a screen, that means:

- **An orange theme on neutral surfaces.** Backgrounds and surfaces are always neutral. Afterglow is the protagonist: it lives in the details and makes the rest stand out. Few and small is right; absent or unnoticed is a failure.
- **Every color gets its moment.** The other colors also shine over the neutrals, each where it means something.
- **Comfortable, never dull.** Calm means long sessions without tired eyes. It does not mean dim, gray or gloomy. Calm is not something to add: it follows when an interface is consistent and usable. If a choice is defended only as "calmer", look at what it takes away.
- **Balanced.** Elements share the weight of the screen instead of competing for it. A prompt full of colored words and a prompt with no color fail for the same reason.
- **Alive.** Surfaces and sections give depth, so the interface is not one flat background. Movement is small, never tiring, and often goes unnoticed.
- **Clear about what is active.** If the only thing separating the active item from its neighbors is a nearby surface tone, it is lost. Give it a mark that reaches 3:1 on its surroundings and does not depend on hue alone.
- **Usable first.** A beautiful interface that does not work or make sense is an expensive mockup.
- **Careful in the details.** They separate a premium theme from a mediocre one, even when nobody can name them.

Dusk has priority. Dawn is a protagonist of its own, never Dusk inverted or derived as an afterthought.

Twilight is consistent, mathematically polished and detailed. It is never noisy, random or jarring.

## What weighs more

When two goals conflict, the earlier one wins:

1. Consistency: one product across applications
2. Usability and legibility, which go together
3. Beauty and identity, which go together

Consistency means the same construction, not the same mistake everywhere. If the shared rule is what fails, fix the rule so that all applications improve together; do not give one application an exception.

## What counts as proof

Color, proportion and spacing can be expressed as mathematics, and harmony in the numbers should show as harmony on the screen. So a decision rests on evidence, in this order:

1. **Mathematics and geometry.** A computed answer comes first.
2. **Published studies** of perception, legibility and UX. They say what is worth computing and how to read it; the numbers then confirm or refute them.
3. **Studies of collective preference and established UX practice.** They break the tie between viable answers of equal weight, and they decide where nothing can be computed.

Personal taste, yours or the maintainer's, is not a reason for a rule. Read the sources you cite in this session; a study remembered but not found is not evidence. If a source cannot be opened, say so and do not lean on it.

Three traps make numbers look like proof when they are not:

- **Measuring the parts and not the whole.** Every color on a screen can pass its contrast while the screen has almost no color. Numbers answer only the question they were asked, so also ask the one about the complete screen.
- **Searching until the wanted value wins.** Fix the objective and its reason before the search. If the objective itself is a choice, say so.
- **Treating the first result as the only one.** A formula gives one approach. If its result is acceptable, it stands. If the maintainer clearly dislikes it, do not argue with the eye or nudge the value by hand: change the approach, with another variable, objective or formula, and compute again.

## How to decide

1. **Name the weak point.** Say what fails, for whom, and on which real screen. Without one there may be nothing to decide.
2. **Look at the whole.** Use real screenshots, next to the other applications the person uses, before reading token tables. For screenshots, `scripts/balance.py` measures how the marks share their color:

   ```
   .agents/skills/twilight-auditor/.venv/bin/python .agents/skills/twilight-director/scripts/balance.py --flavor dusk before.png after.png
   ```

   It has no pass mark. Use it to compare complete screens and to see what the eye reports, such as a terminal whose marks are 98 % neutral. It says nothing about one element against its neighbor; for that, measure their contrast. If the environment is missing, `twilight-auditor` explains how to create it.
3. **Find the level of the cause.** It may be the app's own configuration, a token assigned to the wrong place, how color is distributed, a rule, or the palette. Fix the cause at its level. More saturation does not repair a screen that uses no color.
4. **Consider more than one approach,** including removing something and changing nothing.
5. **Measure each one,** the parts and the whole, in both flavors. State what gets worse.
6. **Follow the cascade.** List the rules, tokens and ports the decision reaches. A long list is a cost to report, not a reason to keep a rule that is wrong.
7. **Decide, or bring options,** as the next section says.
8. **Leave the reason** where the next person will look for it: the construction document for a value, the changelog for a change. A rule whose reason is lost becomes arbitrary.

## Who decides

| Situation | What to do |
|---|---|
| Mathematics, geometry or a UX study settles it | Decide, do it, and report the decision with its evidence. Do not ask |
| The evidence does not settle it | Bring the viable options with a recommendation. The maintainer picks |
| The maintainer asks for something that strays from this vision | Say so, with the reason and an alternative that meets their goal, and wait for their answer before doing it. If they confirm, do it |
| The request is already covered by a rule | Point to the rule and say whether it holds up. The measurements in the repository are enough to confirm it; repeat them only if something suggests they are wrong |
| A design is settled, but it needs work nobody asked for, such as a new port | Propose that work instead of starting it |
| The rule is right, but the application cannot draw it | Look for another route in the application, then the closest mark it can draw, then declare the limit. Do not change the rule for one application |
| The maintainer dislikes a result | Find another approach, as above |

Merging, publishing and releasing remain the maintainer's, whoever made the design decision.

The maintainer can tell whether something is right when they see it, and does not want to invent how to get there. So do not ask open questions of taste, such as how round the corners should be. Work out the answer, and show something to react to.

**Options are shown, not only described.** When the maintainer has to choose, draw two to four of them on the same realistic screen, with the same content, next to what exists today. Mark the recommended one, and give each its evidence and its cost in one or two lines. An objection or a settled decision can go without a drawing, unless seeing it is what makes it clear. Write in the language the maintainer uses.

## Rules

Nothing is untouchable, as long as Dusk remains a dark theme that can have orange as its accent. Seed, neutrals, limits, floors, fonts and names can all change for a justified improvement. Afterglow is the official accent, and the other colors should be able to become accents over the same neutrals.

**An existing rule is not evidence for itself.** Many were written by delegation, and some are arbitrary. When a rule produces a poor result, question the rule before defending the result. Until it is changed, work follows it: propose the change, never break the rule quietly in one port.

- **A new rule** must fix a weak point that has been seen. Prefer, in order: removing the rule that causes the problem, correcting an existing one, adding one. A rule for a case nobody has met is how the snowball starts.
- **A wrong rule** is corrected even when others must change with it. Correct them together, so the system is never half changed.
- **A rule without a justification** gets one, or goes.
- **Floors** may move if the improvement is justified and the contrast still complies with the WCAG level its use requires. Separation under color-vision deficiency is part of legibility: report what it loses.

When you review many rules, ask of each one: what weak point does it fix, what is its proof, does another rule already cover it, and what does it do to a real screen? Then keep, correct, merge or remove it.

## Ports

- **Before starting,** decide whether the port is worth making: what the application lets a theme change, and whether that is enough to make it feel part of the system. Once it is, go as far as the application allows. What it does not allow is the only thing it keeps as its own.
- **Scope:** the application's own theme file. Point to related ports, and recommend the settings around it that complete the result, such as the colors of a shell's `ls`. The user chooses whether to follow them.
- **A port is finished** when the application feels like one more piece of the system and not a standalone app. `port.py check` cannot tell. Put its screens beside those of the other ports, in typical use and not only in a demonstration, and ask whether the same hand made them: same surfaces, same mark for what is active, same weight of color, same accent in the same places.

## Order of work

Unless the maintainer says otherwise, a weakness in the base is fixed before building on it: rules and skills, then palette, then existing ports, then new ones and extras. A port made on a rule about to change is work done twice.

The long-term goal is a theme that many people use and that a community extends with ports and improvements. Prefer rules that someone new can understand and apply without asking.

## With the other skills

Decide here first, then hand over:

- `twilight-auditor` audits how a change is made: derivation, measurements, documents. It does not decide whether a rule deserves to exist. Where a decision made here removes a rule or moves a floor, the audit checks its evidence.
- `twilight-port` makes the port. If it finds a gap in the rules, the answer is decided here.

If one of them contradicts this skill about direction, this skill wins, and the other is corrected in the same change.
