# Build and check

The steps that turn a spec into checked, committed work on a branch. Any
skill that builds code follows them; `/orc:ship` does in its steps 4.2–5.
Branching, opening the PR and what happens after it stay with the caller.

## What the caller supplies

The steps below use these names. Each caller says what they mean for it.

- **the spec** — the build-ready description of the work: goal, behavior,
  scope in and out, acceptance criteria, tier. Agents are handed it as "the
  spec" or "the issue body".
- **{number}** — the work's number, used in commit messages and scratch file
  names.
- **the decision record** — the Decisions table the build adds to
  (`${CLAUDE_PLUGIN_ROOT}/templates/decisions.md`), and where it is written
  back.
- **stop** — what the caller does when the work can't go on: the scope grew,
  a mockup can't be built as drawn, a decision contradicts a `CLAUDE.md` rule,
  or no progress is possible after the bounded attempts below.
- **{base}** — the repo's default branch. The work is committed on the
  caller's branch, which is already checked out.

## 1. Implement

**Light** — make the change yourself, directly. No agents.

**Standard and Heavy** — break the spec into tasks, each with the files it
owns and the tasks it depends on. A real dependency is something one task
produces that another needs (a schema, an interface), not a shared theme.
Group them into waves: independent tasks with disjoint files run in parallel;
tasks that depend on each other, or share a file, go in different waves. A
small change is one task.

- Invoke `implementer` once per task, a wave at a time, passing the spec,
  the task, its owned files, the focused verification command, any
  mockups, and the rules in `.orc/decisions/resolved.md` that apply to the
  task. It runs on `opus`. Use `sonnet` only for a task that is purely
  mechanical — a rename, boilerplate, config, copying an existing pattern —
  **and** touches none of: auth or permissions, schema or data, shared or
  public interfaces, concurrency, money. When unsure, `opus`.
- Invoke `test-writer` alongside the first wave, passing the spec, the
  repo's test locations and commands, and the test files it owns. It writes
  the tests for the agreed behavior without seeing the implementation. Skip
  it when every criterion is checked by a command or by observation, or the
  repo has no test framework.
- An implementer that stops with a question: answer it from the spec, the
  code and the rules, record the decision, and invoke it again. If the honest
  answer is "this needs work outside the agreed scope" or "this changes
  behavior the engineer agreed to", that is a stop.

**After each wave** (or after your own change, on Light):

1. `git status --short` — only the files the wave owns changed (the
   uncommitted test files aside).
2. Run focused verification on what changed, leaving `test-writer`'s files
   out until step 2.
