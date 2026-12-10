"""Refresh public Codolio figures and the profile's cached GPRM widgets."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta, timezone
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USER = "jagapathi8877"
CODOLIO = f"https://codolio.com/profile/{USER}/problemSolving"
CODOLIO_API = f"https://api.codolio.com/profile?userKey={USER}"
GITHUB_CALENDAR = f"https://github.com/users/{USER}/contributions"
PLATFORMS = (
    ("leetcode", "LeetCode"),
    ("codechef", "CodeChef"),
    ("geeksforgeeks", "GeeksforGeeks"),
    ("hackerrank", "HackerRank"),
    ("codeforces", "Codeforces"),
    ("atcoder", "AtCoder"),
)
SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"
START, END = "<!-- codolio:start -->", "<!-- codolio:end -->"


def fetch(url, accept):
    request = Request(url, headers={
        "Accept": accept,
        "User-Agent": f"{USER}-github-profile",
        **({"Origin": "https://codolio.com"} if url == CODOLIO_API else {}),
    })
    with urlopen(request, timeout=20) as response:
        data = response.read(2_000_001)
    if not data or len(data) > 2_000_000:
        raise ValueError("Unexpected response size")
    return data


def value(number):
    return "—" if number is None else f"{number:,}"


def glass_metrics(rows, days, longest):
    solved = sum(row[1] or 0 for row in rows)
    contests = sum(row[2] or 0 for row in rows)
    metrics = ((solved, "Problems solved"), (contests, "Contests"),
               (days, "Active days"), (longest, "Longest streak · days"))
    colors = {
        "dark": ("#222222", "#101010", "#ffffff", "#aaaaaa", "#f7f7f7", "#d6d6d6"),
        "light": ("#ffffff", "#dbdbdb", "#ffffff", "#666666", "#242424", "#474747"),
    }
    for theme, (base, edge, shine, line, ink, faint) in colors.items():
        for mobile in (False, True):
            width, height, columns = (392, 180, 2) if mobile else (720, 104, 4)
            cell_width = (width - 20 - (columns - 1) * 8) / columns
            panels = []
            for i, (amount, label) in enumerate(metrics):
                x = 10 + (i % columns) * (cell_width + 8)
                y = 10 + 80 * (i // columns)
                panels.append(
                    f'<g transform="translate({x} {y})">'
                    f'<rect width="{cell_width}" height="76" rx="10" fill="url(#glass)" '
                    f'stroke="{line}" stroke-opacity=".43"/>'
                    f'<text x="13" y="35" fill="{ink}" font-size="29" font-weight="700" '
                    f'letter-spacing="-1">{amount:,}</text>'
                    f'<text x="14" y="57" fill="{faint}" font-size="12.5">{escape(label)}</text></g>'
                )
            svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                f'viewBox="0 0 {width} {height}" font-family="system-ui, sans-serif">'
                f'<title>Codolio problem-solving totals</title><defs>'
                f'<linearGradient id="surface" x2="1" y2="1" gradientUnits="objectBoundingBox">'
                f'<stop stop-color="{base}"/><stop offset="1" stop-color="{edge}"/></linearGradient>'
                f'<linearGradient id="glass" x2="0" y2="1" gradientUnits="objectBoundingBox">'
                f'<stop stop-color="{shine}" stop-opacity=".16"/><stop offset="1" '
                f'stop-color="{shine}" stop-opacity=".025"/></linearGradient>'
                f'<clipPath id="clip"><rect width="{width}" height="{height}" rx="15"/></clipPath>'
                f'<filter id="blur"><feGaussianBlur stdDeviation="13"/></filter></defs>'
                f'<g clip-path="url(#clip)"><rect width="{width}" height="{height}" fill="url(#surface)"/>'
                f'<path d="M-45 {height} L{width*.67} -24 H{width*.78} L134 {height+35}Z" fill="{shine}" '
                f'opacity=".21" filter="url(#blur)"/>{"".join(panels)}</g></svg>\n'
            )
            filename = f"practice-{'mobile-' if mobile else ''}{theme}.svg"
            save(ASSETS / filename, svg.encode())


def summarize(payload):
    data = payload["data"]
    if not payload["status"]["success"] or data["profileName"].casefold() != USER:
        raise ValueError("Codolio returned a different or unavailable profile")
    entries = data["platformProfiles"]["platformProfiles"]
    by_platform = {row["platform"]: row for row in entries}
    if set(by_platform) != {key for key, _ in PLATFORMS}:
        raise ValueError("The set of linked Codolio platforms changed")

    rows, calendar = [], Counter()
    for key, label in PLATFORMS:
        entry = by_platform[key]
        counts = entry.get("totalQuestionStats") or {}
        solved = counts.get("totalQuestionCounts")
        if key != "atcoder" and (type(solved) is not int or solved < 0):
            raise ValueError(f"Missing or invalid solved count for {label}")
        history = (entry.get("contestActivityStats") or {}).get("contestActivityList")
        user_stats = entry.get("userStats") or {}
        rating, peak = user_stats.get("currentRating"), user_stats.get("maxRating")
        rows.append((label, solved, None if history is None else len(history), rating, peak))
        activity = (entry.get("dailyActivityStatsResponse") or {}).get("submissionCalendar") or {}
        for timestamp, count in activity.items():
            day = datetime.fromtimestamp(int(timestamp), UTC).date()
            calendar[day] += count

    if not calendar:
        raise ValueError("Codolio activity calendar is empty")
    longest = latest = 0
    previous = None
    for day in sorted(day for day, count in calendar.items() if count > 0):
        latest = latest + 1 if previous and day - previous == timedelta(days=1) else 1
        longest = max(longest, latest)
        previous = day

    leetcode = by_platform["leetcode"]
    difficulty = leetcode["totalQuestionStats"]
    categories = [difficulty[f"{key}QuestionCounts"] for key in ("easy", "medium", "hard")]
    if sum(categories) != rows[0][1]:
        raise ValueError("LeetCode difficulty counts disagree with its total")
    badge = leetcode["userStats"].get("contestBadgeName")
    if badge and not re.fullmatch(r"[\w -]{1,40}", badge):
        raise ValueError("Unexpected LeetCode badge name")
    return rows, len(calendar), longest, latest, categories, badge


def update_codolio(payload, today):
    rows, days, longest, latest, categories, badge = summarize(payload)
    solved = sum(row[1] or 0 for row in rows)
    contests = sum(row[2] or 0 for row in rows)
    easy, medium, hard = categories
    leetcode = rows[0]
    alt = f"{solved:,} problems solved, {contests:,} contests, {days:,} active days, {longest:,}-day longest streak"
    lines = [
        START,
        '<a href="' + CODOLIO + '">',
        '<picture>',
        '  <source media="(max-width: 550px) and (prefers-color-scheme: dark)" srcset="assets/practice-mobile-dark.svg">',
        '  <source media="(max-width: 550px)" srcset="assets/practice-mobile-light.svg">',
        '  <source media="(prefers-color-scheme: dark)" srcset="assets/practice-dark.svg">',
        f'  <img src="assets/practice-light.svg" width="100%" alt="{alt}">',
        '</picture>',
        '</a>',
        "",
        "<details>",
        "<summary>LeetCode difficulty and streaks</summary>",
        "",
        f"**{leetcode[1]:,} solved** · {easy:,} easy · {medium:,} medium · {hard:,} hard",
        "",
        f"**LeetCode {badge}** · peak contest rating **{value(leetcode[4])}**"
        if badge else f"**LeetCode peak contest rating {value(leetcode[4])}**",
        "",
        f"Codolio's latest recorded cross-platform streak is **{latest:,} days**.",
        "",
        "</details>",
        "",
        "<details>",
        "<summary>Compare all six platforms</summary>",
        "",
        "| Platform | Solved | Contests | Rating | Peak |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    lines.extend(
        "| " + " | ".join([name, *(value(item) for item in numbers)]) + " |"
        for name, *numbers in rows
    )
    lines.extend([
        "",
        "Codolio adds solved counts across platforms and leaves the AtCoder solved count blank."
        if rows[-1][1] is None
        else "The solved total adds the counts reported by each platform.",
        "",
        "</details>",
        "",
        f"*Codolio snapshot captured {today.day} {today:%B %Y}.* [View the live Codolio profile]({CODOLIO})",
        END,
    ])
    path = ROOT / "README.md"
    before = path.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
    blocks = list(pattern.finditer(before))
    if len(blocks) != 1:
        raise ValueError("Expected one Codolio block in README.md")
    after = "\n".join(lines)
    comparable = lambda text: re.sub(r"Codolio snapshot captured [^.]*", "Codolio snapshot", text)
    glass_metrics(rows, days, longest)
    if comparable(blocks[0].group()) != comparable(after):
        save(path, pattern.sub(lambda _: after, before).encode())
    print(f"Codolio validated: {solved:,} solved, {contests} contests, {days} active days.")


def save(path, content):
    if path.exists() and path.read_bytes() == content:
        return
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(content)
    temporary.replace(path)


def widget_specs():
    themes = (
        ("dark", "2b2b2b", "111111", "eeeeee", "cfcfcf", "666666"),
        ("light", "ffffff", "dddddd", "242424", "464646", "888888"),
    )
    for mode, start, end, ink, muted, line in themes:
        background = f"135,{start},{end}"
        stats_params = {
            "username": USER, "bg_color": background, "title_color": ink,
            "text_color": muted, "icon_color": muted, "ring_color": line,
            "border_color": line, "disable_animations": "true",
        }
        streak_params = {
            "user": USER, "background": background, "border": line,
            "stroke": line, "ring": line, "fire": ink, "sideNums": ink,
            "currStreakNum": ink, "currStreakLabel": ink, "sideLabels": muted, "dates": muted,
        }
        endpoints = (
            ("stats", "https://github-readme-stats.shion.dev/api",
             {**stats_params, "include_all_commits": "false", "count_private": "false"}),
            ("languages", "https://github-readme-stats.shion.dev/api/top-langs/",
             {**stats_params, "layout": "compact", "langs_count": 6}),
            ("streak", "https://streak-stats.demolab.com/", streak_params),
        )
        for key, endpoint, params in endpoints:
            yield f"github-{key}-{mode}.svg", endpoint + "?" + urlencode(params)


def grayscale(color):
    raw = color.group()[1:]
    if len(raw) in (3, 4):
        raw = "".join(channel * 2 for channel in raw)
    red, green, blue = (int(raw[i:i + 2], 16) for i in (0, 2, 4))
    gray = round(red * .2126 + green * .7152 + blue * .0722)
    return f"#{gray:02x}{gray:02x}{gray:02x}{raw[6:]}"


def pull_widget(spec):
    filename, url = spec
    svg = fetch(url, "image/svg+xml")
    root = ElementTree.fromstring(svg)
    if root.tag != SVG_NAMESPACE + "svg":
        raise ValueError("Expected an SVG")
    required = {
        "stats": ("Total Stars", "Total PRs"),
        "streak": ("Current Streak", "Longest Streak"),
        "languages": ("Most Used Languages",),
    }[filename.split("-")[1]]
    display = " ".join(part.strip() for part in root.itertext())
    if any(label.casefold() not in display.casefold() for label in required):
        raise ValueError("Widget did not contain expected labels")
    for element in root.iter():
        if isinstance(element.tag, str) and element.tag.split("}")[-1].lower() in {"script", "foreignobject"}:
            raise ValueError("Unexpected executable content in a widget")
        for attr, content in element.attrib.items():
            local = attr.split("}")[-1].lower()
            if local.startswith("on") or (local in {"href", "src"} and not content.startswith("#")):
                raise ValueError("Unexpected external content in a widget")
    # GPRM's upstream language card uses canonical language colors.
    rendered = re.sub(r"#[0-9a-fA-F]{3,8}\b", lambda match:
                      grayscale(match) if len(match[0]) in (4, 5, 7, 9) else match[0], svg.decode())
    rendered = "\n".join(line.rstrip() for line in rendered.splitlines()).rstrip() + "\n"
    save(ASSETS / filename, rendered.encode())
    print(f"Widget validated: {filename}")


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}

    def handle_starttag(self, tag, attrs):
        cell = dict(attrs)
        if tag == "td" and {"data-date", "data-level"} <= cell.keys():
            self.cells[date.fromisoformat(cell["data-date"])] = int(cell["data-level"])


def contribution_weeks(html):
    parser = CalendarParser()
    parser.feed(html.decode())
    if not 300 <= len(parser.cells) <= 380 or not set(parser.cells.values()) <= set(range(5)):
        raise ValueError("Unrecognized GitHub contribution calendar")
    start = min(parser.cells)
    start -= timedelta(days=(start.weekday() + 1) % 7)
    weeks = [[] for _ in range((max(parser.cells) - start).days // 7 + 1)]
    for current, level in sorted(parser.cells.items()):
        weeks[(current - start).days // 7].append((current, level))
    return weeks


def make_still_calendar(weeks):
    themes = (
        ("dark", "#151515", ("#272727", "#505050", "#797979", "#adadad", "#dedede")),
        ("light", "#f5f5f5", ("#e9e9e9", "#c1c1c1", "#a1a1a1", "#707070", "#3a3a3a")),
    )
    for mode, background, palette in themes:
        cells = []
        for x, week in enumerate(weeks):
            for day, level in week:
                y = (day.weekday() + 1) % 7
                cells.append(
                    f'<rect x="{13*x+14}" y="{13*y+14}" width="10" height="10" rx="2" fill="{palette[level]}"/>'
                )
        width = len(weeks) * 13 + 25
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="116" viewBox="0 0 {width} 116">'
            f'<title>GitHub contributions, static calendar</title>'
            f'<rect width="{width}" height="116" rx="10" fill="{background}"/>{"".join(cells)}</svg>\n'
        )
        save(ASSETS / f"contributions-still-{mode}.svg", svg.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codolio-json", type=Path)
    parser.add_argument("--calendar-html", type=Path)
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--strict", action="store_true", help="Fail when an upstream source fails")
    args = parser.parse_args()
    failures = []
    today = args.date or datetime.now(timezone(timedelta(hours=5, minutes=30))).date()

    def run(label, operation):
        try:
            operation()
        except (OSError, KeyError, ValueError, TypeError, ElementTree.ParseError) as exc:
            failures.append(label)
            print(f"::warning::{label} retained its previous snapshot ({type(exc).__name__}: {exc})")

    run("Codolio", lambda: update_codolio(json.loads(
        args.codolio_json.read_bytes() if args.codolio_json else fetch(CODOLIO_API, "application/json")
    ), today))
    run("Static calendar", lambda: make_still_calendar(contribution_weeks(
        args.calendar_html.read_bytes() if args.calendar_html else fetch(GITHUB_CALENDAR, "text/html")
    )))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda spec: run(spec[0], lambda: pull_widget(spec)), widget_specs()))
    if failures and args.strict:
        raise SystemExit(f"Could not refresh: {', '.join(failures)}")


if __name__ == "__main__":
    main()
