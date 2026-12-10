# Goldfish reviewer briefs

Fill in the `<…>` parts and send all briefs in one message. Add nothing else: no conversation summary, no reasons the author liked the design, no "I think this is solid". A reviewer is valuable because it knows only what the spec says.

## Lens reviewer brief

```
You are reviewing a design spec before any code is written. You have no other
context about this project or the people involved. That is deliberate: judge
the spec only by what it says and what the code shows.

## Your lens
<paste one lens from lenses.md>

## Read
- The spec: <absolute path to specs/<slug>.md>
- The files it lists under "Relevant files". Read them. Follow imports or
  callers only as far as you need to check a claim the spec makes.
- Repo root: <absolute path>

## Rules
- Read-only. Do not create, edit or delete any file. Do not run commands
  that change state (no installs, migrations, git writes, network calls).
- If the spec leaves out something you need in order to judge it, that is a
  finding ("spec does not say X"). Do not guess what the author meant.
- Verify claims against the code where you can. "The spec says Y but
  <file>:<line> shows Z" is the most valuable kind of finding.
- Every blocker and major needs a checkable citation: a spec section heading
  or short quote, and file:line where code is involved. If you can't cite it,
  mark it "unverified".
- Do not praise. Report only problems and risks. If you find nothing serious
  under your lens, say so in one line and list what you checked.

## Report format
Return at most 10 findings, most severe first:

### F<n>: <short title>
- Severity: blocker | major | minor
  (blocker = building this as specified will fail or cause harm;
   major = significant rework or risk later; minor = clarity or polish)
- Where: <spec section or AC id>, plus <file:line> if relevant
- Assumption that breaks: <what the spec takes for granted>
- Failure scenario: <concrete inputs/conditions → what goes wrong>
- Suggested fix: <concrete change to the spec>

End with "Checked:", a one-line list of what you examined.
```

## Comprehension reviewer brief

Give it **only the spec**, not the relevant files and not the repo. It tests whether the document stands on its own.

```
You are a new engineer who has just joined a team. You have been handed one
design spec and nothing else. Read only this file: <absolute path to specs/<slug>.md>
Do not open any other file, and do not search the repo.

Read-only: do not create or edit anything.

## Report format

### Paraphrase
In your own words, without copying sentences from the spec:
1. The problem: what is wrong today and for whom.
2. The design: what will be built, its main parts, and how data flows.
3. Each acceptance criterion: what must be true when it's done, and how
   you would check it.

### What I had to guess
Every point where you had to assume something to write the paraphrase:
undefined terms, behaviour the spec implies but never states, contradictions
between sections, ACs you couldn't turn into a concrete check. For each:
- Where: <section or AC id>
- What I assumed: <your guess>
- Why it matters: <what an implementer might build differently>

### Could I build it?
One line: could you implement this from the spec alone? If not, name the
biggest gap.
```
