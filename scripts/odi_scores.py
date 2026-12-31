"""Scores out of 100 for One-Day Internationals (ODIs). Men's matches, January 2021 to December 2026.

Matches: only between the 11 teams in TEAMS. Afghanistan is not here: Cricsheet withholds its matches.
Phases: overs 1-10, 11-40, 41-50.
Phase score = weighted mean of percentile ranks against the qualified players of that phase
  Batter: batting average vs expected 50%, strike rate vs expected 35%, dot-ball % 15%
  Bowler: economy vs expected 40%, wickets per match 40%, dot-ball % 20%
  Qualified in a phase: 80+ balls.
Expected rate = average of the same phase in the same match (both teams) x a team-strength factor.
  The factor comes from one fit over all innings: log(runs per ball) = year + match + batting team + bowling team.
Expected average = his expected runs / his expected dismissals. Expected dismissals = his balls in the phase x the
  dismissals per ball of all batters in that phase, over all matches. One average dismissal is added
  to every batter (its runs and its wicket), so a batter with few dismissals does not get an extreme value.
Base score = mean of his phase results (phases with 30+ balls), weighted by his balls in each phase.
Role score = rank of the base score among rated players with the same role, 1-99
  (batters 250+ balls, bowlers 300+). Batter role = median batting position: 1-3 top, 4-5 middle, 6+ finisher.
  Bowler role = the part of the innings where he bowls most compared with all bowlers.
All-rounder = rated in both, with at least 20% of his balls in each.
Form = the role score again, from the 2025 and 2026 balls only. Trend = compared with 2021 to 2024.
Confidence comes from the number of balls and never changes a score.
"""
import json, glob, bisect, math
from collections import defaultdict

TEAMS = {"India", "Australia", "England", "New Zealand", "South Africa", "Pakistan", "Sri Lanka", "West Indies", "Bangladesh", "Zimbabwe", "Ireland"}
RATED = ("2021", "2022", "2023", "2024", "2025", "2026"); SEASONS = RATED
PH = ("1-10", "11-40", "41-50")
phase = lambda o: PH[0] if o <= 9 else PH[1] if o <= 39 else PH[2]
BW = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
W = {"bat": (.5, .35, .15), "bowl": (.4, .4, .2)}
MIN_PH, MIN_PART, MIN_ALL = 80, 30, {"bat": 250, "bowl": 300}
CONF = {"bat": (1000, 500), "bowl": (1200, 600)}
MIN_VEN = {"bat": 100, "bowl": 120}

def venue(info):
    v = info["venue"].split(",")[0]; c = info.get("city", "")
    for key, short in (("Andhra", "Visakhapatnam"), ("Bharat Ratna", "Ekana, Lucknow"), ("Bir Sreshtho", "Chattogram"), ("Zahur Ahmed", "Chattogram"), ("Central Broward", "Lauderhill, Florida"), ("Himachal", "Dharamsala"),
                       ("Saurashtra", "Rajkot"), ("Hnry", "Wellington"), ("Sky", "Wellington"), ("Darren Sammy", "Gros Islet, St Lucia"), ("Brian Lara", "Tarouba, Trinidad"), ("Shere Bangla", "Mirpur, Dhaka"), ("Nassau", "New York"), ("Coolidge", "Coolidge, Antigua")):
        if v.startswith(key): return short
    v = v.replace(" International", "").replace(" Stadium", "").replace(" Cricket", "").replace(" Ground", "")
    return v if not c or c in v else f"{v}, {c}"
FILES = []
for path in sorted(glob.glob("[0-9]*.json")):
    info = json.load(open(path))["info"]
    if info["dates"][0][:4] in SEASONS and set(info["teams"]) <= TEAMS: FILES.append(path)

