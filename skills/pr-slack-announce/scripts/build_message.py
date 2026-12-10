#!/usr/bin/env python3
"""Build the CM CI-style "New PR" Slack message for a GitHub pull request.

Usage: build_message.py <pr-url | number | branch> [-R owner/repo]

Prints standard markdown (what the Slack MCP send/draft tools take) to stdout.
Mirrors the CM CI Block Kit layout as closely as markdown allows: header and
linked title, Author and Reviewers side by side on one line, branch line.
Needs an authenticated `gh`.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

# GitHub login -> Slack user ID
SLACK_IDS = {
    "jainakshay91": "U0B1ERYHA5Q",
    "hjedwardkim": "U07V88B04LE",
    "Saku2": "U090TRQEH32",
    "Lucasbjorklund31": "U073U65CEQG",
    "henrida": "U050LLLT602",
    "NRoos": "U0AK52SNRNK",
    "esewese": "U051ABC450Q",
    "d-a-n-k-a": "U0767242015",
    "pdung1989": "U0C772T2HKN",
    "HeikkiYlonenCM": "U0B610RKT5X",
    "duy0611": "U0CL7NPGHD2",
}
EMOJI = ":cmci:"


def is_bot(login: str) -> bool:
    return login.endswith("[bot]") or login in {"github-actions", "dependabot", "copilot"}


def mention(login: str, name: str | None = None) -> str:
    uid = SLACK_IDS.get(login)
    if uid:
        return f"<@{uid}>"
    return name or login  # unmapped: plain text, never a broken mention


def fetch(pr_ref: str, repo: str | None) -> dict:
    cmd = ["gh", "pr", "view", pr_ref, "--json",
           "number,title,url,author,reviewRequests,latestReviews,headRefName,baseRefName"]
    if repo:
        cmd += ["-R", repo]
    return json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)


def reviewers_of(pr: dict) -> list[str]:
    """Requested reviewers plus anyone who already reviewed (GitHub drops those
    from the request list), minus the author and bots."""
    author = pr["author"]["login"]
    out: list[str] = []
    for r in pr.get("reviewRequests", []):
        login = r.get("login")  # team requests have no login
        if login and login not in out and not is_bot(login):
            out.append(login)
    for r in pr.get("latestReviews", []):
        login = (r.get("author") or {}).get("login")
        if login and login != author and login not in out and not is_bot(login):
            out.append(login)
    return out


# Em spaces: unlike plain spaces they aren't collapsed, so Author and Reviewers
# sit visibly apart on one line (Slack drafts don't render markdown tables).
GAP = " " * 4


def markdown(pr: dict, repo: str, author: str, reviewers: list[str]) -> str:
    return "\n".join([
        f"{EMOJI} **New PR** in `{repo}`",
        f"**[{pr['title']}]({pr['url']})**",
        f"",
        f"**Author:** {author}{GAP}**Reviewers:** {', '.join(reviewers) or '_none_'}",
        f"",
        f"Branch: `{pr['headRefName']}` -> `{pr['baseRefName']}`",
    ])


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("pr")
    p.add_argument("-R", "--repo")
    a = p.parse_args()

    pr = fetch(a.pr, a.repo)
    repo = "/".join(pr["url"].split("/")[3:5])
    author = mention(pr["author"]["login"], pr["author"].get("name"))
    reviewers = [mention(r) for r in reviewers_of(pr)]
    print(markdown(pr, repo, author, reviewers))


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(e.stderr or str(e))
