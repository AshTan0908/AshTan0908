"""
build_activity_card.py - draws assets/activity.svg from your real GitHub activity.

It asks GitHub's GraphQL API for your contribution calendar (last 12 months) and the
languages in your public, non-fork repos, works out a few numbers, and draws them as an
SVG card. The GitHub Action in .github/workflows/activity.yml runs it once a day, so
the card stays current without you touching it.

Run it yourself (optional):
    set GITHUB_TOKEN=<a personal access token>      (Windows)   or   export GITHUB_TOKEN=...
    python scripts/build_activity_card.py
Preview the design with made-up numbers, no token needed:
    python scripts/build_activity_card.py --demo

Standard Python only - no packages to install.
"""

import json
import os
import random
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "activity.svg"

LOGIN = os.environ.get("GH_LOGIN", "AshTan0908")
# Languages that are usually generated files rather than code you wrote
# (e.g. exported HTML charts). Add or remove names as you like.
EXCLUDE_LANGUAGES = {"HTML", "CSS"}
TOP_LANGUAGES = 5

# Same palette as build_assets.py
PANEL, BORDER, TEXT, SOFT, MUTED = "#161b22", "#30363d", "#e6edf3", "#c9d1d9", "#8b949e"
ACCENT = "#f5a524"
LEVELS = ["#21262d", "#4a3410", "#8a5a10", "#c98112", "#f5a524"]   # 0 contributions -> busiest
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


