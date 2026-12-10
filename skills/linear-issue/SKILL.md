---
name: linear-issue
description: Create a Linear issue in a given project, assigned to the user, with a short human-readable description that opens with the problem and the change in plain prose, then lists Scope, Out of scope and Done when. Use this whenever the user asks to create, file, open, log or write a Linear issue or ticket, pastes a linear.app project link and describes work to track, or says things like "make a ticket for this", "add this to the X project in Linear", or "track this in Linear", even if they don't mention the format or assignment.
---

# Create a Linear issue

The user wants tickets a teammate can read in about a minute and come away knowing **why** the work matters, **what** we will do, **where the edges are**, and **what done looks like**. Write for a human, not an agent.

## 1. Work out the project

The project changes from issue to issue, so never assume one from a previous ticket.

- If the user gave a Linear project URL, e.g. `https://linear.app/<workspace>/project/example-project-0123456789ab/issues`, take the segment after `/project/` (`example-project-0123456789ab`) and pass it to `get_project`.
- If they named the project, pass the name to `get_project`.
- If there is no project at all, ask which project before creating anything.

From the project, take its **team** (required by `save_issue`). If the project spans several teams, ask which one.

## 2. Check for duplicates

Run `list_issues` filtered to the project with a short keyword `query` from the title. If a matching open issue exists, show it to the user and ask whether to update it or still create a new one.

## 3. Write the issue

**Title**: a verb-led statement of the outcome, specific enough to stand alone in a list. E.g. "Configure the build cache with Terraform", "Validate the config file before the service starts". Not "Cache issue" or "Terraform work".

**Description**: use this shape.

```markdown
<Paragraph 1 — the problem today. 1–3 short sentences: how it works now, and what that costs (manual steps, risk, no record, blocked people). Concrete, no headings.>

<Paragraph 2 — the change. 1–2 sentences: what we will do and the result it gives us, in plain words.>

<Optional one line: links or pointers that matter — a decision record, design doc, branch, related issue.>

## Scope

* <a concrete decision or piece of work, stated as a fact: "One read-only account per team.">
* <...>

## Out of scope

* <something a reader might assume is included, and isn't. Add a short reason or "Deferred" where useful.>

## Done when

* <an observable result someone can check>
* <...>
```

Why this shape works:
- **No "Business Context" heading.** The two opening paragraphs carry the why and the what as prose, which reads faster than labelled boxes. Lead with the current pain so the reader can judge priority without asking.
- **Scope lists decisions, not tasks.** Each bullet states what will be true ("Secrets never expire", "State lives in a versioned bucket"), including the choices already made. This is where the useful detail goes.
- **Out of scope prevents scope creep.** Name the adjacent things people will ask about. If nothing obvious is adjacent, leave the section out rather than inventing filler.
- **Done when is checkable.** 2–5 bullets a person could verify end to end ("A test team is onboarded by a PR and removed again by a PR"), not goals ("Better onboarding").
- **Short and plain.** Usually 100–250 words. Short declarative sentences, concrete names (repos, tools, components), the same term for the same thing throughout, no filler like "This ticket aims to...".
- Ground every statement in what the user said or what you found. Don't invent metrics, customers, or decisions. If you can't write the problem paragraph without guessing the why, ask one quick question first. If scope decisions are genuinely open, say so in a bullet ("Retention policy: to decide") rather than picking one.
- Extra detail for agents (implementation plan, file lists, logs) goes in a collapsible section at the very end:

  ```
  >>> Notes
  details...
  >>>
  ```

## 4. Create it

Call `save_issue` with:
- `title`, `description`
- `team`: from step 1
- `project`: the project id/slug from step 1
- `assignee`: `"me"` (always assign to the user unless they say otherwise)

Set priority, labels, cycle or estimate only if the user asked for them.

## 5. Report back

Reply with the issue identifier and URL, plus the title. Don't repeat the whole description unless asked. If the user asked for several issues, create each one and list them all.
