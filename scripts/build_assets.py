"""
build_assets.py - generates the static images for the GitHub profile README.

Everything you might want to edit (your name, tagline, projects, tools) is in the
SETTINGS section below. Edit it, then run:

    python scripts/build_assets.py

and commit the files it writes into assets/. No packages needed - standard Python only.

(The "About me" text is NOT in here - that's plain text in README.md, edit it there.)

Why images instead of third-party widgets? Hosted widget services (stats cards,
typing banners) regularly go down or hit rate limits, which leaves broken images
on your profile. These are plain SVG files stored in your own repo, so they can't break.
"""

import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# =============================================================================
# SETTINGS - edit these
# =============================================================================
NAME = "Aashutosh Tandon"
TAGLINE = "Computer Science @ Heriot-Watt University Dubai  ·  data & software"
TYPING_TEXT = "Building data pipelines in Python and learning Java the proper way"

# One entry per featured project. Each becomes a full-width row image in assets/projects/.
# Keep descriptions to about 2 lines - the script warns you if one is too long.
PROJECTS = [
    {
        "file": "market-data-platform",
        "name": "Market Data Platform",
        "status": "IN PROGRESS",
        "headline": "Raw API to model-ready data",
        "subtitle": "Independent project · Python",
        "description": "Automated ingestion from a public REST API (30 years of daily data, "
                       "paginated past the row cap), cleaning and features. Modelling next.",
        "tags": ["Python", "pandas", "REST APIs", "scikit-learn"],
    },
    {
        "file": "stock-dashboard",
        "name": "Stock Analysis Dashboard",
        "status": "COURSE + EXTENSION",
        "headline": "Prices that update themselves",
        "subtitle": "IBM Data Science certificate · extended",
        "description": "Pulled share prices and scraped revenue data, then went beyond the "
                       "course brief with a live-updating Plotly Dash dashboard.",
        "tags": ["Python", "yfinance", "BeautifulSoup", "Plotly Dash"],
    },
    {
        "file": "rwa-management-system",
        "name": "RWA Management System",
        "status": "PROJECT",
        "headline": "Every complaint, tracked",
        "subtitle": "For resident welfare associations",
        "description": "A system for resident welfare associations to log and track tenant "
                       "complaints, with records stored in a MySQL database.",
        "tags": ["Python", "MySQL", "SQL"],
    },
    # Add a project only once it actually exists, e.g.:
    # {
    #     "file": "grid-robot-sim",
    #     "name": "Grid-World Robot Simulator",
    #     "status": "JAVA",
    #     "headline": "Three robots, one maze",
    #     "subtitle": "Java · object-oriented design",
    #     "description": "Random walker vs wall follower vs BFS planner on maps loaded "
    #                    "from text files, compared over thousands of seeded runs.",
    #     "tags": ["Java", "OOP", "BFS", "JUnit"],
    # },
]

# Only list tools you can talk about confidently in an interview.
# Shown as a little code file; the group names become the keys (e.g. "DATA & ML" -> data_ml).
TOOLS = {
    "LANGUAGES": ["Python", "Java", "SQL", "C++"],
    "DATA & ML": ["pandas", "NumPy", "scikit-learn", "Matplotlib", "Plotly Dash", "Jupyter"],
    "DATABASES & TOOLS": ["MySQL", "SQLite", "Git", "GitHub", "REST APIs"],
}

# =============================================================================
# Colours and fonts (change the accent to restyle everything at once)
# =============================================================================
BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TEXT = "#e6edf3"
SOFT = "#c9d1d9"
MUTED = "#8b949e"
ACCENT = "#f5a524"
ACCENT_2 = "#f97316"
CODE_VALUE = "#a5d6ff"     # light blue, like strings in GitHub's dark code theme
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"


def wrap(text, max_chars):
    """Split text into lines of at most max_chars characters, breaking at spaces."""
    lines, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > max_chars and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        lines.append(line)
    return lines


def save(name, svg):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


# =============================================================================
# Header banner
# =============================================================================
def header():
    w, h = 900, 190
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#101a2e"/><stop offset="1" stop-color="#1d1426"/>
    </linearGradient>
    <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT_2}"/>
    </linearGradient>
    <clipPath id="round"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#round)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <path d="M0 150 C 150 120 300 175 450 150 S 750 120 900 145 V190 H0 Z" fill="url(#wave)" opacity="0.18">
      <animate attributeName="d" dur="9s" repeatCount="indefinite"
        values="M0 150 C 150 120 300 175 450 150 S 750 120 900 145 V190 H0 Z;
                M0 145 C 150 170 300 125 450 148 S 750 170 900 150 V190 H0 Z;
                M0 150 C 150 120 300 175 450 150 S 750 120 900 145 V190 H0 Z"/>
    </path>
    <path d="M0 165 C 200 150 350 185 520 165 S 780 150 900 168 V190 H0 Z" fill="url(#wave)" opacity="0.35"/>
  </g>
  <text x="{w/2}" y="86" text-anchor="middle" font-family="{SANS}" font-size="40" font-weight="700" fill="{TEXT}">{escape(NAME)}</text>
  <text x="{w/2}" y="118" text-anchor="middle" font-family="{SANS}" font-size="16" fill="{SOFT}">{escape(TAGLINE)}</text>
