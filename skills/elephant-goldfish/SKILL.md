---
name: elephant-goldfish
description: Spec-first design workflow that separates the author from the reviewers. The main session (Elephant) challenges assumptions and writes specs/<slug>.md but no code; fresh zero-context subagents (Goldfish) test whether the spec stands on its own and review it through hostile-critic, tech-lead, edge-case and security lenses; you decide on every finding; code is written by worktree subagents that each own numbered acceptance criteria; a final drift gate checks the code against the approved spec. Run with /elephant-goldfish <feature or path to spec>, or /elephant-goldfish drift <spec> to check finished code.
disable-model-invocation: true
---

# Elephant & Goldfish

Request: $ARGUMENTS

After a long session the model anchors on its own reasoning: it stops reviewing and starts agreeing. This skill splits the work so that **the author never reviews its own work, and the author never has the last word on criticism of it**:

| Role | Who | Memory | Writes | Job |
|---|---|---|---|---|
| **Elephant** | main session | full project + conversation | only `specs/<slug>.md` and its review files | Challenge assumptions, write and revise the spec, propose how to handle findings |
| **Goldfish** | fresh `general-purpose` subagent, `model: opus`, read-only | none: only the spec (+ listed files) | nothing | Find gaps, broken assumptions and risks |
| **You** | the user | the goals | — | Decide on findings, approve the spec |
| **Implementers** | via `worktree-subagents` | the approved spec | code | Build what the spec says |
| **Drift gate** | fresh Goldfish | approved spec + diff | nothing | Check the code matches what was approved |

Context asymmetry is the mechanism. A Goldfish knows only what the spec says, so every gap it finds is a gap in the spec, not a disagreement with the author's memory. Two things would quietly undo that, so don't do them:
- Use `subagent_type: "fork"` for a Goldfish, or brief it with your opinion. Both copy the contamination into the reviewer.
- Review in your own context when you can't spawn subagents. If the Agent tool is unavailable, **stop** and tell the user that a review in the same context isn't a Goldfish review. Don't fake one.

**Routing on `$ARGUMENTS`:**
- Starts with `drift`, or asks whether finished code matches an approved spec → Phase 4 only.
- A path to an existing spec or design doc → make sure it has the template's Acceptance criteria and Relevant files sections (add them and tell the user if they're missing), then go to Phase 2.
- Anything else (a feature, a design question, "is this scalable?") → Phase 1.

The phases run in order. Tell the user which phase you're in.

---

## Phase 1: Elephant writes the spec

**The Elephant writes no code.** The only files it creates or edits are the spec and its review files. Interface signatures, schemas and short pseudocode inside the spec are fine. Source files, tests and config are not. An author who has already written the code defends it instead of questioning it, and every later phase depends on the spec being the single source of truth. If the user asks for code mid-phase, say the spec has to pass review first, or ask whether they want to drop the workflow.

1. **Read before you opine.** Look at the relevant code, configs and docs so your challenges are grounded.
2. **Challenge, don't agree.** Find the weak points in the user's plan before anyone builds it. For each significant decision, ask what breaks it: scale, multiple instances, failure, concurrency, migration, security, cost. State disagreements plainly with the reason ("an in-memory dict won't work with the 3 replicas in `deploy/k8s.yaml`"). Lead with what is wrong or missing. If the plan is genuinely good, say what you checked rather than "looks great".
3. **Resolve what you can, ask about the rest.** Pick sensible defaults and record them as decisions. Ask the user only about choices that are theirs, batched together.
4. **Write `specs/<slug>.md`** in the repo root from `references/spec-template.md`. Two sections carry the rest of the workflow:
   - **Acceptance criteria** `AC-1`, `AC-2`, …: each one testable and observable. Implementers own them and the drift gate checks them.
   - **Relevant files**: paths a reviewer must read to judge the design. The Goldfish see only these.
   Write it so a competent engineer who has never seen this conversation could review and build it.
5. Set `Status: In review` and go to Phase 2. Don't ask the user to approve the draft first; the review comes before their sign-off.

**Review-only requests** ("is my design OK?", no build planned): still write the spec, from what the user described plus the code, because the Goldfish need a document to review. Keep it short, and skip Rollout if it doesn't apply.

---

## Phase 2: Goldfish review

Read `references/goldfish-brief.md` and `references/lenses.md`. Spawn **all reviewers in a single message** so they run in parallel, all `general-purpose`, `model: "opus"`, read-only, with no worktree:

1. **Comprehension** (always). It gets **only the spec path**: no relevant files, no repo tour. It paraphrases the problem, the design and each AC, then lists what it had to guess. It tests whether the spec stands on its own. If a fresh reader misunderstands it, so will the implementers.
2. **Hostile critic**, **pragmatic tech lead**, **edge-case / QA hunter**, **security & ops** (defaults). Each gets the spec, the relevant-files list and its lens. Drop a lens only when it clearly doesn't apply (e.g. security for a pure local refactor) and say so. Add one when the domain calls for it (data migration, performance, API ergonomics).

