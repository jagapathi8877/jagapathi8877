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
    svg("monogram", 300, 220, f'{grad}{frame}<g fill="url(#ink)">{"".join(dots)}</g>')


def title():
    style = """<style>
    .name{fill:#238636}.sub{fill:#424e59}.cursor{fill:#238636}
    @media(prefers-color-scheme:dark){.name,.cursor{fill:#52dc79}.sub{fill:#c9d6d0}}
    @keyframes type{from{width:0}to{width:572px}}
    @keyframes blink{0%,45%{opacity:1}46%,100%{opacity:0}}
    .typed{animation:type 2s steps(27,end) both}.cursor{animation:blink 1.15s steps(1) 4}
    @media(prefers-reduced-motion:reduce){.typed,.cursor{animation:none}}
    </style>"""
    content = (
        '<defs><clipPath id="type"><rect class="typed" x="9" y="1" width="572" height="48"/></clipPath></defs>'
        '<text class="name" x="295" y="34" text-anchor="middle" opacity=".54" '
        'font-size="29" font-weight="750">Jagapathi Rama Rao Namala</text>'
        '<g clip-path="url(#type)"><text class="name" x="295" y="34" text-anchor="middle" '
        'font-size="29" font-weight="750">Jagapathi Rama Rao Namala</text></g>'
        '<text class="sub" x="295" y="65" text-anchor="middle" font-size="17">CS student · AI agents · Full-stack apps</text>'
        '<rect class="cursor" x="527" y="13" width="3" height="24" rx="1"/>'
    )
    svg("title", 590, 81, style + content)


def badges():
    for name, label, mark, color, width in [
        ("projects", "Projects", "⌘", "#22623c", 98),
        ("codolio", "Codolio", "▤", "#683c2b", 94),
        ("leetcode", "LeetCode", "⌁", "#56421f", 105),
        ("codechef", "CodeChef", "#", "#4b3b52", 104),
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
    svg("pixel-terminal", 64, 59, terminal, 'shape-rendering="crispEdges"')
    svg("pixel-camera", 64, 59, camera, 'shape-rendering="crispEdges"')
    svg("divider", 900, 4,
        '<defs><linearGradient id="line"><stop stop-color="#64dca4"/><stop offset=".25" stop-color="#7aa5ff"/>'
        '<stop offset=".52" stop-color="#c28be0"/><stop offset=".77" stop-color="#efa065"/>'
        '<stop offset="1" stop-color="#a5e68c"/></linearGradient></defs>'
        '<rect y="1" width="900" height="2" rx="1" fill="url(#line)"/>')


def about(mobile):
    w, h = (430, 248) if mobile else (860, 180)
    lines = (
        ("I’m a computer science student.", "I build AI agents and full-stack apps.",
         "My projects include a wedding-planning", "workflow and a voice-controlled camera",
         "tool. I practice DSA on LeetCode", "and CodeChef.")
        if mobile else
        ("I’m a computer science student building AI agents and full-stack apps.",
         "My projects include a wedding-planning workflow and a",
         "voice-controlled camera tool. I practice data structures",
         "and algorithms on LeetCode and CodeChef.")
    )
    body = "".join(
        f'<text x="24" y="{66 + i * (25 if mobile else 24)}" font-size="{15 if mobile else 16}" fill="#dbece0">'
        f'{escape(line)}</text>' for i, line in enumerate(lines)
    )
    decor = '' if mobile else (
        '<g transform="translate(673 34)" fill="none" stroke-linecap="square">'
        '<rect x="7" y="3" width="147" height="99" rx="8" fill="#162f25" stroke="#6aa584" stroke-width="2"/>'
        '<path d="M22 30h115M31 50l13 10-13 10m23 2h21m-23 39h56m-29-8v8" stroke="#76c99a" stroke-width="3"/>'
        '<path d="M31 14h44m36 38h18m-18 12h8m-8 12h13" stroke="#e6b67a" stroke-width="3"/>'
        '<circle cx="124" cy="15" r="3" fill="#97dfa6" stroke="none"/></g>'
    )
    svg("about-mobile" if mobile else "about", w, h,
        '<style>@keyframes trace{to{stroke-dashoffset:-120}}.trace{stroke-dasharray:35 85;animation:trace 6s linear 5}'
        '@media(prefers-reduced-motion:reduce){.trace{animation:none}}</style>'
        '<defs><linearGradient id="ground" x2="1" y2="1"><stop stop-color="#14271f"/>'
        '<stop offset="1" stop-color="#0d1816"/></linearGradient></defs>'
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="13" fill="url(#ground)" stroke="#477958"/>'
        f'<rect class="trace" x="2" y="2" width="{w-4}" height="{h-4}" rx="13" fill="none" stroke="#eac286" opacity=".78"/>'
        '<text x="24" y="35" font-size="13" letter-spacing="2" font-weight="700" fill="#9bdfa7">ABOUT</text>'
        + body + decor)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    monogram()
    title()
    badges()
    pixel_marks()
    about(False)
    about(True)
