"""Over-by-over numbers and match list for each player on the T20 International site. 2024 to 2026.

Same matches and counting rules as t20i_scores.py: a wide is not a ball faced; a no-ball or wide is not a
legal ball; byes and leg byes are not charged to the bowler; run outs are not bowler wickets.
Super overs are not included. One player id = one name.
Writes t20i_overs.json: {avg:{bat,bowl}, p:{name:{bat:{ov,inn}, bowl:{ov,inn}}}}
  bat ov  [runs, balls] per over      bat inn  [date, opponent, runs, balls, out]
  bowl ov [runs, balls, wkts] per over bowl inn [date, opponent, legal balls, runs, wickets]
"""
import json, glob
from collections import defaultdict
P = json.load(open("t20i_players.json")); NEED = {p["name"]: p for p in P}
BW = {"bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket"}
AB = {"India":"IND","Australia":"AUS","England":"ENG","New Zealand":"NZ","South Africa":"SA","Pakistan":"PAK","Sri Lanka":"SL","West Indies":"WI","Bangladesh":"BAN","Zimbabwe":"ZIM","Ireland":"IRE"}
FILES = [p for p in sorted(glob.glob("[0-9]*.json")) for i in [json.load(open(p))["info"]] if "2021" <= i["dates"][0][:4] <= "2026" and set(i["teams"]) <= set(AB)]
CANON = {}
for path in FILES:
    for n, i in json.load(open(path))["info"]["registry"]["people"].items():
        if i not in CANON or len(n) < len(CANON[i]): CANON[i] = n
bo = defaultdict(lambda: [[0, 0] for _ in range(20)]); wo = defaultdict(lambda: [[0, 0, 0] for _ in range(20)])
bi, wi = defaultdict(list), defaultdict(list)
ab = [[0, 0] for _ in range(20)]; aw = [[0, 0] for _ in range(20)]
for path in FILES:
    m = json.load(open(path)); info = m["info"]; date = info["dates"][0]
    if date[:4] not in ("2024", "2025", "2026"): continue
    cn = lambda n: CANON.get(info["registry"]["people"][n], n)
    for inn in m["innings"]:
        if inn.get("super_over"): continue
        bt = inn["team"]; ft = [t for t in info["teams"] if t != bt][0]
        B = defaultdict(lambda: [0, 0, 0]); W = defaultdict(lambda: [0, 0, 0])
        for o in inn["overs"]:
            n = o["over"]
            for d in o["deliveries"]:
                e = d.get("extras", {}); r = d["runs"]["batter"]; a = cn(d["batter"]); w = cn(d["bowler"])
                wide = "wides" in e; legal = not wide and "noballs" not in e
                c = d["runs"]["total"] - e.get("byes", 0) - e.get("legbyes", 0) - e.get("penalty", 0)
                B[a][0] += r; bo[a][n][0] += r; ab[n][0] += r; cn(d["non_striker"]); B[cn(d["non_striker"])]
                if not wide: B[a][1] += 1; bo[a][n][1] += 1; ab[n][1] += 1
                W[w][0] += legal; W[w][1] += c; wo[w][n][0] += c; wo[w][n][1] += legal; aw[n][0] += c; aw[n][1] += legal
                for k in d.get("wickets", []):
                    if k["kind"] not in ("retired hurt", "retired not out"): B[cn(k["player_out"])][2] = 1
                    if k["kind"] in BW: W[w][2] += 1; wo[w][n][2] += 1
        for n, v in B.items(): bi[n].append([date, AB[ft], *v])
        for n, v in W.items(): wi[n].append([date, AB[bt], *v])
out = {}; bad = 0
for n, p in NEED.items():
    q = out[n] = {}
    for k, ov, li in (("bat", bo, bi), ("bowl", wo, wi)):
        if k not in p: continue
        q[k] = {"ov": ov[n], "inn": li[n]}; t = p[k]["all"]
        R = sum(x[0] for x in ov[n]); L = sum(x[1] for x in ov[n])
        w = sum(x[4] for x in li[n]); ok = (R, L, w) == (t["r"], t["b"], t["w"])
        if not ok or (k == "bat" and sum(1 for x in li[n] if x[3] or x[4] or 1) != t["n"]) : bad += not ok; print(n, k, (R, L, w, len(li[n])), (t["r"], t["b"], t["w"], t["n"]))
json.dump({"avg": {"bat": ab, "bowl": aw}, "p": out}, open("t20i_overs.json", "w"), separators=(",", ":"))
print("players", len(out), "different totals", bad)
