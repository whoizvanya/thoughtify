"""Builds the pixel-square profile assets. Run: python generate.py
Uses real GitHub data when GH_TOKEN is set, otherwise sample data.
Put your photo at photo.jpg for the pixel portrait."""
import os, json, random, urllib.request, datetime, pathlib

USER = "whoizvanya"
NAME = "VANYA"
TAGLINE = "Video editing, coding &amp; graphic design"
RED, DIM = "#e5252a", "#3b0e10"
OUT = pathlib.Path("assets"); OUT.mkdir(exist_ok=True)

FONT = {
"V":["10001","10001","10001","10001","10001","01010","00100"],
"A":["01110","10001","10001","11111","10001","10001","10001"],
"N":["10001","11001","10101","10011","10001","10001","10001"],
"Y":["10001","10001","01010","00100","00100","00100","00100"],
"B":["11110","10001","11110","10001","10001","10001","11110"],
"E":["11111","10000","11110","10000","10000","10000","11111"],
"I":["11111","00100","00100","00100","00100","00100","11111"],
"L":["10000","10000","10000","10000","10000","10000","11111"],
"M":["10001","11011","10101","10101","10001","10001","10001"],
"O":["01110","10001","10001","10001","10001","10001","01110"],
"S":["01111","10000","01110","00001","00001","10001","01110"],
"T":["11111","00100","00100","00100","00100","00100","00100"],
"U":["10001","10001","10001","10001","10001","10001","01110"],
"R":["11110","10001","11110","10100","10010","10001","10001"],
"K":["10001","10010","11100","10010","10001","10001","10001"],
"D":["11110","10001","10001","10001","10001","10001","11110"],
"C":["01111","10000","10000","10000","10000","10000","01111"],
"H":["10001","10001","11111","10001","10001","10001","10001"],
"J":["00111","00010","00010","00010","00010","10010","01100"],
"P":["11110","10001","11110","10000","10000","10000","10000"],
"G":["01111","10000","10000","10011","10001","10001","01111"],
"F":["11111","10000","11110","10000","10000","10000","10000"],
"W":["10001","10001","10001","10101","10101","11011","10001"],
"X":["10001","01010","00100","00100","00100","01010","10001"],
"Z":["11111","00010","00100","01000","10000","10000","11111"],
"Q":["01110","10001","10001","10001","10101","10010","01101"],
"N ":[], }

