"""Try to break the finding: team strength, chance, single grounds, years."""
import json
import numpy as np, pandas as pd, statsmodels.api as sm
from settings import WORK, TEST_FROM
def run(T):
    T = T.copy(); T["agree"] = (T.p > .5) == T.field; R = {}; ed = np.empty(len(T))
    for i, (a, b, g, tw, w) in enumerate(zip(T.t1, T.t2, T.gender, T.toss, T.winner)):      # Elo rating before each match
        o = b if tw == a else a; x, y = R.get((tw, g), 1500), R.get((o, g), 1500); ed[i] = x - y; e = 1 / (1 + 10 ** ((y - x) / 400)); s = float(w == tw); R[(tw, g)] = x + 24 * (s - e); R[(o, g)] = y - 24 * (s - e)
    T["elo"] = ed / 100; Z = T[T.date.dt.year >= TEST_FROM]; gap = lambda z: 100 * (z.tw[z.agree].mean() - z.tw[~z.agree].mean()); se = lambda z: 196 * np.sqrt(z.tw[z.agree].var() / z.agree.sum() + z.tw[~z.agree].var() / (~z.agree).sum())
    m = sm.Logit(Z.tw, sm.add_constant(pd.DataFrame(dict(agree=Z.agree.astype(int), elo=Z.elo)))).fit(disp=0); X = np.c_[np.ones(len(Z)), np.ones(len(Z)), Z.elo]; X0 = X.copy(); X0[:, 1] = 0
    rng = np.random.default_rng(5); w, a = Z.tw.to_numpy(), Z.agree.to_numpy(); c = pd.factorize(Z.ground)[0]; k = c.max() + 1; s = np.array([np.bincount(c, v, k) for v in (w * a, a, w * ~a, ~a)]); q = rng.multinomial(k, np.ones(k) / k, 2000) @ s.T; b = np.quantile(100 * (q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3]), [.025, .975])
    d = np.where(Z.p > .5, Z.chase, 1 - Z.chase) - w; cut = dict(men=Z[Z.gender == "male"], women=Z[Z.gender == "female"], says_field=Z[Z.p > .5], says_bat=Z[Z.p <= .5], leagues=Z[Z.comp != "t20s"], internationals=Z[Z.comp == "t20s"], no_rain_rule=Z[Z.method.isna()])
    return dict(gap=round(gap(Z), 1), adjusted=round(100 * (m.predict(X).mean() - m.predict(X0).mean()), 1), p=round(float(m.pvalues["agree"]), 4), by_ground=[round(v, 1) for v in b], overall=[round(100 * d.mean(), 1), round(196 * d.std() / np.sqrt(len(d)), 1)], groups={n: [round(gap(z), 1), round(se(z), 1)] for n, z in cut.items()}, years={int(y): round(gap(z), 1) for y, z in Z.groupby(Z.date.dt.year)})
if __name__ == "__main__": r = run(pd.read_pickle(WORK / "scored.pkl")); (WORK / "checks.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r))