def strength(files):
    """Fit of log(runs per ball) = year + match + batting team + bowling team, weighted by balls.
    The match effect is shrunk, not free. A free one cannot separate good batting from weak bowling, because
    each match has only two innings. The shrink comes from the data: how alike the two innings of a match are."""
    rows = []
    for m, path in enumerate(files):
        d = json.load(open(path))
        for inn in d["innings"]:
            if inn.get("super_over"): continue
            run = ball = 0
            for o in inn["overs"]:
                for b in o["deliveries"]:
                    e = b.get("extras", {}); run += b["runs"]["total"]; ball += "wides" not in e and "noballs" not in e
            if ball >= 90: rows.append((d["info"]["dates"][0][:4], m, inn["team"], [t for t in d["info"]["teams"] if t != inn["team"]][0], math.log(max(run, 1) / ball), ball))
    R = [0, 500.0, 600.0, 600.0]                 # year, match, batting team, bowling team
    for turn in range(4):
        fx = [defaultdict(float) for _ in R]
        for _ in range(300):
            for k in range(4):
                num, den = defaultdict(float), defaultdict(float)
                for q in rows:
                    num[q[k]] += q[5] * (q[4] - sum(fx[z][q[z]] for z in range(4) if z != k)); den[q[k]] += q[5]
                for z in den: fx[k][z] = num[z] / (den[z] + R[k])
                if k > 1:
                    a = sum(fx[k].values()) / len(fx[k])
                    for z in fx[k]: fx[k][z] -= a
        res_, pair = [q[4] - fx[0][q[0]] - fx[2][q[2]] - fx[3][q[3]] for q in rows], defaultdict(list)
        for q, e in zip(rows, res_): pair[q[1]].append(e)
        two = [v for v in pair.values() if len(v) == 2]
        cov = max(sum(a * b for a, b in two) / len(two), 1e-4); var = sum(a * a + b * b for a, b in two) / 2 / len(two)
        R[1] = (var - cov) / cov * sum(q[5] for q in rows) / len(rows)
    INFO.update(innings=len(rows), likeness=round(cov / var, 2), match_shrink=round(R[1]))
    return dict(fx[2]), dict(fx[3])
INFO = {}
BAT, BOW = strength([p for p in FILES if json.load(open(p))["info"]["dates"][0][:4] in RATED])
def factor(role, a, b):      # a bats, b bowls; the average of the match already holds half of both teams' strength
    half = (BAT[a] + BAT[b] + BOW[a] + BOW[b]) / 2
    return math.exp((BOW[b] if role == "bat" else BAT[a]) - half)

# r runs, b balls, x expected runs, d dots, w outs or wickets, n innings
new = lambda: dict(r=0, b=0, x=0.0, d=0, w=0, n=0, xo=0.0)
A = {"bat": defaultdict(new), "bowl": defaultdict(new)}
CANON = {}
OUT = {p: [0, 0] for p in PH}           # dismissals and balls faced, all batters, for the expected average
for path in FILES:
    for inn in json.load(open(path))["innings"]:
        if inn.get("super_over"): continue
        for ov in inn["overs"]:
            for d in ov["deliveries"]:
                OUT[phase(ov["over"])][1] += "wides" not in d.get("extras", {})
                OUT[phase(ov["over"])][0] += sum(w["kind"] not in ("retired hurt", "retired not out") for w in d.get("wickets", []))
for path in FILES:
    for n, i in json.load(open(path))["info"]["registry"]["people"].items():
        if i not in CANON or len(n) < len(CANON[i]): CANON[i] = n