3. A failure goes back to the implementer that owns the file, with the
   output — or fix it yourself when it's trivial. Three attempts per wave;
   still failing is a stop (can't make progress). A command that can't run
   here at all — a missing binary, service or secret — is not a failure:
   record `not checked here: {command} — {why}` for the PR, and CI is what
   checks it.
4. Commit by explicit path (never `git add .`), `feat(#{number}): {summary}`
   or `fix(#{number}): {summary}`, and push. Add the wave's decisions to the
   decision record (`${CLAUDE_PLUGIN_ROOT}/templates/decisions.md`).

## 2. Tests that can fail

- **Run the new tests**, if any were written. For each failure, find out which side is wrong
  before touching anything: a test that contradicts the spec gets fixed; an
  implementation that misses the spec gets fixed (never weaken an assertion
  to pass). Three rounds, then a stop.
- **Red against base, where it's cheap.** When the focused run takes about a
  minute or less: with the implementation committed and the new tests not
  yet, put each source file the branch modified back to `origin/{base}`
  (`git checkout origin/{base} -- {file}`), delete each it added, run the
  new tests, then restore everything with `git checkout HEAD -- {files}` and
  confirm `git status --short` shows only the tests. Leave tests, manifests,
  lockfiles and `.orc/` alone. Every new test that isn't guarding existing
  behavior must fail there, on its assertion. One that passes tests nothing:
  rewrite or delete it. When the run is slow, or can't work against a partial
  tree, skip this and say so in the PR.
- **Light:** a change in behavior gets a test when the repo has a test
  framework (a bug fix gets a regression test, run once without the fix to
  see it fail). Docs, copy and config get none.
- Commit the tests (`test(#{number}): {summary}`) and push.

## 3. Visual check (work with mockups)

Run the app the way the repo documents (`CLAUDE.md`, the README, the dev
script). With the preinstalled headless browser (Playwright's `chromium`),
open each changed page in each state its mockup names, at desktop (1280) and
phone (390) width, and take a screenshot; reach empty, loading and error
states with seed data or by intercepting the page's requests. Screenshot the
mockup file in the same states and widths. Look at each pair and compare
structure, content and states — styling comes from the app's real components,
so pixel differences don't count.

- A mismatch: fix it (the owning implementer, or yourself) and shoot again.
  Three rounds.
- The page can't be made to match because the mockup can't be built as
  drawn: stop.
- The app can't run here (a missing service, secret or database): that is not
  a stop. Record `not checked here: visual check — {why}` for the PR.

Attach the screenshots as `${CLAUDE_PLUGIN_ROOT}/templates/pr.md` describes.

## 4. Docs and changelog

Update docs the change makes wrong. If the repo keeps a `CHANGELOG.md`, add
an entry in the convention the file already uses (an `Unreleased` section, or
version headings), written for someone using the project. Commit and push.

## 5. Check, scaled to risk

The tier was set in the spec. Check it against the real diff
(`git diff --stat origin/{base}...HEAD`) and raise it if the change turned
out to touch a Heavy trigger or grew; never lower it. Record a change of tier
in the spec.

| Tier | Typical change | Before the PR is done |
|---|---|---|
| **Light** | docs, copy, config, a one-line fix, a small contained change with nothing to trace | verification commands and CI |
| **Standard** | a normal feature or bug fix | Light, plus one independent reviewer checking the diff against the agreed behavior, each finding challenged by a verifier |
| **Heavy** | auth or permissions, payments, schema or data changes, public API or contract changes, external side effects, or more than about 400 changed lines of hand-written code | Standard, plus a four-way review, a deploy scan, mutation or coverage checks where the repo supports them, and an audit of the decision record |

**Light** — nothing more here: the verification commands already ran, and CI
runs once the PR is open. Go to the deploy notes below.

**Standard** — write the diff where agents can read it. They get the spec
and this file, and nothing from the build conversation:

```bash
git diff origin/{base}...HEAD > .orc/tmp/{number}-diff.patch
```

1. Invoke `review-correctness` with the spec and the diff path.
2. For each BLOCKER or WARNING it raises, invoke `finding-verifier` (all in
   parallel) with the finding, the spec and the diff path. REFUTED is
   dropped. CONFIRMED counts. UNCERTAIN: read the code and decide.
3. Fix every finding that counts, in this PR — including a security problem
   in existing code the change touches, and quality problems; nothing is
   deferred. Re-run focused verification, commit, push, and record each one
   as a decision row (Where: `review`). A finding with several reasonable
   fixes: pick one. A fix that needs work outside the agreed scope, or
   changes agreed behavior, is a stop.

**Heavy** — the same, except:

1. In place of the single reviewer, invoke `review-correctness`,
   `review-security`, `review-impact` and `review-quality` in parallel, and
   with them invoke `deploy-risk-scanner` on the same diff. Verify and fix
   their findings as above, then run the agent that raised each fixed
   BLOCKER once more on the new diff.
2. **Mutation or coverage, where the repo supports it.** If `CLAUDE.md` has a
   `## Mutation Testing` section, run its command scoped to the changed
   source files. If a coverage tool is already set up, run the focused tests
   with it and list the changed lines nothing executes. If either finds
   gaps, invoke `test-writer` in `gap-fill` mode, once, with the surviving
   mutants and uncovered lines, and run again. What is still open goes in
   the PR under Scrutinize. Install nothing for this, and plant no breaks by
   hand.
3. Invoke `decision-auditor` with the spec and the diff path. Lower
   each row it re-rates, and add each real choice it found unrecorded.

**Deploy notes.** Heavy: what `deploy-risk-scanner` returned. Light and
Standard: look at the diff yourself for new environment variables or config
keys, changed jobs or schedules, and one-time commands, and write the steps.
A migration or other data change makes the work Heavy. Deploy notes never
block and are never a question — they go in the PR and the caller's report.

**Then, for every tier:** write the decision record back, and do the
Learning pass in `${CLAUDE_PLUGIN_ROOT}/templates/decisions.md` (history, and
any rule a third matching choice promotes), committing `.orc/decisions/` with
the work.
