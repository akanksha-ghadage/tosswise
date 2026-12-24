"""Turn the scored matches into the small data file the web page reads."""
import json, pathlib, sys
import numpy as np, pandas as pd
from settings import WORK, DOCS, TEST_FROM
NAMES = dict(ipl="Indian Premier League", bbl="Big Bash League", bpl="Bangladesh Premier League", cpl="Caribbean Premier League", ctc="CSA T20 Challenge", hnd="The Hundred", ilt="International League T20", lpl="Lanka Premier League", mlc="Major League Cricket", ntb="T20 Blast", psl="Pakistan Super League", sat="SA20", sma="Syed Mushtaq Ali Trophy", ssm="Super Smash", wbb="Women's Big Bash League", wpl="Women's Premier League", wsl="Women's Cricket Super League")
def label(lg):
    c, g = lg.rsplit("_", 1)
    if c == "t20i": return f"T20 internationals ({'men' if g == 'male' else 'women'})"
    return NAMES[c] + (f" ({'men' if g == 'male' else 'women'})" if c in ("hnd", "ssm") else "")
def main():
    T = pd.read_pickle(WORK / "scored.pkl"); _, KL, KG = T.attrs["settings"]; T["agree"] = (T.p > .5) == T.field; Z = T[T.date.dt.year >= TEST_FROM]; pc = lambda x: round(100 * float(x.mean()), 1); se = lambda x: round(196 * float(x.std(ddof=0)) / np.sqrt(len(x)), 1)
    leagues = []
    for lg, a in T.groupby("lg"):
        g = a.gender.iloc[0]; G = T[T.gender == g]; pg = (G.chase.sum() + 50) / (len(G) + 100); pl = (a.chase.sum() + KL * pg) / (len(a) + KL); rows = []
        for gr, v in G[G.ground.isin(a.ground.unique())].groupby("ground"):
            if len(v) < 10: continue
            p = (v.chase.sum() + KG * pl) / (len(v) + KG); rows.append([gr, len(v), int(v.chase.sum()), round(100 * p, 1), round(164.5 * float(np.sqrt(p * (1 - p) / (len(v) + KG))), 1), round(100 * float(v.field.mean()))])
        if rows: leagues.append(dict(name=label(lg), women=g == "female", n=len(a), p=round(100 * pl, 1), last=str(a.date.max().date()), grounds=sorted(rows, key=lambda r: -r[1])))
    leagues.sort(key=lambda l: (not l["name"].startswith("Indian"), -l["n"])); e = (Z.p - .5).abs(); bands = []
    for nm, m in (("Too close to call (under 2 points)", e < .02), ("Small lean (2 to 4 points)", (e >= .02) & (e < .04)), ("Clear edge (4 points or more)", e >= .04)):
        z = Z[m]; A, B = z.tw[z.agree], z.tw[~z.agree]; bands.append(dict(name=nm, n=len(z), followed=[pc(A), se(A), len(A)], against=[pc(B), se(B), len(B)]))
    lean = Z[(e >= .02) & (Z.gender == "male")]; teams = []
    for t, z in lean.groupby("toss"):
        if len(z) >= 40: teams.append([t, len(z), round(100 * float((~z.agree).mean()))])
    q = Z[(e >= .04)].sample(80, random_state=2027); replay = [dict(d=str(r.date.date()), lg=label(r.lg), g=r.ground, a=r.toss, b=r.t2 if r.toss == r.t1 else r.t1, rule="field" if r.p > .5 else "bat", p=round(100 * max(r.p, 1 - r.p), 1), cap=r.choice, won=bool(r.tw)) for r in q.itertuples()]
    A, B = Z.tw[Z.agree], Z.tw[~Z.agree]
    out = dict(updated=str(T.date.max().date()), matches=len(T), tosswin=[pc(T.tw), se(T.tw)], test=dict(n=len(Z), captains=pc(Z.tw), followed=[pc(A), se(A)], against=[pc(B), se(B)], share=round(100 * float((~Z.agree).mean()))), bands=bands, teams=sorted(teams, key=lambda r: -r[2]), replay=replay, checks=json.loads((WORK / "checks.json").read_text()), leagues=leagues)
    (DOCS / "data.js").write_text("const DATA=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8"); print({k: v for k, v in out.items() if k not in ("leagues", "replay", "teams")}); print(len(teams), out["teams"][:4], out["teams"][-4:], [(l["name"], len(l["grounds"])) for l in leagues]); print(sum(r["cap"] == r["rule"] for r in replay), sum(r["rule"] == "bat" for r in replay))
if __name__ == "__main__": main()
