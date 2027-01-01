import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import numpy as np, pandas as pd
from playoffs import compare
from settings import DOCS
def fake(boost=0.0, seed=3):
    r = np.random.default_rng(seed); d = pd.DataFrame(dict(season=np.repeat(range(20), 60), playoff=np.tile(np.arange(60) < 8, 20))); d["field"] = (r.random(len(d)) < np.where(d.season < 10, .4, .8) + np.where(d.playoff, boost, 0)).astype(float); return d
def test_finds_a_real_change():
    assert compare(fake(-.3), "field", 2000)["p"] < .01
def test_change_over_the_years_is_not_counted():
    d = fake(); late = d[(d.season >= 10) | ~d.playoff]; x = compare(late, "field", 2000); assert x["playoffs"][0] - x["league"][0] > 10 and abs(x["gap"]) < 10
def test_page_data_is_sane():
    d = json.loads((DOCS / "playoffs.js").read_text(encoding="utf-8")[len("const PLAYOFFS="):-1]); f = d["field"]; assert f["playoffs"][3] >= 74 and f["league"][3] > 1000 and all(x[1] < x[0] < x[2] for x in (f["playoffs"], f["league"]))
