---
name: pr-slack-announce
model: haiku
description: Post a GitHub pull request to Slack as a "New PR" review request in the exact CM CI bot format (:cmci: emoji, repo, linked title, author and reviewers as Slack mentions, branch). Use whenever the user asks to announce, share, post, ping reviewers about, or request review for a PR in Slack, gives a PR URL/number and mentions Slack or the review channel, or says things like "send this PR to the team", "notify reviewers on Slack", or "post the PR review message".
---

# PR → Slack review announcement

Reproduces the CM CI bot's "New PR" message, so a PR announced by hand looks like the automated ones. The bot sends Block Kit with its own token. The Slack MCP tools only take markdown, so this skill reproduces the same layout in markdown:

```
:cmci: **New PR** in `ConfidentialMind/stack`
**[docs(adr): record the shared fileparser service decision](https://github.com/ConfidentialMind/stack/pull/2942)**
**Author:** <@U0B1ERYHA5Q>    **Reviewers:** <@U090TRQEH32>
Branch: `docs/con-3967-rag-memory-adr` -> `main`
```

Author and Reviewers share one line, separated by em spaces, in place of the bot's side-by-side fields. Don't use a markdown table: Slack drafts show it as raw pipes. Slack shows `<@ID>` as the person's name and notifies them.

## Steps

1. Identify the PR: a URL, a number (+ repo; default to the current git repo, else `ConfidentialMind/stack`), or a branch name for "my current PR".
2. Build the message with the bundled script. Don't hand-write it, so that the format and the user mapping stay the same every time:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/build_message.py" <url|number|branch> [-R owner/repo]
   ```
3. Send the script output unchanged to channel `C0B246C9QP9` (#pr-git, where the CM CI bot posts) unless the user names another channel or a thread:
   - Default, or when the user asks for a draft or preview, or hasn't seen the message yet: `slack_send_message_draft`.
   - Only when the user clearly asks to post or send it: `slack_send_message`. If a draft already exists, pass its `draft_id` so it gets replaced.
   Don't reformat it or add commentary.
4. Reply with the link the tool returns. If any author or reviewer showed up as a plain name instead of a `<@ID>` mention, they aren't in the map. Say so and offer to add them.

## Updating the user map

Edit `SLACK_IDS` in `scripts/build_message.py` (GitHub login → Slack user ID). Find an ID with `slack_search_users` if needed.
