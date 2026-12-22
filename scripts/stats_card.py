"""Generates the GitHub activity card (dark + light) for the profile README.

Runs in GitHub Actions with the default GITHUB_TOKEN. The contribution calendar already
includes private contributions because the profile has "Private contributions" turned on.
Usage: python scripts/stats_card.py <out_dir>
"""
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from pixelfont import rects, width  # noqa: E402

USER = os.environ.get("PROFILE_USER", "Paulzzrx")
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
THEMES = {
    "dark": dict(surface="#161B22", ink="#E6EDF3", muted="#8B949E", accent="#FF3D6E"),
    "light": dict(surface="#F6F8FA", ink="#1F2328", muted="#59636E", accent="#D21F4E"),
}

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch_days():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        data = json.loads(r.read())
    if "errors" in data:
        raise SystemExit(data["errors"])
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    return cal["totalContributions"], days


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current, i = 0, len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today without contributions yet does not break the streak
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    active = sum(1 for c in counts if c)
    return current, longest, active


def card(t, metrics, updated):
    W, H, px = 1000, 200, 7
    cols = []
    for i, (value, label) in enumerate(metrics):
        cx = 125 + i * 250
        txt = str(value)
        x = cx - width(txt, px) / 2
        fill = t["accent"] if i == 0 else t["ink"]
        cols.append(f'<g fill="{fill}">{rects(txt, x, 66, px)}</g>'
                    f'<text x="{cx}" y="150" text-anchor="middle" font-family="{SANS}" font-size="15" '
                    f'fill="{t["muted"]}">{label}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-label="Atividade no GitHub: {metrics[0][0]} contribuições nos últimos 12 meses">
<rect width="{W}" height="{H}" rx="14" fill="{t['surface']}"/>
<text x="32" y="38" font-family="{SANS}" font-size="16" font-weight="600" fill="{t['ink']}">Atividade nos últimos 12 meses</text>
<text x="{W - 32}" y="38" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="{t['muted']}">inclui contribuições privadas &#183; atualizado em {updated}</text>
{''.join(cols)}
</svg>
"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "dist"
    os.makedirs(out, exist_ok=True)
    total, days = fetch_days()
    current, longest, active = streaks(days)
    metrics = [(total, "contribuições"), (active, "dias com contribuição"),
               (current, "dias de sequência atual"), (longest, "maior sequência (dias)")]
    updated = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m/%Y")
    for name, t in THEMES.items():
        with open(os.path.join(out, f"stats-{name}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(card(t, metrics, updated))
    print(dict(total=total, active=active, current=current, longest=longest))


if __name__ == "__main__":
    main()
