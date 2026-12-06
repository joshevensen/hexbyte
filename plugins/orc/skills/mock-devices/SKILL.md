---
name: mock-devices
description: Build (or rebuild) a design canvas of the current repo's app at four screen sizes — iPhone, iPad portrait, iPad landscape, MacBook — drawn from the repo's design source and real UI code, every board playable. No branch, no commit. Invoke as /orc:mock-devices [optional focus, e.g. "the settings screen"].
model: opus
---

## User Input

```text
$ARGUMENTS
```

Creates one Design (canvas) artifact with four boards of the current repo's app. Scratch work only: never commit, push or open a PR for it.

## 1. Read the repo first (not from memory)

Find what the app looks like and read it, in one parallel batch:

- The design source of truth: a design doc (`docs/design*.md`, `DESIGN.md`), design tokens, the Tailwind config, or the stylesheet's custom properties. Use its colors, type, radii and spacing as literal values inline. Invent no palette.
- The screen the user spends most time on, and its real components: layout shell, list or thread, input, one card or detail view. Take copy, structure and exact sizes from the code, not from guesswork.
- Any stated platform or breakpoint rules (a "Platform layout" section, media queries). If the doc and the code disagree, draw the code and say so in the reply.

If `$ARGUMENTS` names a focus (a screen or component), show that on all four boards. If the repo has no UI to read, say so in one line and stop.

## 2. Boards

Sizes are CSS points. Check that each device still exists as described before drawing; if a model has changed, web-search it and use the new numbers.

| Order | Label (exactly) | File | Frame | Layout |
|---|---|---|---|---|
| 1 | `iPhone` | `iPhone.dc.html` | 393 × 852 (iPhone 14 Pro) | The app's phone layout, with a 59px top safe area. A detail view covers the screen as a full-screen sheet. |
| 2 | `iPad portrait` | `iPadPortrait.dc.html` | 756 × 1158 (iPad mini, A20 Pro: 2316 × 1512 px at 2x) | Draw what the app's CSS does at 756px. If that is under the app's tablet breakpoint, it is the phone layout stretched — draw that, not a nicer layout. |
| 3 | `iPad landscape` | `iPad.dc.html` | 1158 × 756 | The app's wide layout at 1158px (split view or sidebar, if it has one). |
| 4 | `MacBook` | `Mac.dc.html` | 1512 × 982 (14" MacBook, M1, default scaled resolution) | The app's wide layout at 1512px. |

Left to right in that order, 80px apart, all at `y: 0`. Board titles are the bare labels above: no resolution, no model names. Fixed-size roots (device mockups), `overflow: hidden`, the app's own font stack. Real `<button>` and `<input>` elements; `aria-label` on icon-only buttons; no emoji.

Content is placeholder, never invented stats or customers. Say which content is placeholder in the reply.

## 3. Every board is playable

In `project/canvas.json` set `"is_interactive": true` on all four boards. Each artboard must actually work in Play, using the format's state model (`state` / `setState`, handlers returned from `renderVals()`, `<sc-if>`, `<sc-for>`; no global keydown handlers; no expressions inside `{{ }}`). Read `artifact-type/reference/format.md` before writing the first board.

Every board supports, for the screens it draws:

- **Primary input** — a real field bound to state. Submitting it (its own `onKeyDown`, or the button) adds the new item to the list, and a short canned response after a `setTimeout` kept in state and cleared on unmount, if the app responds.
- **Menus and pickers** — whatever the screen opens (a command list, a filter, a sheet) opens and closes, and choosing an item does what it does in the app.
- **Lists and cards** — tapping one opens its detail view: a full-screen sheet with a Close button on phone-width layouts, the second pane on split layouts. Closing returns the list as it was.
- **Controls** — toggles, tabs, approve/decline buttons and edit/save modes on the drawn screens change state visibly. Nothing is sent anywhere.

Each board keeps its own state (artboards don't share it). Keep each file under about 12,000 characters, so write shared parts (list item, card, input) as the same markup in each board, not as imports.

## 4. Create and publish

1. Follow the design guide: `guide(intent: "design")`, then `create_from_type` with the slug it names and the title `<repo name> on every screen`. Never create a second canvas in a session; if one exists, revise it (read its `canvas.json` first, keep every key you are not changing).
2. Write files under `<scratchpad>/mock-devices/project/`: `canvas.json` first, then one board at a time, publishing each with `publish_files` (`mode: "patch"`, `base_version` from the previous result).
3. Do not render, screenshot or open the result unless the user asks.

## 5. Reply

One short paragraph: the link, what each board shows, what content is placeholder, and anywhere the code and the design doc disagreed. If iPad portrait fell back to the phone layout, say so and name the breakpoint. Don't offer follow-ups.
