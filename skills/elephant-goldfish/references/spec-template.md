# Spec template

Copy into `specs/<slug>.md`. Keep it as short as the problem allows. Write it so a reviewer who has seen nothing else can judge it and an engineer can build it. Delete sections that truly don't apply, but don't delete Edge cases, Acceptance criteria or Relevant files.

```markdown
# <Title>

Status: Draft | In review | Approved | Amended
Spec id: <slug>   Approved at: <commit sha or blob hash, filled at freeze>
Base: <branch @ sha the work starts from>

## Problem
<What is wrong or missing today, who it hurts, and why now. 2-5 sentences.>

## Goals
- <outcome, not implementation>

## Non-goals
- <explicitly out of scope; reviewers use this to tell gaps from deliberate omissions>

## Constraints & context
- <deployment shape (replicas, regions), SLAs, data volumes, dependencies, team/tech constraints>
- <facts the Elephant learned from the code or the user that a reviewer must know>

## Decisions
| # | Decision | Alternatives considered | Why |
|---|---|---|---|
| D1 | | | |

## Design
<Components, data flow, state, where it lives. Diagrams in text are fine.>

## Interfaces & data
<API signatures, schemas, config keys, migrations. Signatures and pseudocode only, no implementation.>

## Edge cases & failure modes
| Case | Expected behaviour |
|---|---|
| <dependency down / concurrent writes / empty input / limit reached / retry / partial failure> | |

## Acceptance criteria
Each one testable, observable, and owned by exactly one implementer.
- **AC-1**: <Given … when … then …>
- **AC-2**:

## Rollout & rollback
<flags, migration order, how to undo>

## Open questions
- <unresolved; must be empty or explicitly deferred before approval>

## Relevant files
Paths a reviewer must read to judge this design (existing code that is touched, called or constrains it).
- `path/to/file`: why it matters

## Review log
<appended by the Elephant at each gate; raw reports in specs/<slug>.reviews/round-<n>/>
### Round 1: comprehension, hostile, tech-lead, edge-case, security (not run: none)
| Finding | Lens | Severity | Proposed | User decision | Change made |
|---|---|---|---|---|---|
| | | | Fix / Contest / Ask / Drop | | |
```
