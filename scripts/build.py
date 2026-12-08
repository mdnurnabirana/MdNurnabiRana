import base64, json, os, re, datetime as dt, urllib.request
from html import escape

USER = "mdnurnabirana"
BG, PANEL, CARD, BORDER, INK, MUTED, DIM, YEL = "#0e0e11", "#121217", "#15151a", "#26262d", "#f1f1ec", "#9d9da5", "#7f7f88", "#fff500"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'Cascadia Mono',Consolas,Menlo,monospace"
os.makedirs("img", exist_ok=True)

BASE_CSS = (
    f".s{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
    ".up{animation:up .7s cubic-bezier(.2,.8,.2,1) both}@keyframes up{from{opacity:0;transform:translateY(12px)}}"
)
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

def T(x, y, s, cls="s", size=16, fill=INK, weight=400, extra=""):
    m = re.search(r'class="([^"]*)"', extra)  # allow extra='class="s up" style=...' without duplicating the attribute
    if m:
        cls, extra = m.group(1), extra.replace(m.group(0), "")
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" {extra}>{escape(str(s))}</text>')

def R(x, y, w, h, fill=CARD, stroke=BORDER, r=16, extra=""):
    st = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{st} {extra}/>'

def save(name, w, h, body, aria, extra_css="", panel=True):
    style = BASE_CSS + extra_css + REDUCED
    if panel:
        body = (f'<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse">'
                f'<circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>'
                f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/>'
                f'<rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
                f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="{BORDER}"/>' + body)
    with open(f"img/{name}.svg", "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                f'role="img" aria-label="{escape(aria, quote=True)}"><style>{style}</style>{body}</svg>')

# ---------- Hero ----------
body = ('<g class="up" transform="translate(40,52) scale(.72)">'
        '<path d="M46 18 H154 V122 C154 152 130 170 100 182 C70 170 46 152 46 122 Z" fill="none" stroke="#f1f1ec" stroke-width="9"/>'
        '<text x="100" y="132" class="s" font-size="84" font-weight="800" fill="#f1f1ec" text-anchor="middle">R</text>'
        '<circle cx="136" cy="148" r="7" fill="#fff500"/></g>')
body += (f'<text x="206" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{INK}">Hi, I\'m</text>'
         + R(444, 60, 312, 76, YEL, YEL, 12, 'class="up" style="animation-delay:.2s"')
         + f'<text x="458" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{BG}" style="animation-delay:.2s">Nurnabi</text>'
         + T(208, 176, "Software engineer building web apps, with AI/ML and NMT research.", size=22, fill="#b9b9c0", extra='class="s up" style="animation-delay:.3s"'))
x = 208
for i, label in enumerate(["full-stack developer", "AI/ML enthusiast", "NMT researcher", "665+ problems solved"]):
    w = 30 + int(len(label) * 8.6)
    stroke = YEL if i == 0 else "#2c2c34"
    body += (f'<g class="up" style="animation-delay:{0.45 + i * 0.08:.2f}s">'
             + R(x, 214, w, 36, CARD, stroke, 18)
             + T(x + 15, 237, label, cls="m", size=14) + "</g>")
    x += w + 12
body += (f'<g class="st"><g transform="rotate(-4 1043 69)">'
         + R(958, 44, 170, 50, YEL, YEL, 10)
         + T(1043, 76, "open to work", cls="m", size=19, fill=BG, weight=700, extra='text-anchor="middle"') + "</g></g>")
save("hero", 1200, 300, body,
     "Hi, I'm Nurnabi. Md. Nurnabi Rana — software engineer building web apps, with AI/ML and NMT research.",
     extra_css=".st{transform-box:fill-box;transform-origin:center;animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}")

# ---------- Buttons ----------
for name, label, primary in [("portfolio", "Portfolio", True), ("linkedin", "LinkedIn", False),
                             ("email", "Email me", False), ("resume", "Resume", False), ("kaggle", "Kaggle", False)]:
    w = 44 + int(len(label) * 10.4)
    fill, stroke, ink = (YEL, YEL, BG) if primary else (CARD, "#2c2c34", INK)
    save(f"btn-{name}", w, 46, R(1, 1, w - 2, 44, fill, stroke, 12) + T(22, 29, label, cls="m", size=17, fill=ink, weight=700),
         label, panel=False)

# ---------- Stat cards (shared by GitHub stats + competitive programming) ----------
def stat_panel(name, title, note, cards, aria):
    body = (T(48, 72, title, size=34, weight=800, extra='letter-spacing="-1" class="s up"')
            + T(1152, 70, note, cls="m", size=14, fill=DIM, extra='text-anchor="end" class="m up"'))
    for i, (value, l1, l2) in enumerate(cards):
        cx, first = 48 + i * 376, i == 0
        fill = YEL if first else CARD
        num_fill = BG if first else INK
        lab_fill = "#3d3b12" if first else MUTED
        body += (f'<g class="up" style="animation-delay:{0.15 + i * 0.1:.2f}s">'
                 + R(cx, 108, 352, 168, fill, BORDER if not first else YEL, 16)
                 + T(cx + 22, 182, value, size=66, fill=num_fill, weight=800, extra='letter-spacing="-2.4" class="s"')
                 + T(cx + 22, 220, l1, cls="m", size=14, fill=lab_fill)
                 + T(cx + 22, 242, l2, cls="m", size=14, fill=lab_fill) + "</g>")
    save(name, 1200, 316, body, aria)

stat_panel("cp", "Competitive programming", "max ratings",
           [("1719", "LeetCode", "165+ solved · Binary_Brawler"),
            ("1432", "CodeChef", "2 star · binary_brawler"),
            ("1219", "Codeforces", "Pupil · 500+ solved")],
           "Max ratings: LeetCode 1719, CodeChef 1432, Codeforces 1219.")

# ---------- Project cards ----------
for name, title, l1, l2, foot, linked in [
        ("brainy", "Brainy Study Copilot", "Ask questions about your PDFs and get", "flashcards and quizzes from them.", "view repo →", True),
        ("community", "Community Connect", "Clubs, events, blood donors and", "volunteering, with Stripe payments.", "view repo →", True),
        ("guardian", "GuardianNest", "Book caregivers for babies, elderly", "and sick family members.", "view repo →", True),
        ("chattala", "ChattalaT5", "Translating Chatgaiya into Standard Bangla.", "Undergraduate research · BLEU 51.60.", "BanglaT5 · Python", False)]:
    eyebrow = "UNDERGRADUATE RESEARCH · NMT" if name == "chattala" else "FULL-STACK WEB APP"
    body = (T(48, 60, eyebrow, cls="m", size=14, fill=YEL if name == "brainy" else DIM, weight=600, extra='letter-spacing=".5" class="m up"')
            + T(46, 128, title, size=40, weight=800, extra='letter-spacing="-1.2" class="s up" style="animation-delay:.1s"')
            + T(48, 162, l1, size=18, fill=MUTED, extra='class="s up" style="animation-delay:.2s"')
            + T(48, 188, l2, size=18, fill=MUTED, extra='class="s up" style="animation-delay:.25s"')
            + T(48, 210, foot, cls="m", size=14, fill=YEL if linked else DIM, weight=600 if linked else 400,
                extra='class="m up" style="animation-delay:.35s"'))
    aria = f"{title}: {l1} {l2} {foot}" if linked else "ChattalaT5: undergraduate research on Chatgaiya to Standard Bangla translation, BLEU 51.60."
    save(name, 580, 230, body, aria)

# ---------- Terminal ----------
term_css = ".bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
rows = [  # (kind, text, y, fill)
    ("cmd", "whoami", 112, INK),
    ("outb", "nurnabi · software engineer · AI/ML & NMT researcher", 146, INK),
    ("out", "I build web apps and research low-resource machine translation.", 180, "#b9b9c0"),
    ("cmd", "cat now.txt", 226, INK),
    ("arrow", "CSE graduate, Premier University Chattogram (CGPA 3.92/4.00)", 260, "#d9d9d4"),
    ("arrow", "previously junior software engineer at Clickless; AI/ML & MERN instructor at PUCC", 294, "#d9d9d4"),
    ("arrow", "open to software engineering, AI/ML and NMT research roles", 328, "#d9d9d4"),
]
body = (R(24, 24, 1152, 420, PANEL, BORDER, 14)
        + "".join(f'<circle cx="{cx}" cy="52" r="6" fill="{c}"/>' for cx, c in [(50, "#ff6b6b"), (70, "#3a3a42"), (90, YEL)])
        + T(600, 57, "nurnabi@github: ~", cls="m", size=14, fill=DIM, extra='text-anchor="middle"')
        + '<line x1="24" y1="76" x2="1176" y2="76" stroke="#26262d"/>')
delay = 0.4
for kind, text_s, y, fill in rows:
    steps = max(12, min(40, len(text_s)))
    cname = f"ty{steps}"
    if f".ty{steps}{{" not in term_css:
        term_css += f".ty{steps}{{animation:ty .5s steps({steps}) both}}"
    inner = ""
    if kind == "cmd":
        inner = T(64, y, "$", cls="m", size=18, fill=YEL, weight=700) + T(90, y, text_s, cls="m", size=18, fill=fill, weight=700)
    elif kind == "arrow":
        inner = T(64, y, "→", cls="m", size=18, fill=DIM, weight=700) + T(90, y, text_s, cls="m", size=18, fill=fill)
    elif kind == "outb":
        inner = T(64, y, text_s, cls="m", size=18, fill=fill, weight=700)
    else:
        inner = T(64, y, text_s, cls="m", size=18, fill=fill)
    body += f'<g class="{cname}" style="animation-delay:{delay:.2f}s">{inner}</g>'
    delay += 0.35
body += (f'<g class="{cname}" style="animation-delay:{delay:.2f}s">'
         + T(64, 374, "$", cls="m", size=18, fill=YEL, weight=700)
         + f'<rect x="90" y="359" width="11" height="20" fill="{YEL}" class="bl"/></g>')
term_css += "@keyframes ty{from{clip-path:inset(0 100% 0 0)}}"
save("terminal", 1200, 468, body,
     "whoami: nurnabi, software engineer, AI/ML and NMT researcher. CSE graduate of Premier University Chattogram, CGPA 3.92/4.00. Previously junior software engineer at Clickless and AI/ML and MERN instructor at PUCC. Open to software engineering, AI/ML and NMT research roles.",
     extra_css=term_css)

# ---------- My tech: three slow orbits of real brand icons (Simple Icons, fetched at build time) ----------
ICON_OVERRIDE_FILL = {"nextdotjs": "#f1f1ec", "github": "#f1f1ec", "express": "#f1f1ec"}
_icon_cache = {}

def brand_icon(slug):
    if slug in _icon_cache:
        return _icon_cache[slug]
    result = None
    try:
        svg = urllib.request.urlopen(
            urllib.request.Request(f"https://cdn.simpleicons.org/{slug}", headers={"User-Agent": "profile-builder"}),
            timeout=15).read().decode()
        ds = re.findall(r'd="([^"]+)"', svg)
        m = re.search(r'fill="(#[0-9A-Fa-f]+)"', svg)
        fill = ICON_OVERRIDE_FILL.get(slug) or (m.group(1) if m else "#f1f1ec")
        if ds:
            result = (fill, ds)
    except Exception as e:
        print(f"icon fetch failed for {slug}: {e}")
    _icon_cache[slug] = result
    return result

def orbit_node(name, slug, dur, ring_clockwise, angle, show_label=True):
    icon = brand_icon(slug)
    if icon:
        fill, ds = icon
        glyph = ('<g transform="translate(-12 -12)">'
                 + "".join(f'<path d="{d}" fill="{fill}"/>' for d in ds) + "</g>")
    else:  # offline fallback: first two letters on a yellow tile
        glyph = (R(-13, -13, 26, 26, YEL, None, 7)
                 + T(0, 5, name[:2].upper(), size=12, fill=BG, weight=800, extra='text-anchor="middle"'))
    # counter-rotate by -(placement angle) plus the opposite of the ring spin: icon ends up upright at all times
    frm, to = (f"{-angle:.1f} 0 0", f"{-angle - 360:.1f} 0 0") if ring_clockwise else (f"{-angle:.1f} 0 0", f"{-angle + 360:.1f} 0 0")
    return ('<circle cx="0" cy="0" r="24" fill="#15151a" stroke="#2c2c34"/>'
            + f'<g><animateTransform attributeName="transform" type="rotate" from="{frm}" to="{to}" dur="{dur}s" repeatCount="indefinite"/>{glyph}'
            + (T(0, 40, name, cls="m", size=11, fill=MUTED, extra='text-anchor="middle"') if show_label else "") + "</g>")  # label inside the counter-rotating group: always horizontal

def hub_photo():
    try:
        data = urllib.request.urlopen(
            urllib.request.Request(f"https://github.com/{USER}.png?size=320", headers={"User-Agent": "profile-builder"}),
            timeout=15).read()
        return "data:image/jpeg;base64," + base64.b64encode(data).decode()
    except Exception as e:
        print(f"avatar fetch failed: {e}")
        return ""

CX, CY = 600, 372
RINGS = [  # radius, duration (s, ~17px/s tangential), clockwise, start angle, skills
    (112, 42, True, -90, [("TypeScript", "typescript"), ("React.js", "react"), ("Next.js", "nextdotjs"),
                          ("Node.js", "nodedotjs"), ("PostgreSQL", "postgresql")]),
    (190, 70, False, 20, [("JavaScript", "javascript"), ("Tailwind CSS", "tailwindcss"), ("Python", "python"),
                          ("Express.js", "express"), ("MongoDB", "mongodb"), ("Redux", "redux"), ("GitHub", "github")]),
    (268, 100, True, 65, [("C", "c"), ("C++", "cplusplus"), ("HTML5", "html5"), ("CSS3", "css"), ("PHP", "php"),
                         ("Laravel", "laravel"), ("MySQL", "mysql"), ("Context API", "react"), ("Git", "git")]),
]
body = (T(48, 72, "My tech", size=34, weight=800, extra='letter-spacing="-1" class="s up"')
        + T(1152, 70, "21 skills · three orbits", cls="m", size=14, fill=DIM,
            extra='text-anchor="end" class="m up" style="animation-delay:.15s"')
        + f'<text x="{CX}" y="{CY + 62}" class="s" font-size="190" font-weight="800" letter-spacing="-6" fill="none" stroke="#1b1b21" text-anchor="middle">stack</text>')
for r in (112, 190, 268):
    body += f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="#26262d" stroke-dasharray="1 7"/>'
for ri, (r, dur, clockwise, start, skills) in enumerate(RINGS):
    sf, st = (f"0 {CX} {CY}", f"360 {CX} {CY}") if clockwise else (f"360 {CX} {CY}", f"0 {CX} {CY}")
    items = ""
    for i, (name, slug) in enumerate(skills):
        a = start + i * 360 / len(skills)
        items += (f'<g transform="translate({CX} {CY}) rotate({a:.1f}) translate(0 {-r})">'
                  + orbit_node(name, slug, dur, clockwise, a) + "</g>")
    body += (f'<g class="up" style="animation-delay:{0.15 + ri * 0.12:.2f}s">'
             + f'<g><animateTransform attributeName="transform" type="rotate" from="{sf}" to="{st}" dur="{dur}s" repeatCount="indefinite"/>{items}</g></g>')
photo = hub_photo()
globe = ('<g fill="none" stroke="#0e0e11" stroke-width="2.5">'
         '<circle cx="0" cy="0" r="36"/>'
         '<ellipse cx="0" cy="0" rx="17" ry="36"/>'
         '<ellipse cx="0" cy="0" rx="36" ry="13"/>'
         '<line x1="-36" y1="0" x2="36" y2="0"/><line x1="-31" y1="-17" x2="31" y2="-17"/><line x1="-31" y1="17" x2="31" y2="17"/></g>')
hub_img = (f'<clipPath id="hubc"><circle cx="0" cy="0" r="54"/></clipPath>'
           f'<image href="{photo}" x="-54" y="-54" width="108" height="108" preserveAspectRatio="xMidYMid slice" clip-path="url(#hubc)"/>') if photo else ""
body += (f'<g transform="translate({CX} {CY})"><g>'
         '<animateTransform attributeName="transform" type="scale" values="1;1.04;1" dur="4s" repeatCount="indefinite"/>'
         + f'<circle cx="0" cy="0" r="66" fill="none" stroke="{YEL}" stroke-opacity=".35" stroke-dasharray="2 5"/>'
         + R(-54, -54, 108, 108, YEL, None, 54) + globe + hub_img
         + f'<circle cx="0" cy="0" r="54" fill="none" stroke="{YEL}" stroke-width="3"/></g></g>')
body += (f'<text x="36" y="{CY}" transform="rotate(-90 36 {CY})" class="m" font-size="12" fill="{DIM}" letter-spacing="3" text-anchor="middle">21 SKILLS · THREE ORBITS · SLOW DRIFT</text>'
         + f'<text x="1164" y="{CY}" transform="rotate(90 1164 {CY})" class="m" font-size="12" fill="{DIM}" letter-spacing="3" text-anchor="middle">OPEN TO SOFTWARE &amp; RESEARCH ROLES</text>')
save("tech-orbits", 1200, 720, body,
     "My tech: three orbits of skills — TypeScript, React.js, Next.js, Node.js, PostgreSQL; JavaScript, Tailwind CSS, Python, Express.js, MongoDB, Redux, GitHub; C, C++, HTML5, CSS3, PHP, Laravel, MySQL, Context API, Git.")


# ---------- Live GitHub data ----------
token = os.environ.get("GITHUB_TOKEN")
if not token:
    stat_panel("stats", "On GitHub", "redrawn every night",
               [("—", "contributions in", "the last year"),
                ("—", "my most productive", "month, past year"),
                ("—", "my record for", "a single day")],
               "My GitHub numbers.")
    for name, h, title in [("heatmap", 490, "Contributions per day"), ("months", 370, "Contributions per month")]:
        save(name, 1200, h, T(48, 72, title, size=34, weight=800, extra='letter-spacing="-1" class="s up"')
             + T(600, h / 2 + 40, "redrawn every night by the GitHub Action", cls="m", size=16, fill=DIM, extra='text-anchor="middle"'),
             "My GitHub numbers.")
    raise SystemExit

query = """query($u:String!){user(login:$u){
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    json.dumps({"query": query, "variables": {"u": USER}}).encode(), {"Authorization": f"Bearer {token}"})
user = json.load(urllib.request.urlopen(req))["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
weeks = [w["contributionDays"] for w in cal["weeks"]]
days = [d for w in weeks for d in w]

months = {}
for d in days:
    months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
best_month_key, best_month_val = max(months.items(), key=lambda kv: kv[1])
best_month_date = dt.date.fromisoformat(best_month_key + "-01")
best_day = max(days, key=lambda d: d["contributionCount"])
best_day_date = dt.date.fromisoformat(best_day["date"])
today = dt.date.today()
today_s = f"{today.day} {today.strftime('%b %Y')}"

stat_panel("stats", "On GitHub", f"redrawn every night · {today_s}",
           [(f"{cal['totalContributions']:,}", "contributions in", "the last year"),
            (f"{best_month_val:,}", "my most productive month,", best_month_date.strftime("%B %Y")),
            (f"{best_day['contributionCount']:,}", "my record for a single day,", f"{best_day_date.day} {best_day_date.strftime('%b %Y')}")],
           f"On GitHub: {cal['totalContributions']:,} contributions in the last year, {best_month_val:,} in my most productive month ({best_month_date.strftime('%B %Y')}), {best_day['contributionCount']:,} as my record for a single day.")

# Heatmap: last 26 weeks, big cells, yellow scale, count inside
recent = weeks[-26:]
peak = max([d["contributionCount"] for w in recent for d in w] + [1])
total6 = sum(d["contributionCount"] for w in recent for d in w)
body = (f'<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{YEL}">{total6:,}'
        f'<tspan fill="{INK}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>')
prev_month = None
for col, w in enumerate(recent):
    x = 48 + col * 42.4
    week_start = dt.date.fromisoformat(w[0]["date"])
    if week_start.month != prev_month:
        body += T(x, 112, week_start.strftime("%b"), cls="m", size=14, fill=MUTED)
        prev_month = week_start.month
    for row, d in enumerate(w):
        n, yy = d["contributionCount"], 128 + row * 42.4
        if n == 0:
            fill, ink, fs = "#17171c", None, 12
        elif n <= peak * 0.25:
            fill, ink, fs = "#3a380f", "#d8d39a", 12
        elif n <= peak * 0.5:
            fill, ink, fs = "#6e6a12", INK, 12
        elif n <= peak * 0.75:
            fill, ink, fs = "#b8b20c", BG, 12
        else:
            fill, ink, fs = YEL, BG, 12 if n < 100 else 11
        body += f'<g class="pop" style="animation-delay:{col * 0.025:.3f}s">' + R(x, yy, 38, 38, fill, None, 7)
        if ink:
            body += T(x + 19, yy + 24, n, cls="m", size=fs, fill=ink, weight=600, extra='text-anchor="middle"')
        body += "</g>"
body += T(48, 466, "contributions per day", cls="m", size=14, fill=DIM)
body += T(990, 466, "less", cls="m", size=14, fill=DIM, extra='text-anchor="end"')
for i, c in enumerate(["#17171c", "#3a380f", "#6e6a12", "#b8b20c", YEL]):
    body += R(1000 + i * 22, 453, 16, 16, c, None, 4)
body += T(1112, 466, "more", cls="m", size=14, fill=DIM)
save("heatmap", 1200, 490, body, f"{total6:,} contributions in the last 6 months, shown per day.",
     extra_css=".pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}")

# Months: last 12, baseline, growing bars, peak in yellow
last = list(months.items())[-12:]
vals = [v for _, v in last]
lo, hi = min(vals), max(vals)
body = (f'<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{INK}">From {lo:,} to '
        f'<tspan fill="{YEL}">{hi:,}</tspan> a month</text>'
        '<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="#26262d"/>')
for i, (m, v) in enumerate(last):
    x, h = 60 + i * 92.5, max(190 * v / hi, 3)
    d0 = dt.date.fromisoformat(m + "-01")
    body += (f'<rect x="{x}" y="{300 - h}" width="66" height="{h}" rx="6" fill="{YEL if v == hi else "#2e2e36"}" '
             f'class="bar" style="animation-delay:{0.10 + i * 0.06:.2f}s"/>'
             + T(x + 33, 290 - h, f"{v:,}", cls="m", size=14, fill=YEL if v == hi else "#d9d9d4", weight=600,
                 extra=f'text-anchor="middle" class="m up" style="animation-delay:{0.50 + i * 0.06:.2f}s"')
             + T(x + 33, 326, d0.strftime("%b"), cls="m", size=14, fill=MUTED, extra='text-anchor="middle"'))
    if i == len(last) - 1:
        body += T(x + 33, 346, "so far", cls="m", size=12, fill=DIM, extra='text-anchor="middle"')
save("months", 1200, 370, body, f"Contributions per month over the last 12 months, from {lo:,} to {hi:,}.",
     extra_css=".bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}")