pos = defaultdict(list); played = defaultdict(set)
last, team = {}, {}; hs = defaultdict(int); fifty = defaultdict(int); four6 = defaultdict(int)
for path in FILES:
    m = json.load(open(path)); info = m["info"]; date, ven = info["dates"][0], venue(info); s = date[:4]
    tot = {"bat": defaultdict(lambda: [0, 0]), "bowl": defaultdict(lambda: [0, 0])}
    st = {"bat": defaultdict(new), "bowl": defaultdict(new)}; side = {}
    cn = lambda n: CANON.get(info["registry"]["people"][n], n)      # one id = one name
    tm = {}
    for i, inn in enumerate(m["innings"]):
        if inn.get("super_over"): continue
        order = []; 
        bt = inn["team"]; other = [t for t in info["teams"] if t != bt][0]; side[i] = (bt, other)
        for ov in inn["overs"]:
            p = phase(ov["over"])
            for d in ov["deliveries"]:
                d = dict(d, batter=cn(d["batter"]), bowler=cn(d["bowler"]), non_striker=cn(d["non_striker"]))
                for z in (d["batter"], d["non_striker"]):
                    if z not in order: order.append(z)
                e = d.get("extras", {}); r = d["runs"]["batter"]; c = r + e.get("wides", 0) + e.get("noballs", 0)
                f = "wides" not in e; l = f and "noballs" not in e
                tm[d["batter"]] = bt; tm[d["bowler"]] = other
                for k in ("all", p):
                    for role, who, run, ball in (("bat", d["batter"], r, f), ("bowl", d["bowler"], c, l)):
                        tot[role][k][0] += run; tot[role][k][1] += ball
                        q = st[role][(i, who, k)]; q["r"] += run; q["b"] += ball; q["d"] += ball and run == 0
                    for w in d.get("wickets", []):
                        if w["kind"] not in ("retired hurt", "retired not out"): st["bat"][(i, cn(w["player_out"]), k)]["w"] += 1
                        if w["kind"] in BW: st["bowl"][(i, d["bowler"], k)]["w"] += 1
                if s in RATED and r in (4, 6): four6[d["batter"]] += 1
        if s in RATED:
            for z, n in enumerate(order, 1): pos[n].append(z)
    for role in A:
        for (i, who, k), q in st[role].items():
            if k != "all" and tot[role][k][1]:
                q["x"] = q["b"] * tot[role][k][0] / tot[role][k][1] * factor(role, *side[i]); q["xo"] = q["b"] * OUT[k][0] / OUT[k][1]
                z = st[role][(i, who, "all")]; z["x"] += q["x"]; z["xo"] += q["xo"]        # all overs = sum of his phases
        for (i, who, k), q in st[role].items():
            q["n"] = 1 if (q["b"] if role == "bat" else 1) else 0
            keys = [("season", s, k)] + ([("rated", k)] if s in RATED else []) + ([("venue", ven)] if k == "all" else [])
            for key in keys:
                a = A[role][(who, key)]
                for z in a: a[z] += q[z]
            if role == "bat" and k == "all" and s in RATED:
                hs[who] = max(hs[who], q["r"]); fifty[who] += q["r"] >= 50
    for who, t in tm.items():
        if s in RATED: played[who].add(path)
        if date >= last.get(who, ""): last[who] = date; team[who] = t

def parts(role, a):      # higher is always better
    if role == "bat":
        m = a["x"] / a["xo"]               # his expected average
        return ((a["r"] + m) / (a["w"] + 1) / m, a["r"] / a["x"], -a["d"] / a["b"])
    return (-a["r"] / a["x"] if a["x"] else 0, a["w"] / max(a["n"], 1), a["d"] / a["b"])
