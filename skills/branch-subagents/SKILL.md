---
name: branch-subagents
description: Coordinate subagents by role, with every subagent working directly in the current checkout and on the current branch, without worktrees, while the main session acts as chief. Planning and review go to Opus, implementation and code research to Sonnet, docs and small tasks to Haiku. Writers edit files in place and leave them uncommitted, and the chief reviews the combined diff and commits it as clean, logical commits. Use this skill whenever the user asks for subagents "on this branch", "in place", "without worktrees" or "no worktree", or when delegated work must build on uncommitted changes in the working tree. Prefer it over worktree-subagents in those cases, even if the user only says "use subagents" or "have an agent do X" while uncommitted work is in play.
---

# Branch subagents (no worktrees)

The main session is the **chief**. It talks to the user, plans the split, writes the briefs, dispatches subagents, reviews what they return and decides what to keep. It does not do large implementation inline.

All subagents work in the user's checkout, on the current branch. They can see uncommitted work, and there's no merge step. The cost is that nothing isolates the agents from each other or from the user's own edits. The rules below exist to make up for that missing isolation.

## Roles and models

| Role | Model | Writes files | Typical work |
|---|---|---|---|
| Planner / architect | `opus` | no | Design, task split, trade-offs |
| Researcher | `sonnet` | no | "How does X work?", finding call sites, gathering facts |
| Implementer | `sonnet` | yes | Code changes plus tests |
| Docs / small tasks | `haiku` | yes | Doc updates, renames, trivial fixes |
| Reviewer | `opus` | no | Final review of the combined diff |

Pass the model with the Agent tool's `model` parameter. Don't set `isolation`. Use a fresh agent (`general-purpose`), not a fork. A fork inherits the chief's whole context, which defeats the point of a narrow, reviewable brief.

If the project's CLAUDE.md, AGENTS.md or memory sets different roles or models, follow those instead. This table is the default.

## Before dispatching writers

1. **Record the starting point.** Run `git status --short` and keep the output. You need it later to tell the user's own pre-existing edits apart from what the agents changed. If a file a writer will own already has user edits, say so in the brief, so the writer builds on those edits instead of reverting them.
2. **Split by file ownership, strictly.** Every file that will change has exactly one owner. Two writers editing the same file at once will silently overwrite each other, because each one reads, edits and writes without seeing the other's change. If two tasks need the same file, run them one after the other.
3. **Serialize tree-wide commands.** Formatters run over the whole repo, `go mod tidy`, code generators, golden-file updates and vendoring all rewrite files the writer doesn't own. Give these to exactly one agent, or to the chief after all writers finish. Parallel writers may only format the files they own.
4. **Decide when verification runs.** While other writers are mid-edit, the tree may not build. With parallel writers, each one runs only targeted checks: its own package's tests, and lint on its own files. The chief runs the full lint/test/build once everyone is done. If a writer needs the whole tree green to make progress, it shouldn't run in parallel.
5. **Shared external state.** The agents also share `~/.kube/config`, Docker, clusters, ports and caches. Never run two agents at once that start clusters, bind fixed ports or mutate global config.

When the parallel split gets awkward (shared files, generated code, whole-tree builds), run the writers one after the other. Running them in sequence on one branch is simple and safe. Parallel writers on one branch only pay off when the files are clearly disjoint.

## Writing the brief

The brief is the only context the subagent gets. Write it like a ticket for a capable peer who has never seen this conversation. Use this skeleton:

