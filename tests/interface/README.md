# Interface screens

Screens that prove the rules of [design-system/shape.md](../../docs/design-system/shape.md), and rules 15 to 18 of [design-system/color.md §11](../../docs/design-system/color.md#11-rules). The validator checks them on every run:

- a screen in `pass/` must break no rule;
- a screen in `fail/` must break exactly the rules its `breaks` names;
- every rule must have a screen in `fail/` that breaks it.

Check any other screen with:

```
python .agents/skills/twilight-auditor/scripts/validate.py --screen my-screen.json
```

It exits with status 1 when the screen breaks a rule, and 2 when the file cannot be read as a screen.

## Format

A screen has a `name`, a `size` in CSS px and its `elements` in drawing order. No rule here depends on the flavor, so it is checked once.

| Field | Meaning |
|---|---|
| `id`, `role`, `box` | The box is `[x, y, width, height]` |
| `color` | A token, or a list of tokens if the area is a gradient. Shadows, backdrops, pictures and icons have none |
| `radius` | One number, or four from the top left, clockwise. 0 when absent |
| `in` | The element that contains it |
| `joined` | The sides joined to another element: `top`, `right`, `bottom`, `left`. Sides on the edge of the screen are found from the box |
| `alpha` | The name of an opacity of the palette, or a number |
| `blur` | The blur in px: of a shadow, or of what is behind the element |
| `around` | In a focus ring or a shadow: the element it belongs to |
| `inactive` | `true` in a window that does not have the focus |
| `title` | In a text: the window whose title it is |
| `stroke` | In a focus ring: its thickness |

| Kind | Roles |
|---|---|
| Floating | `window`, `menu`, `dialog`, `notification`, `tooltip`, `plate` |
| Regions, which follow the corner they touch | `frame`, `panel`, `content`, `tab`, `row` |
| Square | `card`, `button`, `field`, `checkbox`, `badge`, `bar`, `tiled-window`, `line`, `cell`, `text`, `backdrop`, `image-layer` |
| With a shape of their own | `radio`, `focus-ring`, `shadow`, `picture`, `icon` |

| Rule | Broken by |
|---|---|
| `radius` | A corner other than the one its role takes |
| `nested` | A control or a text too close to a round corner |
| `solid` | An alpha or a blur on anything but a shadow, a backdrop, an image layer or a disabled text |
| `gradient` | More than one token in one area |
| `line` | A `line` whose thickness is not the one of its color: `accent-focus` marks what is active, a semantic color a state, anything else structure |
| `ring` | A focus ring with another thickness or gap, or drawn inside anything but a tab or a row |
| `title` | A title that is not Ink in the active window, or not Faint in an inactive one |
| `shadow` | A shadow with another offset or blur, or another shape than its element |

Roles are declared by whoever writes the screen. The validator cannot tell that a `window` is really free, or that a text sits on an image.
