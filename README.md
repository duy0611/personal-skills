# personal-skills

Personal Claude Code skills, packaged as a Claude Code plugin and installable with `npx skills`.

| Skill | What it does |
| --- | --- |
| `branch-subagents` | Coordinate subagents by role, all working in the current checkout and branch. |
| `worktree-subagents` | Coordinate subagents by role, each writer in its own git worktree. |
| `elephant-goldfish` | Spec and design review workflow (see the skill for details). |
| `linear-issue` | Create a Linear issue in a given project, assigned to you, using Business Context / What / Acceptance Criteria. |
| `pr-slack-announce` | Post a GitHub PR to Slack as a "New PR" review request. |

## Install

### Claude Code plugin

```bash
claude plugin marketplace add duy0611/personal-skills
claude plugin install personal-skills@duy0611-skills
```

Or, in a Claude Code session: `/plugin marketplace add duy0611/personal-skills`, then `/plugin install personal-skills@duy0611-skills`.

Plugin skills are namespaced, e.g. `/personal-skills:linear-issue`.

### npx (skills CLI)

```bash
# all skills, user-wide, for Claude Code
npx skills add duy0611/personal-skills -g -a claude-code

# a single skill
npx skills add duy0611/personal-skills --skill linear-issue -g -a claude-code
```

## Layout

```
.claude-plugin/
  plugin.json        # plugin manifest
  marketplace.json   # makes this repo its own marketplace
skills/<name>/SKILL.md
```