def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>.on{{fill:{RED}}}.off{{fill:{DIM}}}@media (prefers-color-scheme:light){{.off{{fill:#f3d3d4}}}}'
            f'text{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;fill:#8b949e;font-size:12px}}</style>{body}</svg>')

def sq(x, y, s, cls="on", op=1):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{s}" height="{s}" rx="1.5" opacity="{op:.2f}"/>'

# ---------- name ----------
def name_svg():
    c, g, body, x0 = 16, 3, [], 0
    for ch in NAME.upper():
        rows = FONT.get(ch) or ["00000"]*7
        for r, row in enumerate(rows):
            for k, v in enumerate(row):
                if v == "1": body.append(sq(x0+k*(c+g), r*(c+g), c))
        x0 += 6*(c+g)
    w, h = x0, 7*(c+g)+36
    body.append(f'<text x="2" y="{h-8}">{TAGLINE}</text>')
    (OUT/"name.svg").write_text(svg(w, h, "".join(body)))

# ---------- portrait ----------
def portrait_svg():
    c, g, W, H = 9, 2, 30, 36
    vals = None
    try:
        from PIL import Image, ImageOps
        im = ImageOps.fit(Image.open("photo.jpg").convert("L"), (W, H))
        im = ImageOps.autocontrast(im, cutoff=2)
        vals = [[im.getpixel((x, y))/255 for x in range(W)] for y in range(H)]
    except Exception:
        vals = []  # placeholder head + shoulders
        for y in range(H):
            row = []
            for x in range(W):
                dx, dy = (x-W/2)/(W*.28), (y-H*.38)/(H*.27)
                head = dx*dx+dy*dy < 1
                sx, sy = (x-W/2)/(W*.46), (y-H*1.0)/(H*.38)
                sh = sx*sx+sy*sy < 1
                row.append(.85 if head else .55 if sh else 0)
            vals.append(row)
    body = []
    for y in range(H):
        for x in range(W):
            v = vals[y][x]
            if v < .12: continue
            body.append(sq(x*(c+g), y*(c+g), c, "on", .18+.82*v))
    (OUT/"portrait.svg").write_text(svg(W*(c+g), H*(c+g), "".join(body)))

# ---------- data ----------
def gql(q):
    tok = os.environ.get("GH_TOKEN")
    if not tok: return None
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": q}).encode(),
        headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))["data"]["user"]
    except Exception as e:
        print("GitHub API unavailable, using sample data:", e); return None

def load():
    d = gql('''{user(login:"%s"){
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
      repositories(first:100,ownerAffiliations:OWNER,isFork:false){totalCount nodes{stargazerCount
        languages(first:5,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}''' % USER)
    if not d:
        random.seed(7)
        days = [random.choice([0,0,0,1,2,4,7]) for _ in range(371)]
        weeks = [days[i:i+7] for i in range(0, 371, 7)]
        langs = {"JavaScript":40,"Python":25,"HTML":15,"CSS":12,"Shell":8}
        return dict(commits=312, prs=24, issues=9, stars=17, repos=14, weeks=weeks, langs=langs, total=sum(days))
    cc = d["contributionsCollection"]
    weeks = [[x["contributionCount"] for x in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]]
    langs = {}
    for r in d["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    stars = sum(r["stargazerCount"] for r in d["repositories"]["nodes"])
    return dict(commits=cc["totalCommitContributions"], prs=cc["totalPullRequestContributions"],
        issues=cc["totalIssueContributions"], stars=stars, repos=d["repositories"]["totalCount"],
        weeks=weeks, langs=langs, total=cc["contributionCalendar"]["totalContributions"])

# ---------- stats ----------
def stats_svg(D):
    items = [("commits", D["commits"]), ("PRs", D["prs"]), ("issues", D["issues"]), ("stars", D["stars"]), ("repos", D["repos"])]
    mx, c, g, maxr, body = max(v for _, v in items) or 1, 14, 3, 10, []
    for i, (lab, v) in enumerate(items):
        x = i*56; n = max(1, round((v/mx)**0.5*maxr)) if v else 0
        for r in range(maxr):
            on = r < n
            body.append(sq(x, (maxr-1-r)*(c+g)+18, c, "on" if on else "off", 1 if on else .5))
        body.append(f'<text x="{x}" y="12">{v}</text><text x="{x}" y="{maxr*(c+g)+34}">{lab}</text>')
    (OUT/"stats.svg").write_text(svg(290, maxr*(c+g)+44, "".join(body)))

def langs_svg(D):
    tot = sum(D["langs"].values()) or 1
    top = sorted(D["langs"].items(), key=lambda kv: -kv[1])[:5]
    c, g, body, cells = 12, 3, [], 100
    cols, idx = 10, 0
    for name, v in top:
        n = round(v/tot*cells)
        for _ in range(n):
            if idx >= cells: break
            op = 1 - .15*top.index((name, v))
            body.append(sq((idx % cols)*(c+g), (idx//cols)*(c+g), c, "on", op)); idx += 1
    while idx < cells:
        body.append(sq((idx % cols)*(c+g), (idx//cols)*(c+g), c, "off", .5)); idx += 1
    for i, (name, v) in enumerate(top):
        body.append(sq(170, i*22+2, 10, "on", 1-.15*i))
        body.append(f'<text x="188" y="{i*22+12}">{name} {v/tot*100:.0f}%</text>')
    (OUT/"languages.svg").write_text(svg(320, 10*(c+g)+4, "".join(body)))

def streak_svg(D):
    c, g, body = 11, 3, []
    wk = D["weeks"][-53:]
    for x, w in enumerate(wk):
        for y, n in enumerate(w):
            op = 0 if n == 0 else min(1, .3+n/8)
            body.append(sq(x*(c+g), y*(c+g)+16, c, "off" if n == 0 else "on", .5 if n == 0 else op))
    flat = [n for w in D["weeks"] for n in w]
    cur = best = run = 0
    for n in flat:
        run = run+1 if n else 0; best = max(best, run)
    for n in reversed(flat):
        if n: cur += 1
        else: break
    body.append(f'<text x="0" y="10">{D["total"]} contributions this year · current streak {cur}d · longest {best}d</text>')
    (OUT/"streak.svg").write_text(svg(len(wk)*(c+g), 7*(c+g)+20, "".join(body)))

if __name__ == "__main__":
    D = load()
    name_svg(); portrait_svg(); stats_svg(D); langs_svg(D); streak_svg(D)
    print("assets updated", datetime.date.today())
