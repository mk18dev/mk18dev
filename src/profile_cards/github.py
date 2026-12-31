"""Small GitHub API client used by the scheduled card workflows."""
from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://api.github.com"
USERNAME = "mk18dev"


def _request(path: str, payload: dict | None = None) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mk18dev-profile-cards",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(payload).encode() if payload is not None else None
    if data:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(API + path, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def profile_data() -> dict:
    user = _request(f"/users/{USERNAME}")
    repos = _request(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=updated")
    public = [repo for repo in repos if not repo["private"] and not repo["fork"]]
    languages: dict[str, int] = {}
    repo_languages: dict[str, dict[str, int]] = {}
    for repo in public:
        per_repo = {
            name: int(size)
            for name, size in _request(
                f"/repos/{USERNAME}/{repo['name']}/languages"
            ).items()
        }
        if repo["name"] != USERNAME and per_repo:
            repo_languages[repo["name"]] = per_repo
        for name, size in per_repo.items():
            languages[name] = languages.get(name, 0) + size
    # Commit-author hours across the public repositories, in Tehran time,
    # feed the activity clock. Paginated so no repository is truncated.
    tehran = ZoneInfo("Asia/Tehran")
    commit_hours = [0] * 24
    for repo in public:
        page = 1
        while True:
            commits = _request(
                f"/repos/{USERNAME}/{repo['name']}/commits?per_page=100&page={page}"
            )
            if not commits:
                break
            for commit in commits:
                stamp = commit.get("commit", {}).get("author", {}).get("date")
                if not stamp:
                    continue
                moment = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                commit_hours[moment.astimezone(tehran).hour] += 1
            if len(commits) < 100:
                break
            page += 1
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    result = _request("/graphql", {"query": query, "variables": {"login": USERNAME}})
    calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return {
        "contributions": int(calendar["totalContributions"]),
        "public_repositories": int(user["public_repos"]),
        "stars": sum(int(repo["stargazers_count"]) for repo in public),
        "followers": int(user["followers"]),
        "languages": languages,
        "weeks": calendar["weeks"],
        "commit_hours": commit_hours,
        "repo_languages": repo_languages,
    }
