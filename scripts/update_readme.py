#!/usr/bin/env python3
"""Refresh the 'Recently updated' section of the profile README from the GitHub API."""
import json
import os
import re
import urllib.request

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "VivekSoni663")
README = os.environ.get("README_PATH", "README.md")
LIMIT = 5
START, END = "<!-- RECENT-REPOS:START -->", "<!-- RECENT-REPOS:END -->"


def fetch_repos(owner):
    url = f"https://api.github.com/users/{owner}/repos?sort=pushed&per_page=100"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)


def render(repos, owner):
    rows = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != owner.lower()]
    rows.sort(key=lambda r: r["pushed_at"], reverse=True)
    lines = ["| Repository | What it is | Last updated |", "|---|---|---|"]
    for r in rows[:LIMIT]:
        desc = (r.get("description") or "").replace("|", "\\|")
        lines.append(f"| [{r['name']}]({r['html_url']}) | {desc} | {r['pushed_at'][:10]} |")
    return "\n".join(lines)


def update(text, section):
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        raise SystemExit("Markers not found in README")
    return pattern.sub(f"{START}\n{section}\n{END}", text)


def main():
    with open(README, encoding="utf-8") as f:
        text = f.read()
    new = update(text, render(fetch_repos(OWNER), OWNER))
    if new != text:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new)
        print("README updated")
    else:
        print("No changes")


if __name__ == "__main__":
    main()
