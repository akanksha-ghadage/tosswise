"""Paths, renamed grounds, and the settings chosen on 2012-2018 matches only."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, WORK, DOCS = ROOT / "raw", ROOT / "work", ROOT / "docs"
FILES = "t20s ipl bbl bpl cpl psl ntb sat wbb wpl hnd ilt mlc lpl ctc ssm wsl sma".split()
TUNE, TEST_FROM = (2012, 2018), 2019
RENAMED = {"Feroz Shah Kotla": "Arun Jaitley Stadium", "Punjab Cricket Association Stadium": "Punjab Cricket Association IS Bindra Stadium", "Etihad Stadium": "Marvel Stadium", "Docklands Stadium": "Marvel Stadium", "Senwes Park": "JB Marks Oval", "Subrata Roy Sahara Stadium": "Maharashtra Cricket Association Stadium", "Beausejour Stadium": "Darren Sammy National Cricket Stadium", "Westpac Stadium": "Sky Stadium", "ENGIE Stadium": "Sydney Showground Stadium", "National Stadium Karachi": "National Bank Cricket Arena"}
SHARED = {"County Ground", "National Stadium", "University Oval", "Sports Park", "National Cricket Stadium", "International Stadium", "Cricket Ground", "Queen's Park Oval"}   # one name, several towns
