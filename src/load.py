"""Read Cricsheet zips (never extracted) -> one row per match, plus innings totals."""
import zipfile, csv, io, sys, pathlib, concurrent.futures as cf, collections
import pandas as pd
from settings import RAW as R, WORK, FILES
def one(f):
    z = zipfile.ZipFile(f); names = set(z.namelist()); out = []
    for n in names:
        if not n.endswith("_info.csv"): continue
        d = collections.defaultdict(list)
        for r in csv.reader(io.TextIOWrapper(z.open(n), "utf-8")):
            if r and r[0] == "info" and len(r) >= 3 and r[1] not in ("player", "registry"): d[r[1]].append(r[2])
        g = lambda k: d[k][0] if d[k] else None
        m = dict(id=n[:-9], comp=f.stem, date=g("date"), gender=g("gender"), season=g("season"), event=g("event"), venue=g("venue"), city=g("city"), t1=d["team"][0] if d["team"] else None, t2=d["team"][1] if len(d["team"]) > 1 else None, toss=g("toss_winner"), choice=g("toss_decision"), winner=g("winner"), outcome=g("outcome"), method=g("method"), elim=g("eliminator"), unc=g("toss_uncontested"), days=len(d["date"]))
        b = n[:-9] + ".csv"
        if b in names:
            t = collections.OrderedDict()
            for r in csv.DictReader(io.TextIOWrapper(z.open(b), "utf-8")):
                i = r["innings"]
                if i not in t: t[i] = [r["batting_team"], 0, 0, 0]
                x = t[i]; x[1] += int(r["runs_off_bat"] or 0) + int(r["extras"] or 0); x[2] += bool(r["wicket_type"]) and r["wicket_type"] not in ("retired hurt", "retired not out"); x[3] += not (r["wides"] or r["noballs"])
            for i in "1234":
                if i in t: m.update({f"bat{i}": t[i][0], f"r{i}": t[i][1], f"w{i}": t[i][2], f"b{i}": t[i][3]})
        out.append(m)
    return out
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(6) as ex: rows = [m for x in ex.map(one, [R / f"{f}.zip" for f in FILES]) for m in x]
    D = pd.DataFrame(rows).drop_duplicates("id"); D["date"] = pd.to_datetime(D.date); WORK.mkdir(exist_ok=True); D.to_pickle(WORK / "matches.pkl"); print(D.shape); print(D.groupby("comp").agg(n=("id", "size"), first=("date", "min"), last=("date", "max")).to_string())
