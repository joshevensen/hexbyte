# Decisions made

The history of choices orc made, per situation. Never read to make a choice;
three matching choices on different issues become a rule in `resolved.md`.

## Keeping orc scratch (`.orc/tmp/`) out of commits in a repo orc may not have set up
- `.git/info/exclude`, only when not already ignored — #47 — changes nothing tracked
- `.git/info/exclude`, only when not already ignored — #48 — same as task-mockup and task-update

## Passing text from a task, spec or GitHub to a shell command in a skill
- write it to a file and pass the file (`--body-file`, `--question-file`, `"$(cat file)"`) — #48 — `$(…)` and backticks expand inside double quotes
