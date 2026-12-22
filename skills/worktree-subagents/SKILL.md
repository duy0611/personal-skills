---
name: worktree-subagents
description: Coordinate subagents by role, with each code- or doc-writing subagent working in its own git worktree, while the main session acts as chief. Planning and review go to Opus, implementation and code research to Sonnet, docs and small tasks to Haiku. Writers commit on their worktree branch, and the chief reviews the work and lands it as clean, logical commits. Use this skill whenever you are about to delegate a code change, run several implementers in parallel, split a feature across agents, or hand edits to a subagent, even when the user only says "use subagents", "parallelize this", "have an agent implement X" or "fan this out" without mentioning worktrees. If the user wants the work on the current branch without worktrees, or the task depends on uncommitted changes, use branch-subagents instead.
---

# Worktree subagents

The main session is the **chief**. It talks to the user, plans the split, writes the briefs, dispatches subagents, reviews what they return and lands the work. It does not do large implementation inline.

Subagents that **write** files get their own git worktree. Read-only subagents (research, planning, review) run in the main tree because they change nothing. Worktrees keep writers from editing the user's checkout, keep parallel writers from editing the same tree, and turn each writer's result into a branch the chief can review and land.

## Roles and models

| Role | Model | Worktree | Typical work |
|---|---|---|---|
| Planner / architect | `opus` | no | Design, task split, trade-offs |
| Researcher | `sonnet` | no | "How does X work?", finding call sites, gathering facts |
| Implementer | `sonnet` | **yes** | Code changes plus tests |
| Docs / small tasks | `haiku` | **yes** if it edits files | Doc updates, renames, trivial fixes |
| Reviewer | `opus` | no | Final review of each branch before it lands |

Pass the model with the Agent tool's `model` parameter, and the worktree with `isolation: "worktree"`. Use a fresh agent (`general-purpose`), not a fork. A fork inherits the chief's whole context, which defeats the point of a narrow, reviewable brief.

If the project's CLAUDE.md, AGENTS.md or memory sets different roles or models, follow those instead. This table is the default.

## Before dispatching writers

1. **Know the base.** A worktree is created from the current `HEAD` commit. Uncommitted changes in the user's tree are **not** in it. Run `git status` first. If the task depends on uncommitted work, tell the user and ask whether to commit it first or to describe the needed parts in the brief. Don't commit on the user's behalf without asking.
2. **Split by file ownership.** Parallel writers should touch disjoint files. If two tasks must edit the same file, run them one after the other: land the first, then dispatch the second from the new `HEAD`. Shared hot spots like generated files, golden files, lockfiles and `go.mod` belong to exactly one writer.
3. **Isolation covers files only.** Worktrees share everything outside the repo: `~/.kube/config`, Docker, k3d/kind clusters, ports, caches, `$HOME` dotfiles, cloud credentials. Never run two agents that start clusters, bind fixed ports or mutate global config at the same time. Forbid such side effects in the brief unless the task needs them.
4. **Remember the gitignored state.** A fresh worktree has no build output, no local env files and no untracked config. Toolchain managers may need trust or install there (for example `mise trust && mise install`). Mention this in the brief when it applies.

## Writing the brief

The brief is the only context the subagent gets. Write it like a ticket for a capable peer who has never seen this conversation. Use this skeleton:

```
## Goal
<one or two sentences: the outcome, not the steps>

## Context
<what you already know: relevant files, functions, decisions the user made, what was ruled out>
Base: you are in a git worktree created from <commit sha / branch>. <Note any uncommitted
user work that is NOT present here, if relevant.>

## Scope
In scope: <files/packages you own>
Out of scope: <files other agents own; do not touch>

## Rules
<repo rules that matter: commit format, comment style, "never hand-edit golden files", etc.
Paste them in. Don't assume the agent will read them.>
- Work only inside this worktree. Never cd into or edit the main checkout.
- No side effects outside the repo (<clusters, kubeconfig, global installs>) unless stated here.

## Done means
- <verification commands that must pass, e.g. lint, test, build>
- Commit on this worktree's branch using <Conventional Commits / project style>,
  as curated logical commits: one per logical change, tests with the code they cover, no
  "wip" or "fix previous commit" commits. A simple change is a single commit.
  Do not push. Do not merge.

## Report back
- Worktree path and branch name
- Commits (sha + subject)
- Verification commands run and their result (paste failures verbatim)
- Anything you were unsure about, skipped, or think the chief should decide
```

