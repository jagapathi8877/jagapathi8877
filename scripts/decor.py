"""Draw the static artwork used in the README."""

from html import escape
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT = "ui-monospace, SFMono-Regular, Consolas, monospace"


def svg(name, width, height, content, attrs=""):
    graphic = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="{FONT}" {attrs}>{content}</svg>\n'
    )
    (ASSETS / f"{name}.svg").write_text(graphic, encoding="utf-8", newline="\n")


def monogram():
    letters = [
        "011111 100001", "000011 110001", "000011 110001", "000011 101001",
        "000011 101001", "000011 100101", "110011 100101", "110011 100011",
        "011110 100001",
    ]
    dots = []
    for row, line in enumerate(letters):
        for column, value in enumerate(line):
            if value != "1":
                continue
            for dx in range(3):
                for dy in range(3):
                    x, y = 26 + column * 20 + dx * 5.5, 22 + row * 20 + dy * 5.5
                    opacity = .75 + ((row * 3 + column * 7 + dx + dy * 3) % 6) / 22
                    dots.append(f'<circle cx="{x:g}" cy="{y:g}" r="2.15" opacity="{opacity:.2f}"/>')
    frame = (
        '<path d="M42 11H14V37m244-26h28v26M14 182v25h28m244-25v25h-28" '
        'fill="none" stroke="#6e9b83" stroke-opacity=".62" stroke-width="2"/>'
        '<path d="M115 215h70" stroke="#cc9063" stroke-width="2" stroke-dasharray="2 6"/>'
    )
    grad = '<defs><linearGradient id="ink" x2="1" y2="1"><stop stop-color="#b6e6bf"/><stop offset=".46" stop-color="#3ab66b"/><stop offset="1" stop-color="#b87d56"/></linearGradient></defs>'
    svg("monogram", 300, 300, f'{grad}<g transform="translate(0 40)">{frame}<g fill="url(#ink)">{"".join(dots)}</g></g>')


def title():
    style = """<style>
    .line{fill:#238636}.fallback{display:none}
    @media(prefers-color-scheme:dark){.line{fill:#52dc79}}
    @keyframes reveal{0%{width:0}18.571%,24.9%{width:var(--line-width)}25%,100%{width:0}}
    .mask{width:0;animation:reveal 14s linear infinite}
    @media(prefers-reduced-motion:reduce){.type{display:none}.fallback{display:inline}}
    </style>"""
    phrases = (
        "Jagapathi Rama Rao Namala", "Computer science student",
        "AI agents and full-stack apps", "Data structures and algorithms",
    )
    masks, lines = [], []
    for i, phrase in enumerate(phrases):
        line_width = len(phrase) * 15.8 + 10
        masks.append(
            f'<clipPath id="type{i}"><rect class="mask" x="{280-line_width/2:.1f}" y="0" width="0" height="50" '
            f'style="--line-width:{line_width:.1f}px;animation-delay:{i*3.5:g}s;'
            f'animation-timing-function:steps({len(phrase)},end)"/></clipPath>'
        )
        lines.append(f'<text clip-path="url(#type{i})" x="280" y="34" text-anchor="middle">{phrase}</text>')
    svg("title", 560, 50, style + f'<defs>{"".join(masks)}</defs>'
        f'<g class="line type" font-size="26" font-weight="650">{"".join(lines)}</g>'
        f'<text class="line fallback" x="280" y="34" text-anchor="middle" font-size="26" font-weight="650">{phrases[0]}</text>')


def badges():
    for name, label, mark, color, width in [
        ("projects", "Projects", "⌘", "#22623c", 91),
        ("codolio", "Codolio", "▤", "#683c2b", 85),
        ("leetcode", "LeetCode", "⌁", "#56421f", 120),
        ("codechef", "CodeChef", "#", "#4b3b52", 111),
    ]:
        svg(f"badge-{name}", width, 28,
            f'<rect x=".5" y=".5" width="{width - 1}" height="27" rx="5" fill="{color}" stroke="#ffffff" stroke-opacity=".21"/>'
            f'<text x="11" y="19" font-size="13" font-weight="700" fill="#fff">{escape(mark)}</text>'
            f'<text x="28" y="18.6" font-size="12" font-weight="650" fill="#fff">{label}</text>')