</svg>
"""


# =============================================================================
# Typing line (types itself out once, then the cursor keeps blinking)
# =============================================================================
def typing():
    w, h, size = 900, 44, 18
    char_w = size * 0.6
    start_x = (w - len(TYPING_TEXT) * char_w) / 2
    widths = [round(i * char_w, 1) for i in range(len(TYPING_TEXT) + 1)]
    widths[-1] = w  # make sure the whole line shows at the end, whatever the real font width
    values = ";".join(str(x) for x in widths)
    caret = ";".join(str(round(start_x + min(x, len(TYPING_TEXT) * char_w), 1)) for x in widths)
    dur = round(len(TYPING_TEXT) * 0.06, 2)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <clipPath id="reveal">
    <rect x="{start_x:.1f}" y="0" width="0" height="{h}">
      <animate attributeName="width" values="{values}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
    </rect>
  </clipPath>
  <text x="{start_x:.1f}" y="28" font-family="{MONO}" font-size="{size}" fill="{ACCENT}" clip-path="url(#reveal)">{escape(TYPING_TEXT)}</text>
  <rect x="{start_x:.1f}" y="12" width="2" height="20" fill="{ACCENT}">
    <animate attributeName="x" values="{caret}" dur="{dur}s" calcMode="discrete" fill="freeze"/>
    <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/>
  </rect>
</svg>
"""


