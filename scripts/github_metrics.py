"""Render profile cards from current public GitHub data."""

from collections import Counter
from html import escape
import json
import os
import re
from urllib.request import Request, urlopen

from decor import svg


QUERY = """
query Profile($login: String!, $prQuery: String!, $issueQuery: String!, $cursor: String) {
  user(login: $login) {
    login
    repositories(first: 100, after: $cursor, isFork: false, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        stargazerCount
        languages(first: 30, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions { totalCount }
      }
    }
  }
  pulls: search(type: ISSUE, query: $prQuery) { issueCount }
  issues: search(type: ISSUE, query: $issueQuery) { issueCount }
}
"""


def load_metrics(user):
    token = os.getenv("PROFILE_GITHUB_TOKEN")
    if not token:
        raise ValueError("GitHub metrics require the repository workflow token")
    endpoint = "https://api.github.com/graphql"
    variables = {
        "login": user, "prQuery": f"is:pr is:public author:{user}",
        "issueQuery": f"is:issue is:public author:{user}", "cursor": None,
    }
    repos = []
    first = None
    while True:
        request = Request(endpoint, json.dumps({"query": QUERY, "variables": variables}).encode(), {
            "Authorization": f"Bearer {token}", "Content-Type": "application/json",
            "User-Agent": f"{user}-profile",
        })
        with urlopen(request, timeout=22) as response:
            payload = json.load(response)
        if payload.get("errors"):
            raise ValueError("GitHub rejected the public metrics query")
        data = payload["data"]
        profile = data["user"]
        if profile["login"].casefold() != user.casefold():
            raise ValueError("GitHub returned a different user")
        first = first or data
        page = profile["repositories"]
        repos.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            break
        variables["cursor"] = page["pageInfo"]["endCursor"]

    if len(repos) != first["user"]["repositories"]["totalCount"]:
        raise ValueError("GitHub returned an incomplete repository list")
    activity = first["user"]["contributionsCollection"]["commitContributionsByRepository"]
    commits = [item["contributions"]["totalCount"] for item in activity if not item["repository"]["isPrivate"]]
    figures = (
        ("Stars earned", sum(repo["stargazerCount"] for repo in repos)),
        ("Commits in the past year", sum(commits)),
        ("Pull requests opened", first["pulls"]["issueCount"]),
        ("Issues opened", first["issues"]["issueCount"]),
        ("Repositories with commits", len(commits)),
        ("Public source repositories", len(repos)),
    )
    byte_counts = Counter()
    colors = {}
    for repo in repos:
        if repo["name"].casefold() == user.casefold():
            continue
        for entry in repo["languages"]["edges"]:
            lang = entry["node"]["name"]
            byte_counts[lang] += entry["size"]
            color = entry["node"]["color"] or ""
            colors[lang] = color if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else "#668579"
    total = sum(byte_counts.values())
    if not total:
        raise ValueError("GitHub returned no public language data")
    top = [(lang, amount / total, colors[lang]) for lang, amount in byte_counts.most_common(6)]
    return figures, top


def layout(width, height, background, border, title, ink):
    return (
        f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="12" fill="{background}" stroke="{border}"/>'
        f'<text x="22" y="32" fill="{ink}" font-size="19" font-weight="700">{title}</text>'
        f'<path d="M22 46H{width-22}" stroke="{border}"/>'
    )


def draw_metrics(user, palettes):
    figures, languages = load_metrics(user)
    for mode, background, ink, border in palettes:
        accent = "#65cb88" if mode == "dark" else "#287b48"
        rows = []
        for index, (label, amount) in enumerate(figures):
            y = 78 + index * 44
            rows.append(
                f'<rect x="23" y="{y-11}" width="9" height="9" rx="2" fill="{accent}"/>'
                f'<text x="45" y="{y}" fill="{ink}" font-size="16">{label}</text>'
                f'<text x="455" y="{y}" fill="{ink}" font-size="17" font-weight="700" '
                f'text-anchor="end">{amount:,}</text><path d="M22 {y+13}H458" stroke="{border}" opacity=".57"/>'
            )
        counts = "; ".join(f"{label}: {amount:,}" for label, amount in figures)
        content = layout(480, 367, background, border, "GitHub statistics", ink)
        svg(f"stats-{mode}", 480, 367,
            f'<title>GitHub statistics</title><desc>{escape(counts)}</desc>{content}{"".join(rows)}'
            f'<text x="22" y="348" fill="{accent}" font-size="11">PUBLIC GITHUB ACTIVITY</text>')

        content = layout(480, 166, background, border, "Most used languages", ink)
        x = 22
        bar = []
        legend = []
        for index, (name, portion, color) in enumerate(languages):
            width = round(436 * portion, 3)
            bar.append(f'<rect x="{x:g}" y="56" width="{width:g}" height="9" fill="{color}"/>')
            x += width
            col, row = index % 2, index // 2
            left, top = 22 + col * 226, 89 + row * 22
            legend.append(
                f'<circle cx="{left+4}" cy="{top-4}" r="4" fill="{color}"/>'
                f'<text x="{left+15}" y="{top}" fill="{ink}" font-size="12.5">{escape(name)}</text>'
                f'<text x="{left+200}" y="{top}" fill="{ink}" font-size="12.5" '
                f'text-anchor="end">{portion:.1%}</text>'
            )
        names = "; ".join(f"{name} {portion:.1%}" for name, portion, _ in languages)
        svg(f"languages-{mode}", 480, 166,
            f'<title>Most used languages</title><desc>{escape(names)}</desc>{content}'
            f'<rect x="22" y="56" width="436" height="9" fill="{border}"/>'
            f'{"".join(bar)}{"".join(legend)}<text x="22" y="152" fill="{accent}" font-size="10.5">'
            'CODE BY SIZE IN PUBLIC REPOSITORIES</text>')
    print("GitHub API metrics: " + ", ".join(f"{label} {amount:,}" for label, amount in figures))
