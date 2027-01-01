"""Do IPL captains make a different toss choice in playoffs? Compares playoff and league matches from the same seasons."""
import json, urllib.request, zipfile
import numpy as np, pandas as pd
from settings import RAW, DOCS
URL, FILE, ROUNDS = "https://cricsheet.org/downloads/ipl_json.zip", RAW / "ipl_json.zip", 20000

def read(path=FILE):
    """One row per match. Cricsheet gives playoff matches a stage, such as Qualifier 1 or Final."""
    rows = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.endswith(".json"): continue
            info = json.loads(z.read(name))["info"]; result = info.get("outcome", {}); winner = result.get("winner") or result.get("eliminator")
            rows.append(dict(season=int(str(info["dates"][0])[:4]), playoff="stage" in info["event"], field=float(info["toss"]["decision"] == "field"), won=np.nan if winner is None else float(winner == info["toss"]["winner"])))
    return pd.DataFrame(rows)

def share(x):
    """Percentage with a 95% Wilson range."""
    n, p, z = len(x), x.mean(), 1.96; mid, half = (p + z * z / 2 / n) / (1 + z * z / n), z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
    return [round(100 * float(v), 1) for v in (p, mid - half, mid + half)] + [n]

def compare(d, column, rounds=ROUNDS, seed=7):
    """Shuffle which matches count as playoffs inside each season, so the change in habits over the years cannot explain a gap."""
    d, rng = d[d[column].notna()], np.random.default_rng(seed); drawn = np.zeros(rounds); expected = league = 0.0; n = int(d.playoff.sum())
    for _, s in d.groupby("season"):
        v, k = s[column].to_numpy(), int(s.playoff.sum())
        if k == 0: continue
        drawn += v[np.argsort(rng.random((rounds, len(v))), axis=1)[:, :k]].sum(axis=1); expected += v.mean() * k; league += s[column][~s.playoff].mean() * k
    seen = d[column][d.playoff].sum()
    return dict(playoffs=share(d[column][d.playoff]), league=share(d[column][~d.playoff]), gap=round(100 * (seen - league) / n, 1), p=round(float((np.abs(drawn - expected) >= abs(seen - expected) - 1e-9).mean()), 2))

def main():
    if not FILE.exists(): RAW.mkdir(exist_ok=True); FILE.write_bytes(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read())
    d = read(); old, new = (d[~d.playoff & d.season.between(a, b)].field for a, b in ((2008, 2015), (2016, 2026)))
    out = dict(seasons=[int(d.season.min()), int(d.season.max())], field=compare(d, "field"), won=compare(d, "won"), league_then=share(old)[0], league_now=share(new)[0])
    (DOCS / "playoffs.js").write_text("const PLAYOFFS=" + json.dumps(out, separators=(",", ":")) + ";", encoding="utf-8"); print(out)
if __name__ == "__main__": main()