# =============================================================================
# Featured work: one full-width row per project, numbered like an index
#
#  ┌──────┬─────────────────────────────────────────────┬────────────┐
#  │  01  │ Name                     subtitle            │ STACK      │
#  │ STATUS│ → headline                                  │ ▸ Python   │
#  │      │ description, up to 3 lines                   │ ▸ pandas   │
#  └──────┴─────────────────────────────────────────────┴────────────┘
# =============================================================================
def project_row(project, number):
    w, h = 900, 176
    mid_x, right_x = 150, 712
    parts = [
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="12"/></clipPath>'
        f'<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACCENT}"/>'
        f'<stop offset="1" stop-color="{ACCENT_2}"/></linearGradient></defs>',
        f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{PANEL}"/>'
        f'<rect width="5" height="{h}" fill="url(#s)"/></g>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{BORDER}"/>',
        # Left column: big outlined number + status underneath
        f'<text x="{(5 + mid_x) / 2:.0f}" y="88" text-anchor="middle" font-family="{SANS}" font-size="52" '
        f'font-weight="800" fill="none" stroke="{ACCENT}" stroke-width="1.4">{number:02d}</text>',
    ]
    for i, word_line in enumerate(wrap(project["status"], 12)[:2]):
        parts.append(f'<text x="{(5 + mid_x) / 2:.0f}" y="{118 + i * 14}" text-anchor="middle" font-family="{MONO}" '
                     f'font-size="10" letter-spacing="1" fill="{MUTED}">{escape(word_line)}</text>')
    parts += [
        f'<line x1="{mid_x}" y1="24" x2="{mid_x}" y2="{h - 24}" stroke="{BORDER}"/>',
        f'<line x1="{right_x}" y1="24" x2="{right_x}" y2="{h - 24}" stroke="{BORDER}"/>',
        # Middle column: what it is
        f'<text x="{mid_x + 26}" y="48" font-family="{SANS}" font-size="20" font-weight="700" fill="{TEXT}">'
        f'{escape(project["name"])}</text>',
        f'<text x="{mid_x + 26}" y="70" font-family="{SANS}" font-size="12" fill="{MUTED}">{escape(project["subtitle"])}</text>',
        f'<text x="{mid_x + 26}" y="100" font-family="{SANS}" font-size="16" font-weight="600" fill="{ACCENT}">'
        f'→ {escape(project["headline"])}</text>',
    ]
    lines = wrap(project["description"], 70)
    if len(lines) > 3:
        print(f"  WARNING: '{project['name']}' description is too long and will be cut off - shorten it")
    for i, line in enumerate(lines[:3]):
        parts.append(f'<text x="{mid_x + 26}" y="{126 + i * 17}" font-family="{MONO}" font-size="12" '
                     f'fill="{SOFT}">{escape(line)}</text>')
    # Right column: the stack, as a list
    parts.append(f'<text x="{right_x + 24}" y="48" font-family="{SANS}" font-size="11" font-weight="700" '
                 f'letter-spacing="1.5" fill="{MUTED}">STACK</text>')
    if len(project["tags"]) > 5:
        print(f"  WARNING: '{project['name']}' has more than 5 tags - only the first 5 fit")
    for i, tag in enumerate(project["tags"][:5]):
        parts.append(f'<text x="{right_x + 24}" y="{74 + i * 21}" font-family="{MONO}" font-size="12" fill="{SOFT}">'
                     f'<tspan fill="{ACCENT}">▸</tspan> {escape(tag)}</text>')

    body = "\n  ".join(parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n  {body}\n</svg>\n'


# =============================================================================
# Tools: drawn as a small code file in an editor window
# =============================================================================
def tools():
    w, size, line_h = 900, 13, 26
    char_w = size * 0.6
    code_x = 70
    max_chars = int((w - code_x - 30) / char_w)

    keys = {group: re.sub(r"[^a-z]+", "_", group.lower()).strip("_") for group in TOOLS}
    pad = max(len(k) for k in keys.values()) + 2   # line the lists up in one column

    # Each code line is a list of (text, colour) pieces
    lines = [[("# what I build with", MUTED)]]
    for group, names in TOOLS.items():
        line = [(keys[group], ACCENT), (":".ljust(pad - len(keys[group])), MUTED), ("[", MUTED)]
        length = pad + 1
        for i, name in enumerate(names):
            piece = name + (", " if i < len(names) - 1 else "")
            if length + len(piece) + 1 > max_chars:        # too long: carry on, indented, on the next line
                lines.append(line)
                line, length = [(" " * (pad + 1), MUTED)], pad + 1
            line.append((name, CODE_VALUE))
            if i < len(names) - 1:
                line.append((", ", MUTED))
            length += len(piece)
        line.append(("]", MUTED))
        lines.append(line)

    top = 64
    last_y = top + len(lines) * line_h          # the empty last line with the blinking cursor
    h = last_y + 24
    parts = [
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>',
        f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{PANEL}"/>'
        f'<rect width="{w}" height="36" fill="{BG}"/></g>',
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="none" stroke="{BORDER}"/>',
        f'<line x1="0" y1="36" x2="{w}" y2="36" stroke="{BORDER}"/>',
        '<circle cx="22" cy="18" r="5.5" fill="#ff5f57"/><circle cx="40" cy="18" r="5.5" fill="#febc2e"/>'
        '<circle cx="58" cy="18" r="5.5" fill="#28c840"/>',
        f'<text x="{w / 2}" y="22" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">toolkit.yml</text>',
    ]
    for n, line in enumerate(lines + [[]]):
        y = top + n * line_h
        parts.append(f'<text x="{code_x - 22}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{size}" '
                     f'fill="{MUTED}" opacity="0.5">{n + 1}</text>')
        if line:
            spans = "".join(f'<tspan fill="{colour}">{escape(text)}</tspan>' for text, colour in line)
            parts.append(f'<text x="{code_x}" y="{y}" font-family="{MONO}" font-size="{size}" '
                         f'xml:space="preserve">{spans}</text>')
    parts.append(f'<rect x="{code_x}" y="{last_y - 12}" width="8" height="15" fill="{ACCENT}">'
                 f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    body = "\n  ".join(parts)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n  {body}\n</svg>\n'


# =============================================================================
# Footer
# =============================================================================
def footer():
    w, h = 900, 80
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{ACCENT_2}"/><stop offset="1" stop-color="{ACCENT}"/>
    </linearGradient>
    <clipPath id="round"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#round)">
    <path d="M0 30 C 200 0 350 55 520 28 S 780 5 900 30 V80 H0 Z" fill="url(#wave)" opacity="0.25">
      <animate attributeName="d" dur="10s" repeatCount="indefinite"
        values="M0 30 C 200 0 350 55 520 28 S 780 5 900 30 V80 H0 Z;
                M0 25 C 200 50 350 5 520 32 S 780 50 900 25 V80 H0 Z;
                M0 30 C 200 0 350 55 520 28 S 780 5 900 30 V80 H0 Z"/>
    </path>
    <path d="M0 50 C 250 35 400 70 600 48 S 820 38 900 52 V80 H0 Z" fill="url(#wave)" opacity="0.5"/>
  </g>
</svg>
"""


if __name__ == "__main__":
    save("header.svg", header())
    save("typing.svg", typing())
    for number, project in enumerate(PROJECTS, start=1):
        save(f"projects/{project['file']}.svg", project_row(project, number))
    save("tools.svg", tools())
    save("footer.svg", footer())