```
## Goal
<one or two sentences: the outcome, not the steps>

## Context
<relevant files, functions, decisions the user made, what was ruled out>
You are working directly in the user's checkout on branch <branch>. It contains uncommitted
changes that are not yours (<list files if relevant>). Build on them; never revert them.

## Scope
You own (may edit): <files/packages>
Read-only for you: everything else. Other agents may be editing <files> right now.

## Rules
<repo rules that matter: comment style, "never hand-edit golden files", etc. Paste them in.>
- Do not run any git command that changes state: no add, commit, stash, checkout, restore,
  reset, clean, rebase, merge or switch. Read-only git (status, diff, log) is fine.
- Do not run repo-wide formatters, generators or `go mod tidy`; format only files you own.
- No side effects outside the repo (<clusters, kubeconfig, global installs>) unless stated here.

## Done means
- <targeted verification for the owned files, e.g. `go test ./internal/foo/...`>
- Leave all changes uncommitted. The chief commits after review.

## Report back
- Files changed (and anything created or deleted)
- Verification commands run and their result (paste failures verbatim)
- If the work has separable logical parts, which files belong to each
- Anything you were unsure about, skipped, or think the chief should decide
```

Writers must not run state-changing git commands because the index and working tree are shared. A `git stash` or `git checkout -- .` from one agent wipes out everyone else's work, including the user's. A `git add` or `git commit` races with the other agents and mixes their changes into one commit.

## Dispatching

- Send independent subagents in a **single message** so they run concurrently. Dependent or overlapping tasks go one at a time.
- Subagents run in the background, and you get a notification when each one finishes. Don't poll, and don't do the delegated work yourself while you wait.
- While writers run, the chief must not edit files they own. Non-overlapping work is fine.

## Reviewing

Once all writers are done:

1. Confirm the facts yourself rather than trusting the summaries.
   ```sh
   git status --short
   git diff --stat
   ```
   Compare against the starting point. Files that changed but belong to no writer's scope need an explanation before anything else happens.
2. Run the project's full verification (lint/test/build) in the tree. This is the first time the combined result gets checked.
3. For anything beyond a trivial change, dispatch an **Opus reviewer** (read-only). Give it the list of changed files, the goals from the briefs and the repo rules. Tell it which pre-existing diffs belong to the user, so it reviews only the agents' work. Don't give it your opinion of the change, so its read isn't anchored on yours. Ask for concrete defects with file:line, ranked by severity.
4. If changes are needed, send follow-ups to the same writer (SendMessage to its agent ID) so it keeps its context. The same file-ownership rules still apply.

## Committing

The **chief** commits when it sees fit, without waiting to be asked. Subagents never commit. If the user says to leave the work uncommitted, do that instead. This covers local commits only: don't push or open a PR unless asked, and if the current branch is the default branch, create a branch first.

A big PR made of clean, logical commits is easier to review at the final stage than one large diff: the history is clear, noise is isolated, and feedback can target one commit. This only holds when the commits are curated, not a raw dump of trial-and-error edits.

- **Choose the number of commits with common sense.** Split when the work has parts a reviewer would want to read separately, such as a refactor, the feature built on it, and generated files. Keep a simple, straightforward change as one commit.
- **Commit after review and verification**, so fixes go into the commit they belong to instead of trailing "fix review comments" commits. On long work, commit each logical part once it's finished and verified and no writer is still editing its files.
- **Make each commit stand on its own.** Keep tests with the code they cover, order commits so each builds on the previous one, and use the project's commit style.
- **Keep the user's edits out.** Stage explicit paths (`git add <files>`, not `git add -A`), then check `git diff --staged` before committing. If a file mixes agent edits with the user's own, or the user already had changes staged, and you can't separate them cleanly, ask the user.

To discard a writer's work, ask the user before reverting anything. A file may mix agent edits with the user's own, and `git checkout -- <file>` would destroy both.

## Reporting to the user

Subagent reports aren't shown to the user. The chief relays what matters: which files changed, the commits made (sha + subject), anything left uncommitted, verification results with real output on failure, review findings that were fixed or left open, and decisions the user needs to make. State what was verified. If something was skipped, say so.

## When not to use this

- A change of a few lines that the chief can make and verify in a handful of tool calls. Doing it inline is cheaper.
- Several large parallel writers that touch overlapping areas, when the work is committed. Use `worktree-subagents` instead, where each writer gets its own tree.