Keep the scope narrow. If you can't write a clear Goal and Scope, the split isn't ready. Plan more, or ask the user.

## Dispatching

- Send independent subagents in a **single message** so they run concurrently.
- Subagents run in the background, and you get a notification when each one finishes. Don't poll, and don't do the delegated work yourself while you wait.
- While writers run, the chief can do non-overlapping work, such as preparing the review brief or answering the user.

## Reviewing a returned branch

When a writer reports back:

1. Confirm the facts yourself rather than trusting the summary. The report may be wrong while sounding certain.
   ```sh
   git worktree list
   git log --oneline <base>..<branch>
   git diff --stat <base>...<branch>
   ```
2. For anything beyond a trivial change, dispatch an **Opus reviewer** (read-only, no worktree). Give it the branch name, the base, the goal from the original brief and the repo rules. Don't give it your opinion of the change, so its read isn't anchored on yours. Ask for concrete defects with file:line, ranked by severity.
3. If changes are needed, send follow-ups to the same writer (SendMessage to its agent ID) so it keeps its context and worktree. Spawning a new writer loses both. Ask it to fold each fix into the commit it belongs to (amend, or fixup and autosquash) rather than add a "fix review comments" commit. Rewriting is safe here because the branch is unpushed and hasn't landed.
4. Check that the commits read well as history, not only that the final diff is right. If they are a trial-and-error dump, have the writer regroup them before landing.

## Landing

Land branches one at a time, in dependency order. Re-check `git status` in the main tree first, because the user may have edited files meanwhile.

The chief lands work as commits when it sees fit, without waiting to be asked. This covers local commits only: don't push or open a PR unless asked, and if the current branch is the default branch, create a branch first.

A big PR made of clean, logical commits is easier to review at the final stage than one large diff: the history is clear, noise is isolated, and feedback can target one commit. This only holds when the commits are curated, not a raw dump of trial-and-error edits.

Use common sense to choose between several commits and one:

- **Several logical commits:** `git merge --ff-only <branch>` when possible, otherwise `git cherry-pick <base>..<branch>`. This keeps the writer's curated commits. Split when the work has parts a reviewer would want to read separately, such as a refactor and the feature built on it.
- **One commit:** for a simple, straightforward change. If the branch has more than one commit, run `git merge --squash <branch>` and then `git commit` with a message in the project's style. Check first that the user has nothing staged, or their changes end up in that commit.
- **User wants the work uncommitted:** `git merge --squash <branch>` and stop there. The changes stay staged for the user to commit.

After each landing, run the project's verification (lint/test/build) **in the main tree**. A branch that passed alone can still break when combined with another.

If a merge conflicts, resolve it only when the resolution is obvious. Otherwise stop and show the user the conflict.

## Cleanup

Worktrees with no changes are removed automatically. Ones with commits remain. After a branch has landed:

```sh
git worktree remove <path>
git branch -D <branch>   # -D because squashed or cherry-picked branches look unmerged to git
```

Before removing, check that the worktree has no uncommitted leftovers (`git -C <path> status --short`). Never remove a worktree whose work hasn't landed or been explicitly discarded by the user.

## Reporting to the user

Subagent reports aren't shown to the user. The chief relays what matters: what landed (sha + subject of each commit) or is staged, verification results with real output on failure, review findings that were fixed or left open, and decisions the user needs to make. State what was verified. If something was skipped, say so.

## When not to use this

- A change of a few lines that the chief can make and verify in a handful of tool calls. Doing it inline is cheaper than a brief, a worktree and a review.
- Pure questions or research. Use a read-only agent with no worktree, or answer directly.
- Tasks that must see the user's uncommitted work, when the user doesn't want it committed. Use `branch-subagents` instead.