clip = lambda v: max(1, min(99, int(round(v, 6) + .5)))   # half rounds up, as in Excel
def role_of(role, n):
    if role == "bat":
        q = sorted(pos[n]); med = (q[(len(q) - 1) // 2] + q[len(q) // 2]) / 2
        return "top" if med < 4 else "mid" if med < 6 else "end"
    b = lambda p: A["bowl"].get((n, ("rated", p)), {}).get("b", 0)
    tot = {p: sum(a["b"] for (w, k), a in A["bowl"].items() if k == ("rated", p)) for p in PH} if not TOT else TOT
    TOT.update(tot)
    g = {"top": b(PH[0]) / tot[PH[0]], "mid": b(PH[1]) / tot[PH[1]], "end": b(PH[2]) / tot[PH[2]]}
    return max(g, key=g.get)
TOT = {}
def pct(pool, v):        # mid-rank percentile, 0-100
    return 100 * (bisect.bisect_left(pool, v) + bisect.bisect_right(pool, v)) / 2 / len(pool)

names = {w for w, k in A["bat"]} | {w for w, k in A["bowl"]}
res = defaultdict(dict); info_out = {}
for role in A:
    pools, sc = {}, defaultdict(dict)
    for p in PH:
        q = [parts(role, A[role][(n, ("rated", p))]) for n in names if (n, ("rated", p)) in A[role] and A[role][(n, ("rated", p))]["b"] >= MIN_PH]
        pools[p] = [sorted(c) for c in zip(*q)]; info_out[f"{role} {p}"] = len(q)
    for n in names:
        for p in PH:
            a = A[role].get((n, ("rated", p)))
            if a and a["b"] >= MIN_PART:
                pp = [pct(pl, v) for pl, v in zip(pools[p], parts(role, a))]
                sc[n][p] = (sum(w * v for w, v in zip(W[role], pp)), pp, a["b"])
    comb = {}
    for n in names:
        a = A[role].get((n, ("rated", "all")))
        if a and a["b"] >= MIN_ALL[role] and sc[n]:
            B = sum(v[2] for v in sc[n].values())
            comb[n] = (sum(v[0] * v[2] for v in sc[n].values()) / B, [sum(v[1][j] * v[2] for v in sc[n].values()) / B for j in range(3)])
    grp = {n: role_of(role, n) for n in comb}
    ranked = {g: sorted(comb[n][0] for n in comb if grp[n] == g) for g in ("top", "mid", "end")}
    info_out[role] = {g: len(v) for g, v in ranked.items()}
    for n, (raw, pm) in comb.items():
        a = A[role][(n, ("rated", "all"))]; hi, mid = CONF[role]
        def pack(a): return dict(n=a["n"], r=a["r"], b=a["b"], w=a["w"], x=round(a["x"], 4), d=a["d"], xo=round(a["xo"], 3))
        o = dict(join=round(raw, 1), jrank=1 + sum(v[0] > raw for v in comb.values()), jof=len(comb), score=clip(pct(ranked[grp[n]], raw)), role=grp[n], of=len(ranked[grp[n]]), rank=1 + sum(v > raw for v in ranked[grp[n]]), m=[round(v, 1) for v in pm], conf=2 if a["b"] >= hi else 1 if a["b"] >= mid else 0, all=pack(a), ph={})
        for p in PH:
            q = A[role].get((n, ("rated", p)))
            if q and q["b"]:
                o["ph"][p] = pack(q)
                if p in sc[n]: o["ph"][p]["ps"] = round(sc[n][p][0], 2); o["ph"][p]["m"] = [round(v, 1) for v in sc[n][p][1]]
                if q["b"] >= MIN_PH: o["ph"][p].update(score=clip(sc[n][p][0]), m=[round(v, 1) for v in sc[n][p][1]], ps=round(sc[n][p][0], 2))
        o["seasons"] = {s: pack(A[role][(n, ("season", s, "all"))]) for s in SEASONS if A[role].get((n, ("season", s, "all")), {}).get("b")}
        o["venues"] = {k[1]: pack(v) for (w, k), v in A[role].items() if w == n and k[0] == "venue" and v["b"] >= MIN_VEN[role]}
        if role == "bat": o.update(pos=sorted(pos[n])[len(pos[n]) // 2], hs=hs[n], fifty=fifty[n], bdry=four6[n])
        res[n][role] = o
for n, r in res.items():
    if "bat" in r and "bowl" in r:
        b, w = r["bat"]["all"], r["bowl"]["all"]; sh = b["b"] / (b["b"] + w["b"])
        if .2 <= sh <= .8:
            r["ar"] = dict(score=round(sh * r["bat"]["score"] + (1 - sh) * r["bowl"]["score"]), sh=round(sh, 4), games=len(played[n]),
                           net=round((b["r"] - b["x"] + w["x"] - w["r"]) / len(played[n]), 2), conf=min(r["bat"]["conf"], r["bowl"]["conf"]))
# Form: the same method with the 2025 and 2026 balls. Role is the main role.
# Phase pool: 40+ balls. Phase use: 30+ balls. Rated: batters 150+ balls, bowlers 180+ legal balls.
# Trend = form minus the same score from 2021 to 2024 (batters 250+, bowlers 300+ balls).
FORM_ALL, FORM_CONF, STEP = {"bat": 150, "bowl": 180}, {"bat": (500, 300), "bowl": (600, 360)}, 15
def period(role, seasons, min_ph, min_all):
    def agg(n, k):
        t = new()
        for s in seasons:
            for z, v in A[role].get((n, ("season", s, k)), {}).items(): t[z] += v
        return t
    ag = {(n, p): agg(n, p) for n in names for p in PH + ("all",)}
    raw, ph = {}, defaultdict(dict)
    for p in PH:
        q = [parts(role, ag[n, p]) for n in names if ag[n, p]["b"] >= min_ph]; pl = [sorted(c) for c in zip(*q)]
        for n in names:
            if ag[n, p]["b"] >= MIN_PART: ph[n][p] = (sum(w * pct(c, v) for w, c, v in zip(W[role], pl, parts(role, ag[n, p]))), ag[n, p]["b"])
    for n in names:
        if n in res and role in res[n] and ag[n, "all"]["b"] >= min_all and ph[n]:
            raw[n] = sum(v * b for v, b in ph[n].values()) / sum(b for _, b in ph[n].values())
    g = lambda n: sorted(raw[m] for m in raw if res[m][role]["role"] == res[n][role]["role"])
    return {n: dict(raw=raw[n], score=clip(pct(g(n), raw[n])), rank=1 + sum(v > raw[n] for v in g(n)), of=len(g(n)), a=ag[n, "all"], ph=ph[n]) for n in raw}
for role in A:
    now, old = period(role, ("2025", "2026"), 40, FORM_ALL[role]), period(role, ("2021", "2022", "2023", "2024"), MIN_PH, MIN_ALL[role])
    for n, f in now.items():
        a = f["a"]; hi, mid = FORM_CONF[role]; prev = old[n]["score"] if n in old else None
        res[n][role]["form"] = dict(score=f["score"], rank=f["rank"], of=f["of"], conf=2 if a["b"] >= hi else 1 if a["b"] >= mid else 0, prev=prev,
            tr="new" if prev is None else "up" if f["score"] - prev >= STEP else "down" if prev - f["score"] >= STEP else "same",
            all=dict(n=a["n"], r=a["r"], b=a["b"], w=a["w"], x=round(a["x"], 4), d=a["d"], xo=round(a["xo"], 3)), ps={p: [round(v, 1), b] for p, (v, b) in f["ph"].items()}, raw=round(f["raw"], 1))
for r in res.values():      # all-rounder form: both skills, weighted by his balls in 2026
    if "ar" in r and "form" in r["bat"] and "form" in r["bowl"]:
        x, y = r["bat"]["form"], r["bowl"]["form"]; t = x["all"]["b"] + y["all"]["b"]; sh = x["all"]["b"] / t
        sc = lambda k, u, v: round(sh * u[k] + (1 - sh) * v[k])
        prev = None if x["prev"] is None or y["prev"] is None else sc("prev", x, y); now = sc("score", x, y)
        r["ar"]["form"] = dict(score=now, sh=round(sh, 4), conf=min(x["conf"], y["conf"]), prev=prev, tr="new" if prev is None else "up" if now - prev >= STEP else "down" if prev - now >= STEP else "same")
ars = sorted((r["ar"]["score"] for r in res.values() if "ar" in r), reverse=True)
for r in res.values():
    if "ar" in r: r["ar"].update(rank=1 + ars.index(r["ar"]["score"]), of=len(ars))
FULL = json.load(open("player_names.json"))
out = [dict(name=n, full=FULL.get(n, n), team=team[n], last=last[n], **res[n]) for n in sorted(res)]
open("odi_players.json", "w").write("[\n" + ",\n".join(json.dumps(p, separators=(",", ":"), ensure_ascii=False) for p in out) + "\n]")
json.dump({**INFO, "outs": OUT, "batting": BAT, "bowling": BOW, "matches": len([p for p in FILES if json.load(open(p))["info"]["dates"][0][:4] in RATED])}, open("odi_teams.json", "w"), indent=1)
print(len(out), "players;", {k: v for k, v in info_out.items()})