# =============================================================================
# 1. Get the data
# =============================================================================
def fetch(login, token):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(f"GitHub API error: {payload['errors']}")
    user = payload["data"]["user"]

    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [(date.fromisoformat(d["date"]), d["contributionCount"])
            for week in calendar["weeks"] for d in week["contributionDays"]]

    language_bytes, language_colours = defaultdict(int), {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            language_bytes[name] += edge["size"]
            language_colours[name] = edge["node"]["color"] or MUTED
    return days, language_bytes, language_colours


def demo_data():
    """Made-up numbers so you can preview the design without a token."""
    rng = random.Random(7)
    today = date.today()
    start = today - timedelta(days=364 + (today.weekday() + 1) % 7)
    days = []
    for i in range((today - start).days + 1):
        d = start + timedelta(days=i)
        busy = d > today - timedelta(days=110)
        days.append((d, rng.choice([0, 0, 1, 2, 3, 5, 8]) if busy and rng.random() < 0.7 else 0))
    language_bytes = {"Python": 410_000, "Jupyter Notebook": 260_000, "Java": 90_000, "C++": 30_000, "SQL": 12_000}
    colours = {"Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "Java": "#b07219", "C++": "#f34b7d", "SQL": "#e38c00"}
    return days, language_bytes, colours


# =============================================================================
# 2. Work out the numbers
# =============================================================================
def summarise(days):
    total = sum(count for _, count in days)
    active = sum(1 for _, count in days if count > 0)

    longest = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        longest = max(longest, run)

    # Current streak: count back from today. A quiet *today* doesn't break it yet.
    current = 0
    history = sorted(days)
    if history and history[-1][1] == 0:
        history = history[:-1]
    for _, count in reversed(history):
        if count == 0:
            break
        current += 1
    return total, active, current, longest


def top_languages(language_bytes, language_colours):
    kept = {k: v for k, v in language_bytes.items() if k not in EXCLUDE_LANGUAGES}
    total = sum(kept.values()) or 1
    ranked = sorted(kept.items(), key=lambda item: item[1], reverse=True)
    top = [(name, size / total, language_colours.get(name, MUTED)) for name, size in ranked[:TOP_LANGUAGES]]
    other = 1 - sum(share for _, share, _ in top)
    if other > 0.005:
        top.append(("Other", other, BORDER))
    return top


# =============================================================================
# 3. Draw the card
# =============================================================================
def draw(days, languages, total, active, current, longest):
    w = 900
    parts = []

    updated = datetime.now(timezone.utc).strftime("%d %b %Y")
    parts.append(f'<text x="28" y="38" font-family="{SANS}" font-size="11" font-weight="700" letter-spacing="1.5" '
                 f'fill="{MUTED}">CONTRIBUTIONS · LAST 12 MONTHS</text>')
    parts.append(f'<text x="{w - 28}" y="38" text-anchor="end" font-family="{MONO}" font-size="11" '
                 f'fill="{MUTED}">@{escape(LOGIN)} · updated {updated}</text>')

    stats = [(f"{total:,}", "contributions"), (str(active), "active days"),
             (f"{current} day{'s' if current != 1 else ''}", "current streak"),
             (f"{longest} day{'s' if longest != 1 else ''}", "longest streak")]
    col = (w - 56) / len(stats)
    for i, (value, label) in enumerate(stats):
        cx = 28 + col * i + col / 2
        parts.append(f'<text x="{cx:.1f}" y="86" text-anchor="middle" font-family="{SANS}" font-size="30" '
                     f'font-weight="700" fill="{ACCENT if i == 0 else TEXT}">{escape(value)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="106" text-anchor="middle" font-family="{SANS}" font-size="12" '
                     f'fill="{MUTED}">{escape(label)}</text>')

    # Languages: one stacked bar plus a legend underneath
    parts.append(f'<text x="28" y="146" font-family="{SANS}" font-size="11" font-weight="700" letter-spacing="1.5" '
                 f'fill="{MUTED}">TOP LANGUAGES (PUBLIC REPOS)</text>')
    bar_x, bar_w = 28, w - 56
    parts.append(f'<clipPath id="bar"><rect x="{bar_x}" y="156" width="{bar_w}" height="8" rx="4"/></clipPath>')
    x = bar_x
    segments = []
    for name, share, colour in languages:
        seg_w = bar_w * share
        segments.append(f'<rect x="{x:.1f}" y="156" width="{seg_w + 0.5:.1f}" height="8" fill="{colour}"/>')
        x += seg_w
    parts.append(f'<g clip-path="url(#bar)">{"".join(segments)}</g>')
    x = bar_x
    for name, share, colour in languages:
        label = f"{name} {share:.1%}"
        parts.append(f'<circle cx="{x + 4}" cy="183" r="4" fill="{colour}"/>'
                     f'<text x="{x + 13}" y="187" font-family="{MONO}" font-size="11" fill="{SOFT}">{escape(label)}</text>')
        x += 13 + len(label) * 6.6 + 18

    # Contribution heatmap: one column per week, one row per weekday
    cell, gap, top = 11, 3, 212
    weeks = defaultdict(dict)
    first = min(d for d, _ in days)
    first_sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    for d, count in days:
        weeks[(d - first_sunday).days // 7][(d.weekday() + 1) % 7] = count
    n_weeks = max(weeks) + 1
    grid_w = n_weeks * (cell + gap) - gap
    left = (w - grid_w) / 2
    busiest = max((c for _, c in days), default=0) or 1
    for wk in range(n_weeks):
        for weekday, count in weeks[wk].items():
            level = 0 if count == 0 else min(4, 1 + int(3 * count / busiest + 0.5))
            parts.append(f'<rect x="{left + wk * (cell + gap):.1f}" y="{top + weekday * (cell + gap)}" '
                         f'width="{cell}" height="{cell}" rx="2" fill="{LEVELS[level]}"/>')

    h = top + 7 * (cell + gap) + 22
    body = "\n  ".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>\n'
            f'  {body}\n</svg>\n')


if __name__ == "__main__":
    if "--demo" in sys.argv:
        days, language_bytes, language_colours = demo_data()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("GITHUB_TOKEN is not set. Use --demo to preview with made-up numbers.")
        days, language_bytes, language_colours = fetch(LOGIN, token)

    svg = draw(days, top_languages(language_bytes, language_colours), *summarise(days))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(svg, encoding="utf-8")
    print("wrote", OUTPUT.relative_to(ROOT))
