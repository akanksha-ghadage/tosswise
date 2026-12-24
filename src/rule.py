"""The rule. For every match it gives the chance that the chasing team wins, using only matches from earlier days."""
import itertools, concurrent.futures as cf
import numpy as np, pandas as pd
from settings import WORK, RENAMED, SHARED, TUNE, TEST_FROM
def prepare(D):
    T = D[D.toss.notna() & D.winner.notna() & D.unc.isna() & D.bat2.notna()].copy()
    b = T.venue.fillna("?").str.split(",").str[0].str.replace(".", "", regex=False).str.strip(); b = pd.Series(np.where(b.isin(SHARED), b + " " + T.city.fillna(""), b), index=T.index).str.strip(); T["ground"] = b.replace(RENAMED)
    T["lg"] = np.where(T.comp == "t20s", "t20i_" + T.gender, T.comp + "_" + T.gender); T["chase"] = (T.winner == T.bat2).astype(float); T["tw"] = (T.toss == T.winner).astype(float); T["field"] = T.choice == "field"
    T = T.sort_values(["date", "id"]).reset_index(drop=True); T["day"] = (T.date - T.date.min()).dt.days; return T
def walk(T, half_life, kl, kg):
    """kl pulls a competition towards the overall average; kg pulls a ground towards its competition."""
    lam = 0.5 ** (1 / (half_life * 365)); S = {}; out = np.empty(len(T)); day, lg, gr, ge, ch = (T[c].to_numpy() for c in ("day", "lg", "ground", "gender", "chase"))
    def get(k, d): n, w, t = S.get(k, (0., 0., d)); f = lam ** (d - t); return n * f, w * f
    i = 0
    while i < len(T):
        j = i
        while j < len(T) and day[j] == day[i]: j += 1
        for q in range(i, j):                       # first predict the whole day ...
            n, w = get(("g", ge[q]), day[q]); p = (w + 50) / (n + 100); n, w = get(("l", lg[q]), day[q]); p = (w + kl * p) / (n + kl); n, w = get(("v", gr[q], ge[q]), day[q]); out[q] = (w + kg * p) / (n + kg)
        for q in range(i, j):                       # ... then learn from it
            for k in (("g", ge[q]), ("l", lg[q]), ("v", gr[q], ge[q])): n, w = get(k, day[q]); S[k] = (n + 1, w + ch[q], day[q])
        i = j
    return out
def loss(T, p, lo, hi): m = T.date.dt.year.between(lo, hi).to_numpy(); c = T.chase.to_numpy()[m]; p = p[m]; return -np.mean(c * np.log(p) + (1 - c) * np.log(1 - p))
def job(a): return a[1:], walk(*a)
if __name__ == "__main__":
    T = prepare(pd.read_pickle(WORK / "matches.pkl")); grid = [(T, *g) for g in itertools.product((2, 4, 8, 50), (30, 100, 300), (10, 25, 60, 150))]
    with cf.ProcessPoolExecutor(6) as ex: R = list(ex.map(job, grid))
    best, T["p"] = min(R, key=lambda r: loss(T, r[1], *TUNE)); T.attrs["settings"] = best; T.to_pickle(WORK / "scored.pkl"); print("settings", best, "| loss on unseen years", round(loss(T, T.p.to_numpy(), TEST_FROM, 2100), 5), "| coin", round(float(np.log(2)), 5), "|", len(T), "matches")
