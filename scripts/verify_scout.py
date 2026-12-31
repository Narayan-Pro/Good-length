"""Independent check of scout_players.json. Shares no code with scout_scores.py."""
import json, glob, collections as C
S={"2021","2022","2023","2024","2025","2026"}
rows=[];kinds=C.Counter();ids=C.defaultdict(set);mt=C.Counter();seen=C.Counter();badtot=0;xk=C.Counter();flags=C.Counter()
for f in glob.glob("[0-9]*.json"):
    m=json.load(open(f));I=m["info"];s=str(I["season"])
    if s not in S: continue
    mt[s]+=1;seen[(I["dates"][0],tuple(sorted(I["teams"])),I["event"].get("match_number"),I["event"].get("stage"))]+=1
    for n,i in I["registry"]["people"].items(): ids[n].add(i)
    flags[(s,I["outcome"].get("result"),I["outcome"].get("method"))]+=1
    for k,inn in enumerate(m["innings"]):
        if inn.get("super_over"): flags["super"]+=1;continue
        for o in inn["overs"]:
            for d in o["deliveries"]:
                e=d.get("extras",{});xk.update(e.keys())
                if d["runs"]["batter"]+sum(e.values())!=d["runs"]["total"]: badtot+=1
                W=d.get("wickets",[])
                for w in W: kinds[w["kind"]]+=1
                rows.append((s,f,k,o["over"],d["batter"],d["bowler"],d["runs"]["batter"],e,W))
print("matches",dict(sorted(mt.items())),"duplicates",[k for k,v in seen.items() if v>1],"deliveries",len(rows),"bad totals",badtot)
print("dismissals",dict(kinds));print("extras",dict(xk));print("results",{str(k):v for k,v in flags.items() if k=="super" or k[1] or k[2]})
P=json.load(open("scout_players.json"));names={p["name"] for p in P}
print("one name, many ids",{n:v for n,v in ids.items() if len(v)>1 and n in names})
inv=C.defaultdict(set)
for n,v in ids.items():
    for i in v: inv[i].add(n)
print("one id, many names",[v for v in inv.values() if len(v)>1 and v&names])
def season(n,s):
    r=sum(x[6] for x in rows if x[0]==s and x[4]==n);w=sum(1 for x in rows if x[0]==s and x[5]==n for y in x[8] if y["kind"] not in("run out","retired hurt","retired out","retired not out","obstructing the field"))
    return r,w
for n,s in[("V Kohli","2024"),("V Kohli","2025"),("B Sai Sudharsan","2025"),("SA Yadav","2025"),("Shubman Gill","2023"),("JC Buttler","2022"),("Abhishek Sharma","2024"),("SV Samson","2024"),("HV Patel","2024"),("M Prasidh Krishna","2025"),("JJ Bumrah","2024"),("YS Chahal","2022"),("HV Patel","2021"),("Mohammed Shami","2023")]: print(n,s,"runs,wkts",season(n,s))
# raw totals, all players and phases, 2024-26
ph=lambda o:"1-6" if o<6 else "7-10" if o<10 else "11-15" if o<15 else "16-20"
base=C.defaultdict(lambda:[0,0,0,0]);bat=C.defaultdict(C.Counter);bw=C.defaultdict(C.Counter);R=[x for x in rows if x[0]>="2024"]
for s,f,k,o,b,w,r,e,W in R:
    for q in("all",ph(o)):
        z=base[f,q];ff=0 if "wides" in e else 1;l=0 if "wides" in e or "noballs" in e else 1;c=r+e.get("wides",0)+e.get("noballs",0)
        z[0]+=r;z[1]+=ff;z[2]+=c;z[3]+=l
        a=bat[b,q];a["r"]+=r;a["b"]+=ff;a["d"]+=ff*(r==0);a["B",f]+=ff
        a=bw[w,q];a["r"]+=c;a["b"]+=l;a["d"]+=l*(c==0);a["B",f]+=l;a["w"]+=sum(y["kind"] in("bowled","caught","lbw","stumped","caught and bowled","hit wicket") for y in W)
n=bad=0
for p in P:
    for role,T,i,j in(("bat",bat,0,1),("bowl",bw,2,3)):
        if role not in p: continue
        for q,a in[("all",p[role]["all"]),*p[role]["ph"].items()]:
            t=T[p["name"],q];x=sum(v*base[k[1],q][i]/base[k[1],q][j] for k,v in t.items() if isinstance(k,tuple));n+=1
            ok=t["r"]==a["r"] and t["b"]==a["b"] and t["d"]==a["d"] and abs(x-a["x"])<=.0501 and(role=="bat" or t["w"]==a["w"])
            if not ok: bad+=1;print("DIFF",p["name"],role,q,dict(r=t["r"],b=t["b"],d=t["d"],w=t["w"],x=x),a)
print("rows compared",n,"different",bad)
