import json, os, datetime as dt, urllib.request
from html import escape

USER = "mdnurnabirana"
NAVY, PANEL, TEAL, AMBER, WHITE, MUTED = "#10263B", "#183550", "#2BB3A3", "#F2A541", "#F6F8FA", "#9DB2C6"
FONT = "'Segoe UI',Ubuntu,'Noto Sans Bengali',Helvetica,Arial,sans-serif"
os.makedirs("img", exist_ok=True)

def text(x, y, s, size=16, fill=WHITE, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'

def rect(x, y, w, h, fill=PANEL, r=10, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'

def save(name, w, h, body, bg=NAVY):
    with open(f"img/{name}.svg", "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
                f'font-family="{FONT}">{rect(0, 0, w, h, bg, 14)}{body}</svg>')

# Hero
body = (text(40, 78, "Md. Nurnabi Rana", 44, weight=700)
        + text(40, 114, "Software engineer building web apps, with AI/ML and NMT research.", 20, MUTED))
for x, w, label in [(40, 200, "React and Next.js"), (256, 200, "Node and Express"), (472, 240, "665+ problems solved")]:
    body += rect(x, 146, w, 42) + text(x + w / 2, 173, label, 16, TEAL, 600, 'text-anchor="middle"')
save("hero", 900, 220, body)

# Buttons
for name, label, color in [("portfolio", "Portfolio", TEAL), ("linkedin", "LinkedIn", "#0A66C2"),
                           ("email", "Email me", AMBER), ("resume", "Resume", PANEL), ("kaggle", "Kaggle", PANEL)]:
    ink = NAVY if color in (TEAL, AMBER) else WHITE
    save(f"btn-{name}", 140, 42, text(70, 27, label, 16, ink, 600, 'text-anchor="middle"'), color)

# Project cards
for name, title, l1, l2, stack in [
    ("brainy", "Brainy Study Copilot", "Ask questions about your PDFs and get", "flashcards and quizzes from them.", "React, Express, MongoDB, Gemini"),
    ("community", "Community Connect", "Clubs, events, blood donors and", "volunteering, with Stripe payments.", "React, Express, MongoDB, Firebase"),
    ("guardian", "GuardianNest", "Book caregivers for babies, elderly", "and sick family members.", "Next.js, MongoDB, NextAuth, Stripe"),
    ("chattala", "ChattalaT5", "Undergraduate research on translating", "Chatgaiya into Standard Bangla.", "BanglaT5, Python")]:
    save(name, 440, 160, rect(24, 22, 36, 5, AMBER, 2) + text(24, 60, title, 22, weight=700)
         + text(24, 90, l1, 15, MUTED) + text(24, 111, l2, 15, MUTED) + text(24, 140, stack, 13, TEAL))

# Competitive programming (edit when ratings change)
body = text(32, 42, "Competitive programming", 22, weight=700)
for i, (site, rating, note) in enumerate([("LeetCode", 1719, "165+ solved"), ("CodeChef", 1432, "2 star"),
                                          ("Codeforces", 1219, "Pupil, 500+ solved")]):
    x = 32 + i * 284
    body += (rect(x, 62, 268, 100) + text(x + 18, 90, site, 15, MUTED)
             + text(x + 18, 128, rating, 32, AMBER, 700) + text(x + 108, 127, "max rating", 13, MUTED)
             + text(x + 18, 150, note, 13, TEAL))
save("cp", 900, 182, body)

# Terminal
lines = [("$ whoami", TEAL), ("CSE graduate, Premier University Chattogram (CGPA 3.92/4.00)", WHITE),
         ("$ cat stack.txt", TEAL), ("TypeScript, React, Next.js, Node, Express, Laravel, PostgreSQL, MongoDB", WHITE),
         ("$ cat before.txt", TEAL), ("Junior Software Engineer at Clickless; AI/ML and MERN instructor at PUCC", WHITE),
         ("$ cat now.txt", TEAL), ("Open to software engineering, AI/ML and NMT research roles", AMBER)]
body = "".join(f'<circle cx="{26 + i * 20}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate([AMBER, TEAL, MUTED]))
body += "".join(text(28, 60 + i * 28, s, 15, c, extra='font-family="Consolas,Menlo,monospace"') for i, (s, c) in enumerate(lines))
save("terminal", 900, 280, body)

# Live GitHub data
token = os.environ.get("GITHUB_TOKEN")
if not token:
    for n, h in [("stats", 130), ("heatmap", 184), ("months", 200)]:
        save(n, 900, h, text(450, h / 2, "Run the GitHub Action to draw this", 16, MUTED, extra='text-anchor="middle"'))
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

streak = best = 0
for d in days:
    streak = streak + 1 if d["contributionCount"] else 0
    best = max(best, streak)
current = 0
for i, d in enumerate(reversed(days)):
    if d["contributionCount"]: current += 1
    elif i: break  # an empty today does not break the streak

body = ""
for i, (value, label) in enumerate([(cal["totalContributions"], "contributions, past year"),
        (current, "day current streak"), (best, "day best streak, past year"),
        (user["repositories"]["totalCount"], "public repositories")]):
    x = 20 + i * 218
    body += rect(x, 20, 206, 90) + text(x + 18, 65, value, 34, AMBER, 700) + text(x + 18, 92, label, 13, MUTED)
save("stats", 900, 130, body)

recent = weeks[-26:]
peak = max([d["contributionCount"] for w in recent for d in w] + [1])
body = text(32, 36, "Contributions per day, last 6 months", 18, weight=700)
for x, w in enumerate(recent):
    for d in w:
        row = dt.date.fromisoformat(d["date"]).isoweekday() % 7
        n = d["contributionCount"]
        fill = PANEL if n == 0 else TEAL
        op = 1 if n == 0 else 0.35 + 0.65 * n / peak
        body += rect(32 + x * 32, 52 + row * 17, 28, 13, fill, 3, f'opacity="{op:.2f}"')
save("heatmap", 900, 184, body)

months = {}
for d in days:
    months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["contributionCount"]
last = list(months.items())[-12:]
top = max([v for _, v in last] + [1])
body = text(32, 36, "Contributions per month, last 12 months", 18, weight=700)
for i, (m, v) in enumerate(last):
    x, h = 36 + i * 70, 100 * v / top
    mid = 'text-anchor="middle"'
    body += (rect(x, 166 - h, 48, max(h, 2), TEAL, 4) + text(x + 24, 158 - h, v, 12, WHITE, extra=mid)
             + text(x + 24, 186, dt.date.fromisoformat(m + "-01").strftime("%b"), 13, MUTED, extra=mid))
save("months", 900, 200, body)
