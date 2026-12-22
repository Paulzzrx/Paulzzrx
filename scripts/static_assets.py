"""Builds the static images of the profile README (run locally: python scripts/static_assets.py)."""
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(__file__))
from pixelfont import rects, width  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets")
SANS = "'Segoe UI', -apple-system, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": dict(surface="#161B22", ink="#E6EDF3", muted="#8B949E", accent="#FF3D6E"),
    "light": dict(surface="#F6F8FA", ink="#1F2328", muted="#59636E", accent="#D21F4E"),
}
ACCENT = "#FF3D6E"


def save(name, svg):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def cassette(x, y):
    """Small VHS tape drawn with flat shapes; the reels turn slowly."""
    w, h = 184, 112
    def reel(cx, cy):
        teeth = "".join(f'<rect x="{cx - 2}" y="{cy - 11}" width="4" height="7" fill="#0A0C10" transform="rotate({a} {cx} {cy})"/>' for a in (0, 120, 240))
        return (f'<g><circle cx="{cx}" cy="{cy}" r="13" fill="#3A4150"/>{teeth}<circle cx="{cx}" cy="{cy}" r="3" fill="#0A0C10"/>'
                f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></g>')
    return f"""<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#1C212B"/>
<rect x="{x + 14}" y="{y + 12}" width="{w - 28}" height="26" fill="{ACCENT}"/>
<text x="{x + w / 2}" y="{y + 30}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="2" fill="#0A0C10">PAULZZRX</text>
<rect x="{x + 26}" y="{y + 50}" width="{w - 52}" height="38" rx="4" fill="#0A0C10"/>
<rect x="{x + 62}" y="{y + 66}" width="{w - 124}" height="6" fill="#3A4150"/>
{reel(x + 52, y + 69)}{reel(x + w - 52, y + 69)}
<rect x="{x + 40}" y="{y + 98}" width="{w - 80}" height="6" fill="#262C38"/>
</g>"""


def header():
    W, H, px = 1000, 230, 8
    name = "PAULO VICTOR"
    nx, ny = 48, 76
    nw = width(name, px)
    glyphs = rects(name, nx, ny, px)
    cursor_x = nx + nw + 2 * px
    scan = "".join(f'<rect x="0" y="{y}" width="{W}" height="1"/>' for y in range(0, H, 4))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-label="Paulo Victor, desenvolvedor back-end júnior em São Paulo">
<rect width="{W}" height="{H}" rx="14" fill="#0A0C10"/>
<g font-family="{MONO}" font-size="15" letter-spacing="2">
<text x="48" y="42" fill="{ACCENT}">&#9654; PLAY</text>
<text x="{W - 48}" y="42" fill="#6E7681" text-anchor="end">SP &#183; BR</text>
</g>
<g fill="#00D1FF" opacity="0.55" transform="translate(3 0)">{glyphs}</g>
<g fill="{ACCENT}" opacity="0.85" transform="translate(-3 0)">{glyphs}</g>
<g fill="#F2F4F7">{glyphs}</g>
<rect x="{cursor_x}" y="{ny}" width="{px * 3}" height="{px * 7}" fill="{ACCENT}">
<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/>
</rect>
<text x="48" y="172" font-family="{SANS}" font-size="26" font-weight="600" fill="#F2F4F7">Desenvolvedor back-end júnior</text>
<text x="48" y="202" font-family="{SANS}" font-size="17" fill="#9AA4B2">APIs REST em C#/.NET e Java/Spring &#183; jogos de terror retrô no Osin Studio</text>
{cassette(W - 48 - 184, 62)}
<g fill="#FFFFFF" opacity="0.035">{scan}</g>
</svg>
"""


PROJECTS = [
    ("library-api", "Java", "#B07219",
     "API REST de biblioteca: livros, membros, empréstimos, atrasos e multa.",
     "Java 21 · Spring Boot 3 · JPA · JUnit 5 · Mockito"),
    ("billing-events", "Kotlin", "#A97BFF",
     "Cobranças orientadas a eventos: API em Kotlin e worker Java lendo filas SQS.",
     "Kotlin · Spring Boot · AWS SQS (LocalStack) · Terraform"),
    ("stockflow-api", "C#", "#178600",
     "API de estoque e pedidos com Clean Architecture e autenticação JWT.",
     "C# · .NET 10 · EF Core · xUnit · Docker"),
    ("appointment-scheduler-api", "C#", "#178600",
     "Agendamento de horários para pequenos negócios de serviços.",
     "ASP.NET Core · EF Core · SQLite · Swagger · xUnit"),
    ("expense-tracker", "TypeScript", "#3178C6",
     "Controle de gastos full stack com login, categorias e gráficos mensais.",
     "React · Node.js · Express · TypeScript · SQLite"),
    ("csv-cleaner", "Python", "#3572A5",
     "CLI que limpa e valida planilhas: CPF, e-mail, CEP, datas e duplicados.",
     "Python · pandas · pytest"),
]


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + (1 if cur else 0) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    lines.append(cur)
    return lines


def card(p, t):
    name, lang, color, desc, stack = p
    W, H = 480, 168
    desc_lines = "".join(
        f'<tspan x="28" dy="{0 if i == 0 else 22}">{escape(l)}</tspan>' for i, l in enumerate(wrap(desc, 50)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name}: {escape(desc)}">
<rect width="{W}" height="{H}" rx="12" fill="{t['surface']}"/>
<rect x="0" y="22" width="4" height="34" fill="{t['accent']}"/>
<text x="28" y="47" font-family="{MONO}" font-size="20" font-weight="700" fill="{t['ink']}">{name}</text>
<circle cx="{W - 28 - 7.5 * len(lang) - 14}" cy="41" r="6" fill="{color}"/>
<text x="{W - 28}" y="46" text-anchor="end" font-family="{SANS}" font-size="14" fill="{t['muted']}">{lang}</text>
<text x="28" y="84" font-family="{SANS}" font-size="16" fill="{t['ink']}">{desc_lines}</text>
<text x="28" y="146" font-family="{SANS}" font-size="13.5" fill="{t['muted']}">{escape(stack)}</text>
</svg>
"""


def sqlserver_tiles():
    src = open(os.path.join(os.path.dirname(__file__), "..", "..", "sqlserver-devicon.svg"), encoding="utf-8").read()
    inner = src[src.index(">") + 1: src.rindex("</svg>")]
    for theme, bg in (("dark", "#242938"), ("light", "#F4F2ED")):
        save(f"sqlserver-{theme}.svg",
             f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 256 256">'
             f'<rect width="256" height="256" rx="60" fill="{bg}"/>'
             f'<g transform="translate(38 38) scale(1.40625)">{inner}</g></svg>\n')


def osin_banner():
    try:
        from PIL import Image
    except ImportError:
        return
    raw = os.path.join(os.path.dirname(__file__), "..", "..", "osin_raw.png")
    if os.path.exists(raw):
        im = Image.open(raw).convert("RGB").crop((0, 96, 1280, 432))
        im.save(os.path.join(ROOT, "osin-studio.png"), optimize=True)


if __name__ == "__main__":
    os.makedirs(ROOT, exist_ok=True)
    save("header.svg", header())
    for theme, t in THEMES.items():
        for p in PROJECTS:
            save(f"card-{p[0]}-{theme}.svg", card(p, t))
    sqlserver_tiles()
    osin_banner()
    print("ok")
