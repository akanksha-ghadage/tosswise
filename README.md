# TossWise

**Should you bat or field first?** A T20 toss tool that shows what past results at a ground support, and says so when they don't settle it.

**[Open the live tool](https://akanksha-ghadage.github.io/tosswise/)**

Winning the toss lets a captain choose, but in 13,587 T20 matches the toss winner won only 50.9% of the time. TossWise looks at which grounds favour the chasing team and tests that advice on matches it had not seen.

## What I found (10,216 matches, 2019 to 2026)

| Toss winner's choice | Matches won |
|---|---|
| Same as the rule | 52.1% |
| Opposite of the rule | 48.5% |
| Same as the rule, clear edge (4+ points) | 55.1% |
| Opposite of the rule, clear edge (4+ points) | 45.1% |

Captains went against the rule in 41% of tosses. After adjusting for team strength, the gap was 3.3 points (p = 0.0007).

## How it works

1. A coin decides who chooses, so the toss winner is not usually the stronger team. That makes the comparison fair.
2. For each ground, the rule counts how often the chasing team won. Small samples are pulled towards the competition's average, and each competition towards the overall average.
3. The three settings were picked on 2012 to 2018 matches. Every result above comes from 2019 onwards, and each match is scored using only earlier days.

## Limits

- The rule does not see the pitch, dew, weather or team news.
- It is unproven in women's matches and when it says to bat first.
- The gap was close to zero in 2024 and 2025.
- Across all matches, following the rule every time would have gained 1.2 points, and the 95% range just reaches zero.
- A captain who ignores the rule may know something the data does not, so this is evidence, not proof of cause.

## Run it

The page is plain HTML and JavaScript. Open `docs/index.html`, or serve the folder:

```
python -m http.server --directory docs
```

To rebuild the numbers from the raw data (about a minute after the download):

```
pip install -r requirements.txt
python src/download.py
python src/load.py
python src/rule.py
python src/check.py
python src/export.py
python -m pytest tests
```

| File | What it does |
|---|---|
| `src/load.py` | Reads the match files into one table |
| `src/rule.py` | Gives each match a chasing chance from earlier matches only |
| `src/check.py` | Tests the finding against team strength, chance, single grounds and years |
| `src/export.py` | Writes the data the page reads |
| `tests/` | Checks that the rule never sees future or same-day results |

## Data and licence

Match data comes from [Cricsheet](https://cricsheet.org) under the [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/). The raw files are not copied here. The code is under the MIT licence.

Built by Akanksha Ghadage.