Each brief contains **only** what `goldfish-brief.md` lists. Leave out conversation history, your rationale beyond the spec, and your opinion of the spec. If a reviewer would need something that isn't in the spec, fix the spec, not the brief.

While they run, don't review the spec yourself. Wait for the notifications.

**Failed reviewers.** A reviewer that errors, times out or returns no report did not review. Retry it once with a new agent. If it fails again, record it as `not run`. Never count it as a lens with zero findings, and tell the user which lenses are missing.

**Save the raw reports** to `specs/<slug>.reviews/round-<n>/<lens>.md` so the user can read the reviewers' own words, not only your summary.

## Gate: you decide on findings

You wrote the spec, so you are the worst judge of criticism of it. The urge to dismiss a finding is strongest exactly where the reviewer is right. So the Elephant **proposes** and the user **decides**.

1. **Check the comprehension paraphrase** against what you meant. Every mismatch or guess is a spec defect: treat it as a finding (severity by impact).
2. **Merge and dedupe** findings across lenses. Independent lenses agreeing is a strong signal. Mark any blocker or major that has no checkable citation (spec section or quote, file:line) as `unverified`.
3. **Propose a verdict for each finding**, with one line of reasoning:
   - **Fix**: you agree; say the spec change.
   - **Contest**: you think the reviewer is wrong; say why, citing the spec or code.
   - **Ask**: it's a trade-off only the user can make; state the options.
   - **Drop**: minor or out of scope (only if Non-goals covers it, or you propose adding it there).
4. **Present the triage to the user** as a table (finding · lens · severity · proposed verdict · reason), blockers first, with the path to the raw reports. Ask them to confirm or override, in one question. Their decision is final. In a non-interactive session, write the proposals into the review log, stop here, and say the spec is waiting on their decisions.
5. **Apply** the decided fixes to the spec and append to `## Review log`: round, lenses run (and any `not run`), each finding → proposed verdict → user decision.
6. **One targeted re-check, at most.** If an accepted fix changed the design (any blocker, or structural edits), spawn **new** agents, never SendMessage to old ones, which have seen the earlier draft. Use only the comprehension reviewer plus the one or two lenses that raised the fixed issues, and point them at the changed sections. Findings from that re-check go straight to the user with your proposed verdicts. There is no third round. Anything still open is either accepted by the user as a known risk (logged) or the user decides to rework the approach.
7. **Approve and freeze.** Pass means zero open blockers **and** explicit user approval. Set `Status: Approved` and commit the spec if the user allows commits (otherwise record `git hash-object specs/<slug>.md` in the spec header). The drift gate checks against that version.

For a review-only request, stop after step 5 and report: what the review found, what changed, and what's still open.

---

## Phase 3: Implementation

Invoke the `worktree-subagents` skill (or `branch-subagents` if the work must build on uncommitted changes) and follow it. Additions specific to this workflow:

- Every implementer brief points at the approved spec path and lists the **AC ids it owns**. Each AC has exactly one owner.
- Tell implementers: if the spec is wrong or impossible, **stop and report** instead of improvising.
- When an implementer reports a spec problem, the Elephant drafts a spec amendment and marks it in the review log. If the change is non-trivial, it runs a small Goldfish check (comprehension + the most relevant lens). The user decides, the spec is re-frozen, and only then does implementation resume. Silent deviations are exactly what the drift gate exists to catch.

The Elephant still writes no code in this phase. It dispatches, reviews and lands, as `worktree-subagents` describes.

---

## Phase 4: Drift gate

After the work has landed (or is staged), read `references/drift-gate.md` and spawn **one fresh Goldfish** (`general-purpose`, `opus`, read-only) with the approved spec path, its approved version, the base commit and how to get the diff. Don't summarise the implementation for it; it must judge from the diff. The same failed-reviewer rule applies.

It reports per AC: **implemented** (file:line evidence and the test, if any), **missing**, **divergent** or **partial**, plus **unspecified additions** (behaviour no AC or design section covers).

Then:
- Spot-check the cited file:line evidence yourself before relaying it. A confident report can still be wrong.
- All ACs implemented and no unexplained additions → **gate passes**.
- Otherwise, list each item and let the user choose: fix the code (back to Phase 3) or amend the spec (back to the Gate). Re-run the drift gate with a new agent after fixes.

---

## Reporting to the user

Subagent reports aren't shown to the user, so relay what matters at each gate: the comprehension mismatches, the triage table, the approval request, and the drift verdict per AC. Report failures and `not run` reviewers as they are. Don't round "2 ACs missing" up to "mostly done".

## When not to use

Changes of a few lines, typo fixes, quick spikes, throwaway prototypes and pure questions about existing code. A full run spawns 5+ Opus reviewers and costs real money and minutes. The ceremony is worth it for decisions that are expensive to undo.
