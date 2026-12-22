"""Generate neon cards from public GitHub data. Run daily in GitHub Actions."""
import collections
import html
import json
import os
from pathlib import Path
import urllib.request

USER = "khushi20007"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def fetch(url):
    headers = {"User-Agent": "neon-profile-stats", "Accept": "application/json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def text(x, y, value, size=16, color="#e9ddff", weight="normal"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{html.escape(str(value))}</text>'


def card(body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="430" height="246" viewBox="0 0 430 246">
<defs><linearGradient id="edge" x2="1" y2="1"><stop stop-color="#00eaff"/><stop offset=".55" stop-color="#a855f7"/><stop offset="1" stop-color="#ff38b8"/></linearGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#bca4ff" stroke-opacity=".09"/></pattern></defs>
<rect x="2" y="2" width="426" height="242" rx="16" fill="#111020" stroke="url(#edge)" stroke-width="2"/>
<rect x="4" y="4" width="422" height="238" rx="14" fill="url(#grid)"/>
<g font-family="Arial,Helvetica,sans-serif">{body}</g></svg>'''


def main():
    profile = fetch(f"https://api.github.com/users/{USER}")
    repos = []
    page = 1
    while True:
        batch = fetch(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    repos = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in repos)
    languages = collections.Counter(r["language"] for r in repos if r.get("language"))
    try:
        contributions = fetch(f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last")["total"]["lastYear"]
        contributions = f"{contributions:,}"
    except Exception:
        contributions = "Unavailable"
    b = text(24, 34, "GITHUB STATS", 14, "#00eaff", "bold")
    for i, (label, value) in enumerate([
        ("Public original repos", len(repos)), ("Stars on those repos", stars),
        ("Followers", profile["followers"]), ("Public contributions · 12 mo", contributions)
    ]):
        y = 75 + 43 * i
        b += f'<circle cx="29" cy="{y-5}" r="4" fill="{["#00eaff","#c084fc"][i%2]}"/>'
        b += text(43, y, label, 16) + text(350, y, value, 16, "#c084fc", "bold")
    # Place numeric values against the right edge for consistent alignment.
    b = b.replace('x="350"', 'x="405" text-anchor="end"')
    (ASSETS / "github-stats.svg").write_text(card(b))
    b = text(24, 34, "LANGUAGES", 14, "#00eaff", "bold")
    b += text(24, 55, "Primary language per public original repo", 12, "#b9accd")
    top = languages.most_common(4)
    maximum = top[0][1] if top else 1
    for i, (lang, count) in enumerate(top):
        y = 82 + i * 37
        color = ["#00eaff", "#c084fc", "#ff38b8", "#a855f7"][i]
        b += text(24, y, lang, 15) + text(398, y, count, 15, color, "bold")
        b += f'<rect x="24" y="{y+5}" width="378" height="5" rx="2.5" fill="#29243b"/><rect x="24" y="{y+5}" width="{max(3, 378*count/maximum):.1f}" height="5" rx="2.5" fill="{color}"/>'
    if not top:
        b += text(24, 95, "No language data yet")
    (ASSETS / "language-stats.svg").write_text(card(b))


if __name__ == "__main__":
    main()
