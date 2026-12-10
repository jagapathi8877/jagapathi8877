"""Refresh the public data shown in the profile README."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from decor import ASSETS, svg


ROOT = ASSETS.parent
USER = "jagapathi8877"
CALENDAR = f"https://github.com/users/{USER}/contributions"
CODOLIO = f"https://api.codolio.com/profile?userKey={USER}"
PROFILE = f"https://codolio.com/profile/{USER}/problemSolving"
PALETTES = (
    ("light", "#f7faf8", "#293e34", "#d3e2d9"),
    ("dark", "#101a17", "#deebe2", "#375144"),
)
PROJECTS = (
    ("Deal-Pilot", "deal-pilot", ("Deal Pilot",), ("Telegram intake, venue matching", "and owner-approved wedding quotes."), "Python · LangGraph · Next.js", "#72bf8e"),
    ("Vision-Assistant", "vision-assistant", ("Vision Assistant",), ("A voice-controlled camera assistant", "for scenes, text, and currency."), "Python · FastAPI · Gemini", "#8eaee6"),
    ("FAKE_NEWS_DETECTION_ML", "fake-news", ("Fake News Detection", "using ML"), ("A calibrated article classifier with", "feature explanations and abstention."), "Python · scikit-learn", "#e4ad6b"),
    ("Harvest-APP", "grainly", ("Grainly",), ("An offline ledger for machine work,", "billing, and payment records."), "Kotlin · Compose · Room", "#b3a1e5"),
)
PLATFORMS = (
    ("leetcode", "LeetCode"), ("codechef", "CodeChef"), ("geeksforgeeks", "GeeksforGeeks"),
    ("hackerrank", "HackerRank"), ("codeforces", "Codeforces"), ("atcoder", "AtCoder"),
)


def get(url, accept):
    headers = {"Accept": accept, "User-Agent": f"{USER}-profile"}
    if url == CODOLIO:
        headers["Origin"] = "https://codolio.com"
    if url.startswith("https://api.github.com/") and (token := os.getenv("PROFILE_GITHUB_TOKEN")):
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=22) as response:
        data = response.read(2_000_001)
    if not data or len(data) > 2_000_000:
        raise ValueError("Unexpected response size")
    return data


def provider_svg(name, url, required=()):
    raw = get(url, "image/svg+xml").decode()
    root = ElementTree.fromstring(raw)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("Expected an SVG")
    text = " ".join(root.itertext()).casefold()
    if any(label.casefold() not in text for label in required):
        raise ValueError("The widget is missing its expected labels")
    for node in root.iter():
        if node.tag.split("}")[-1].lower() in {"foreignobject", "script"}:
            raise ValueError("Unexpected executable widget content")
        for attr, value in node.attrib.items():
            key = attr.split("}")[-1]
            if key.startswith("on") or (key == "href" and not (value.startswith("#") or value.startswith("data:image/"))):
                raise ValueError("Unexpected external widget content")
    cleaned = "\n".join(line.rstrip() for line in raw.splitlines()).rstrip() + "\n"
    (ASSETS / f"{name}.svg").write_text(cleaned, encoding="utf-8", newline="\n")


def task_widgets():
    endpoint = "https://github-readme-stats.shion.dev/api"
    for mode, bg, ink, line in PALETTES:
        common = {
            "username": USER, "bg_color": bg[1:], "title_color": ink[1:], "text_color": ink[1:],
            "border_color": line[1:], "icon_color": "4cab71", "ring_color": "4cab71",
            "disable_animations": "true",
        }
        yield f"stats-{mode}", lambda mode=mode, common=common: provider_svg(
            f"stats-{mode}", endpoint + "?" + urlencode({
                **common, "show_icons": "true", "hide_rank": "false",
                "include_all_commits": "false", "count_private": "false",
            }), ("Total Stars", "Total PRs"),
        )
        yield f"languages-{mode}", lambda mode=mode, common=common: provider_svg(
            f"languages-{mode}", endpoint + "/top-langs/?" + urlencode({
                **common, "layout": "compact", "langs_count": 6,
            }), ("Most Used Languages",),
        )


def task_icons():
    groups = {
        "web": "react,nextjs,ts,js,html,css",
        "backend": "fastapi,postgres,supabase,redis,docker",
        "core": "py,sklearn,kotlin,androidstudio",
        "tools": "git,github,githubactions,vscode",
    }
    for name, icons in groups.items():
        yield f"tech stack {name}", lambda name=name, icons=icons: provider_svg(
            f"stack-{name}", f"https://skillicons.dev/icons?i={icons}&theme=dark",
        )


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == "td" and {"data-date", "data-level"} <= cell.keys():
            self.days[date.fromisoformat(cell["data-date"])] = int(cell["data-level"])


def load_weeks():
    calendar = Calendar()
    calendar.feed(get(CALENDAR, "text/html").decode())
    if not 330 <= len(calendar.days) <= 375 or not set(calendar.days.values()) <= set(range(5)):
        raise ValueError("Could not read the public GitHub contribution calendar")
    first = min(calendar.days)
    origin = first - timedelta(days=(first.weekday() + 1) % 7)
    return [
        ((day - origin).days // 7, (day.weekday() + 1) % 7, day, level)
        for day, level in sorted(calendar.days.items())
    ]


def points(*pairs):
    return " ".join(f"{x:g},{y:g}" for x, y in pairs)


def rgb_tint(color, factor):
    values = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{min(255, round(v * factor)):02x}" for v in values)


def calendar_assets():
    rows = load_weeks()
    spectrum = ("#73bbde", "#5ebfa6", "#79c78a", "#bad181", "#e4c576", "#dfaa78", "#d88a9b", "#ba99d9")
    for mode, background, ink, line in PALETTES:
        blocks, squares = [], []
        levels = ("#24352d", "#205236", "#297a49", "#3caa62", "#67d989") if mode == "dark" else (
            "#e7efe9", "#b5debe", "#77c88e", "#49ab6c", "#297649")
        for week, weekday, day, level in sorted(rows, key=lambda row: (row[1], row[0])):
            x, y = 103 + week * 12 - weekday * 10, 65 + week * 1.8 + weekday * 8
            top = y - (level * 7 + 3)
            color = spectrum[min(7, week // 7)] if level else levels[0]
            if mode == "light" and level:
                color = rgb_tint(color, .91 + level * .062)
            a, b, c, d = (x, top), (x + 9, top + 1.5), (x + 1, top + 7.5), (x - 8, top + 6)
            blocks.extend((
                f'<polygon points="{points(d, c, (c[0], y + 7.5), (d[0], y + 6))}" fill="{rgb_tint(color, .65)}"/>',
                f'<polygon points="{points(b, c, (c[0], y + 7.5), (b[0], y + 1.5))}" fill="{rgb_tint(color, .48)}"/>',
                f'<polygon points="{points(a, b, c, d)}" fill="{color}"/>',
            ))
            squares.append(
                f'<rect x="{week * 13 + 10}" y="{weekday * 13 + 10}" width="10" height="10" rx="2" fill="{levels[level]}"/>'
            )
        svg(f"calendar-{mode}", 774, 250,
            f'<rect x=".5" y=".5" width="773" height="249" rx="14" fill="{background}" stroke="{line}"/>'
            f'{"".join(blocks)}<text x="19" y="26" font-size="13" font-weight="700" fill="{ink}">PUBLIC CONTRIBUTIONS</text>'
            f'<text x="19" y="234" font-size="11" fill="{ink}">{min(r[2] for r in rows):%b %Y} – {max(r[2] for r in rows):%b %Y}</text>'
            f'<text x="755" y="234" text-anchor="end" font-size="11" fill="{ink}">Block height shows activity</text>')
        width = (max(r[0] for r in rows) + 1) * 13 + 17
        svg(f"snake-still-{mode}", width, 111,
            '<title>GitHub contributions, static calendar</title>'
            f'<rect width="{width}" height="111" rx="9" fill="{background}"/>{"".join(squares)}')


def project_cards(project):
    repo, filename, name_lines, caption, stack, accent = project
    data = json.loads(get(f"https://api.github.com/repos/{USER}/{repo}", "application/vnd.github+json"))
    if data["full_name"].casefold() != f"{USER}/{repo}".casefold():
        raise ValueError("Project metadata came from a different repository")
    stars, forks = int(data["stargazers_count"]), int(data["forks_count"])
    for mode, bg, ink, line in PALETTES:
        title = "".join(
            f'<text x="20" y="{49 + i * 26}" font-size="23" font-weight="750" fill="{ink}">{escape(part)}</text>'
            for i, part in enumerate(name_lines)
        )
        desc = "".join(
            f'<text x="20" y="{101 + i * 18}" font-size="14" fill="{ink}" opacity=".88">{escape(part)}</text>'
            for i, part in enumerate(caption)
        )
        svg(f"{filename}-{mode}", 410, 170,
            f'<rect x=".5" y=".5" width="409" height="169" rx="12" fill="{bg}" stroke="{line}"/>'
            f'<rect x="20" y="17" width="28" height="3" rx="1.5" fill="{accent}"/>'
            f'<path d="M378 18h11v11m0-11-13 13" fill="none" stroke="{ink}" stroke-width="1.7"/>'
            f'{title}{desc}<path d="M20 134h370" stroke="{line}"/>'
            f'<text x="20" y="153" font-size="11" fill="{ink}">{escape(stack)}</text>'
            f'<text x="389" y="153" text-anchor="end" font-size="11" fill="{ink}">★ {stars} · Forks {forks}</text>')


def fmt(value):
    return "—" if value is None else f"{value:,}"


def codolio_stats():
    raw = json.loads(get(CODOLIO, "application/json"))
    profile = raw["data"]
    if not raw["status"]["success"] or profile["profileName"].casefold() != USER:
        raise ValueError("Codolio returned a different profile")
    platforms = {p["platform"]: p for p in profile["platformProfiles"]["platformProfiles"]}
    calendar = Counter()
    rows = []
    for key, name in PLATFORMS:
        info = platforms[key]
        stats = info.get("totalQuestionStats") or {}
        solved = stats.get("totalQuestionCounts")
        if key != "atcoder" and not isinstance(solved, int):
            raise ValueError(f"Missing solved count for {name}")
        contests = (info.get("contestActivityStats") or {}).get("contestActivityList")
        record = info.get("userStats") or {}
        rows.append((name, solved, None if contests is None else len(contests),
                     record.get("currentRating"), record.get("maxRating")))
        submissions = (info.get("dailyActivityStatsResponse") or {}).get("submissionCalendar") or {}
        for day, count in submissions.items():
            calendar[datetime.fromtimestamp(int(day), UTC).date()] += count
    if not calendar:
        raise ValueError("Codolio returned an empty activity calendar")
    last, streak, longest = None, 0, 0
    for day in sorted(day for day, count in calendar.items() if count > 0):
        streak = streak + 1 if last and day - last == timedelta(days=1) else 1
        longest = max(streak, longest)
        last = day
    solved = sum(row[1] or 0 for row in rows)
    contests = sum(row[2] or 0 for row in rows)
    leetcode = platforms["leetcode"]["totalQuestionStats"]
    counts = [leetcode[f"{level}QuestionCounts"] for level in ("easy", "medium", "hard")]
    if sum(counts) != rows[0][1]:
        raise ValueError("LeetCode total differs from its difficulty breakdown")
    day = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    table = ["| " + " | ".join([name, *(fmt(n) for n in data)]) + " |" for name, *data in rows]
    block = "\n".join([
        "<!-- codolio:begin -->", '<div align="center">', "",
        f"**{solved:,} problems solved · {contests:,} contests · {len(calendar):,} active days · {longest}-day longest streak**",
        "", f"[View my Codolio profile]({PROFILE})", "", "</div>", "",
        "<details>", "<summary>Problem-solving breakdown</summary>", "",
        f"LeetCode · {counts[0]:,} easy, {counts[1]:,} medium, {counts[2]:,} hard.", "",
        "| Platform | Solved | Contests | Rating | Peak |", "| --- | ---: | ---: | ---: | ---: |", *table,
        "", f"*Snapshot from {day.day} {day:%B %Y}.*", "", "</details>", "<!-- codolio:end -->",
    ])
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    updated, changes = re.subn(r"<!-- codolio:begin -->.*?<!-- codolio:end -->", lambda _: block, original, flags=re.S)
    if changes != 1:
        raise ValueError("Expected one Codolio block")
    normalize = lambda content: re.sub(r"Snapshot from [^.]*\.", "Snapshot.", content)
    if normalize(original) != normalize(updated):
        readme.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Codolio: {solved:,} solved, {contests} contests, {len(calendar)} active days.")


def run(job):
    label, generate = job
    try:
        generate()
        print(f"Updated {label}.")
        return True
    except (OSError, ValueError, KeyError, TypeError, ElementTree.ParseError) as error:
        print(f"::warning::{label} kept its previous asset ({error}).")
        return False


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    jobs = [
        ("contribution calendars", calendar_assets),
        ("Codolio statistics", codolio_stats),
        *((project[0], lambda project=project: project_cards(project)) for project in PROJECTS),
        *task_widgets(),
    ]
    if "--icons" in os.sys.argv:
        jobs.extend(task_icons())
    with ThreadPoolExecutor(max_workers=6) as pool:
        success = list(pool.map(run, jobs))
    if "--strict" in os.sys.argv and not all(success):
        raise SystemExit("At least one source failed validation")
