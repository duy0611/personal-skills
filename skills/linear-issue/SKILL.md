---
name: linear-issue
description: Create a Linear issue in a given project, assigned to the user, with a short human-readable description in the Business Context / What / Acceptance Criteria format. Use this whenever the user asks to create, file, open, log or write a Linear issue or ticket, pastes a linear.app project link and describes work to track, or says things like "make a ticket for this", "add this to the X project in Linear", or "track this in Linear", even if they don't mention the template or assignment.
---

# Create a Linear issue

The user wants tickets that a teammate can read in under a minute and understand **why** the work matters and **what** done looks like. Write for a human, not an agent.

## 1. Work out the project

The project changes from issue to issue, so never assume one from a previous ticket.

- If the user gave a Linear project URL, e.g. `https://linear.app/<workspace>/project/installation-improvements-96791e58bc39/issues`, take the segment after `/project/` (`installation-improvements-96791e58bc39`) and pass it to `get_project`. The trailing hex is the project's slug id.
- If they named the project, pass the name to `get_project`.
- If there is no project at all, ask which project before creating anything.

From the project, take its **team** (required by `save_issue`). If the project spans several teams, ask which one.

## 2. Check for duplicates

Run `list_issues` filtered to the project with a short keyword `query` from the title. If a matching open issue exists, show it to the user and ask whether to update it or still create a new one.

## 3. Write the issue

**Title**: short and specific, imperative or noun phrase, no trailing period. E.g. "Validate GPU drivers before installer starts", not "Installer issue".

**Description**: use exactly this structure:

```markdown
## Business Context
<1–3 sentences: why this matters. Who is affected, what pain or risk exists today, what it costs (time, support load, failed installs, blocked customers).>

## What
<1–3 sentences or a few bullets: what we will change or build. Describe the outcome, not an implementation plan.>

## Acceptance Criteria
- [ ] <observable, testable condition>
- [ ] <observable, testable condition>
```

Guidelines, and why:
- **Short.** Aim for roughly 60–150 words total. Long tickets don't get read; the reader should get the point from a skim.
- **Why before what.** Business Context exists so a reviewer can judge priority without asking. Ground it in the user's words; don't invent metrics or customers they didn't mention.
- **Plain language.** Short sentences, no filler ("This ticket aims to..."), consistent terms.
- **Acceptance criteria are checkable.** 2–5 items, each something a person could verify ("Installer exits with a clear error if X is missing"), not vague goals ("Better UX").
- If the user supplied implementation details, logs, or file paths worth keeping, put them in a collapsible section at the end so they don't crowd the human part:

  ```
  >>> Notes
  details...
  >>>
  ```

If the user's request is too thin to write a real Business Context (you'd have to guess the why), ask one quick question rather than inventing it.

## 4. Create it

Call `save_issue` with:
- `title`, `description`
- `team`: from step 1
- `project`: the project id/slug from step 1
- `assignee`: `"me"` (always assign to the user unless they say otherwise)

Set priority, labels, cycle or estimate only if the user asked for them.

## 5. Report back

Reply with the issue identifier and URL, plus the title. Don't repeat the whole description unless asked. If the user asked for several issues, create each one and list them all.