def pixel_marks():
    terminal = ('<path d="M8 13h48v31H8z" fill="#203a2c" stroke="#63b47c" stroke-width="2"/>'
                '<path d="m15 21 6 5-6 5m10 0h9M23 51h18m-9-7v7" fill="none" stroke="#aadea8" stroke-width="2.5"/>'
                '<path d="M45 16h7v4h-7z" fill="#efb56b"/>')
    camera = ('<path d="M10 19h10l3-5h15l4 5h12v29H10z" fill="#342e24" stroke="#d89b5e" stroke-width="2"/>'
              '<path d="M26 25h12l5 5v9l-5 5H26l-5-5v-9z" fill="#304339" stroke="#8cce9c" stroke-width="2"/>'
              '<path d="M29 30h7v4h-7z" fill="#d5e8b3"/>')
    svg("pixel-terminal", 104, 85, f'<g transform="translate(2 1) scale(1.55)">{terminal}</g>', 'shape-rendering="crispEdges"')
    svg("pixel-camera", 99, 95, f'<g transform="translate(2 5) scale(1.5)">{camera}</g>', 'shape-rendering="crispEdges"')
    svg("pixel-metrics", 120, 133,
        '<path d="M17 19h86v92H17z" fill="#283a31" stroke="#70bb8e" stroke-width="2"/>'
        '<path d="M30 35h60M32 94h56" fill="none" stroke="#a5c6b4" stroke-width="2"/>'
        '<path d="M35 83V69h12v14z" fill="#e0ab75"/><path d="M54 83V53h12v30z" fill="#8dcfa1"/>'
        '<path d="M73 83V61h12v22z" fill="#8eabcf"/>')
    svg("pixel-languages", 130, 115,
        '<path d="M23 19h81v73H23z" fill="#302c40" stroke="#9e90c4" stroke-width="2"/>'
        '<path d="M33 30h61v49H33z" fill="#252d3b"/>'
        '<path d="m45 45-8 7 8 7m35-14 8 7-8 7m-13-19-9 24" fill="none" stroke="#b6d6cf" stroke-width="3"/>'
        '<path d="M53 97h21m-10-4v5" stroke="#d6ae72" stroke-width="3"/>')
    svg("pixel-projects", 140, 94,
        '<path d="M24 29h43l9 10h38v37H24z" fill="#393b2f" stroke="#c69c67" stroke-width="2"/>'
        '<path d="M24 49h93l-5 30H20z" fill="#304b3d" stroke="#80b894" stroke-width="2"/>'
        '<path d="M37 61h31m-31 7h20m35-4h10m-5-5v10" stroke="#ead198" stroke-width="2"/>')
    svg("divider", 900, 9,
        '<defs><linearGradient id="line"><stop stop-color="#64dca4"/><stop offset=".25" stop-color="#7aa5ff"/>'
        '<stop offset=".52" stop-color="#c28be0"/><stop offset=".77" stop-color="#efa065"/>'
        '<stop offset="1" stop-color="#a5e68c"/></linearGradient></defs>'
        '<rect y="3" width="900" height="3" rx="1.5" fill="url(#line)"/>')


def about(mobile):
    w, h = (480, 600) if mobile else (840, 430)
    left = 34 if mobile else 43
    lines = (
        ("I’m a computer science student", "building AI agents and full-stack", "apps.",
         "", "I’ve built a wedding-planning", "workflow and a voice-controlled",
         "camera tool.", "", "I practice data structures and", "algorithms on LeetCode and", "CodeChef.")
        if mobile else
        ("I’m a computer science student building", "AI agents and full-stack apps.",
         "", "I’ve built a wedding-planning workflow", "and a voice-controlled camera tool.",
         "", "I practice data structures and algorithms", "on LeetCode and CodeChef.")
    )
    body = "".join(
        f'<text x="{left}" y="{150 + i * (31 if mobile else 27)}" font-size="{20 if mobile else 19}" fill="#dbece0">'
        f'{escape(line)}</text>' for i, line in enumerate(lines)
    )
    placement = "translate(355 475) scale(.57)" if mobile else "translate(560 157) scale(1.43)"
    decor = (
        f'<g transform="{placement}" fill="none" stroke-linecap="square">'
        '<rect x="7" y="3" width="147" height="99" rx="8" fill="#162f25" stroke="#6aa584" stroke-width="2"/>'
        '<path d="M22 30h115M31 50l13 10-13 10m23 2h21m-23 39h56m-29-8v8" stroke="#76c99a" stroke-width="3"/>'
        '<path d="M31 14h44m36 38h18m-18 12h8m-8 12h13" stroke="#e6b67a" stroke-width="3"/>'
        '<circle cx="124" cy="15" r="3" fill="#97dfa6" stroke="none"/></g>'
    )
    motion = """<style>
    @keyframes orbit{to{stroke-dashoffset:-100}} .rim{animation:orbit 9s linear infinite}
    @keyframes green-drift{to{transform:translate(31%,18%);opacity:.78}}
    @keyframes gold-drift{to{transform:translate(-34%,-25%);opacity:.52}}
    .green{animation:green-drift 14s ease-in-out infinite alternate}
    .gold{animation:gold-drift 11s ease-in-out infinite alternate}
    @media(prefers-reduced-motion:reduce){.rim,.green,.gold{animation:none}}
    </style>"""
    defs = (
        '<defs><linearGradient id="ground" x2="1" y2="1"><stop stop-color="#192c24"/>'
        '<stop offset="1" stop-color="#0c1614"/></linearGradient>'
        '<radialGradient id="green"><stop stop-color="#318a62" stop-opacity=".46"/>'
        '<stop offset="1" stop-color="#318a62" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="gold"><stop stop-color="#b7863e" stop-opacity=".34"/>'
        '<stop offset="1" stop-color="#b7863e" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="edge"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="22"/></clipPath></defs>'
    )
    svg("about-mobile" if mobile else "about", w, h, motion + defs +
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="22" fill="url(#ground)" stroke="#67856e"/>'
        f'<g clip-path="url(#edge)"><ellipse class="green" cx="{w*.13}" cy="{h*.24}" rx="{w*.62}" ry="{h*.78}" fill="url(#green)"/>'
        f'<ellipse class="gold" cx="{w*.91}" cy="{h*.82}" rx="{w*.51}" ry="{h*.72}" fill="url(#gold)"/></g>'
        f'<rect class="rim" x="2" y="2" width="{w-4}" height="{h-4}" rx="22" pathLength="100" stroke-dasharray="8 92" '
        'fill="none" stroke="#eac286" stroke-width="2" stroke-linecap="round"/>'
        f'<text x="{left}" y="68" font-size="13" letter-spacing="2" font-weight="700" fill="#bde7c4">ABOUT ME</text>'
        f'<text x="{left}" y="111" font-size="{26 if mobile else 33}" font-weight="750" fill="#ecf4ec">Jagapathi Rama Rao Namala</text>'
        + body + decor)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    monogram()
    title()
    badges()
    pixel_marks()
    about(False)
    about(True)
