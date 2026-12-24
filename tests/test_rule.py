import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import numpy as np, pandas as pd
from rule import walk, prepare
from settings import DOCS
def fake(n=600, seed=1):
    r = np.random.default_rng(seed); return pd.DataFrame(dict(day=np.sort(r.integers(0, 900, n)), lg="a_male", ground=r.choice(list("XYZ"), n), gender="male", chase=r.integers(0, 2, n).astype(float)))
def test_never_sees_the_future():
    T = fake(); a = walk(T, 8, 100, 25); U = T.copy(); later = U.day > 450; U.loc[later, "chase"] = 1 - U.chase[later]; b = walk(U, 8, 100, 25); assert np.array_equal(a[~later], b[~later]) and not np.array_equal(a[later], b[later])
def test_same_day_results_are_hidden():
    T = pd.DataFrame(dict(day=[0, 0, 0], lg="a_male", ground="X", gender="male", chase=[1., 1., 0.])); assert np.allclose(walk(T, 8, 100, 25), .5)
def test_finds_a_real_chasing_ground():
    T = fake(4000); r = np.random.default_rng(2); x = T.ground == "X"; T.loc[x, "chase"] = (r.random(x.sum()) < .65).astype(float); p = walk(T, 50, 300, 60)[-200:]; g = T.ground[-200:]; assert p[g == "X"].mean() > .58 and abs(p[g == "Y"].mean() - .5) < .06
def test_renamed_grounds_are_joined():
    D = pd.DataFrame(dict(id=["1", "2"], toss="A", winner="A", unc=None, bat2="A", venue=["Feroz Shah Kotla, Delhi", "Arun Jaitley Stadium"], city="Delhi", comp="ipl", gender="male", choice="field", date=pd.to_datetime(["2018-01-01", "2020-01-01"]))); assert prepare(D).ground.nunique() == 1
def test_page_data_is_sane():
    d = json.loads((DOCS / "data.js").read_text(encoding="utf-8")[len("const DATA="):-1]); g = [x for l in d["leagues"] for x in l["grounds"]]; assert len(g) > 300 and all(x[1] >= 10 and 0 <= x[2] <= x[1] and 30 < x[3] < 70 for x in g) and len(d["replay"]) == 80
