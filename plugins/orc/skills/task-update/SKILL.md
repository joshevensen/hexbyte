---
name: task-update
description: Send a Donna code task's mockup back to Donna — each page's HTML, a screenshot of every state at desktop and phone width, and a short note of what was decided while tuning that the spec doesn't say yet. Refused by Donna once the task is ready, and then nothing changes. Run after /orc:task-mockup. Invoke as /orc:task-update {task id}.
model: sonnet
---

## User Input

```text
$ARGUMENTS
```

Follow `${CLAUDE_PLUGIN_ROOT}/templates/working-style.md` for how you behave
and how you word what you say.

`task-update` sends the mockup that `/orc:task-mockup` made for a Donna code
task back to Donna, where Josh finishes the spec. It commits nothing and
touches no branch or anything on GitHub.

`{donna}` below stands for `${CLAUDE_PLUGIN_ROOT}/scripts/donna` (see its
header for `DONNA_URL` and the token).

## Steps

### 1. What there is to send

`$ARGUMENTS` must be a task number. If it isn't, say
`Usage: /orc:task-update {task id}` and stop.

The pages are `.orc/tmp/task-{id}/mockups/*.html`. If there are none, say
`No mockup for task {id} here — run /orc:task-mockup {id} first.` and stop.

### 2. Screenshot every state

Each page's states are its `STATES` list. For every page, every state, and
both widths (1280 and 390), take a screenshot with the preinstalled
Playwright `chromium`:

- use a 1400 × 900 viewport, so the 1280 frame fits at its full width;
- open the page file;
- click the width button (`[data-w="1280"]` or `[data-w="390"]`) and the
  state's button in `#states`;
- wait for the `#view` iframe to load. Then set its `max-width` to `none` and
  its height to its document's `scrollHeight`, so nothing is cut off;
- screenshot the iframe element to
  `.orc/tmp/task-{id}/screenshots/{page}-{state}-{width}.png`. `{page}` and
  `{state}` are lowercase slugs (letters and digits, everything else
  becomes `-`): state names come from the spec's words and can contain
  `/` or `,`.

Write the script to `.orc/tmp/task-{id}/shoot.js` and run it with `node`.
Delete stale screenshots first, so only this run's are sent. If a page has a
state with no button, or a screenshot fails, say which page and state and
stop. Send nothing rather than an incomplete set.

### 3. The note

`.orc/tmp/task-{id}/note.md` holds what was decided while tuning that the
spec doesn't say yet (a state added, copy changed). Read the spec
(`{donna} get {id}`, `.spec`; if it exits non-zero, say what it printed and
stop) and the pages. Make sure every such decision is
in the note, one line each. Drop anything the spec already says. If nothing
is new, the note says `Nothing new — the mockup follows the spec as written.`

### 4. Send

```bash
{donna} files-post {id} \
  --page .orc/tmp/task-{id}/mockups/{page}.html ...          # every page
  --screenshot .orc/tmp/task-{id}/screenshots/{file}.png ... # every screenshot
  --note .orc/tmp/task-{id}/note.md
```

One call with everything, so Donna replaces the earlier set as a whole.

- **Exit 0**: report:
  ```
  ✅ Task {id} — sent {p} page(s) ({page}, {page}), {s} screenshot(s) and the note
  📋 {each note line | Nothing new}
  ➡️ Finish the spec with Donna.
  ```
- **Exit 5** (refused, e.g. the task is already `ready`): say
  `🔴 Donna refused: {her message}` and that nothing was sent or changed. Stop.
- **Any other exit**: say what the helper printed, in one line, and that
  nothing was sent. The files stay in `.orc/tmp/task-{id}/`, so a retry
  only needs the same command.
