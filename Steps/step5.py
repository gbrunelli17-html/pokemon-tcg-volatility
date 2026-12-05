import json
from pathlib import Path

import pandas as pd 
import requests

pd.set_option('display.width', None)

headers = {"User-Agent": "GioProject/1.0"}
cache = Path("tcgcsv_cache")
END_DATE = "2026-11-30"

groups_file = cache / "groups.json"
if not groups_file.exists():
    r = requests.get("https://tcgcsv.com/tcgplayer/3/groups", headers=headers)
    r.raise_for_status()
    groups_file.write_text(r.text, encoding="utf-8")

sets = pd.DataFrame(json.loads(groups_file.read_text(encoding="utf-8"))["results"])
sets["released"] = sets["publishedOn"].str[:10]

JUNK_WORDS = ["Promo", "McDonald", "Battle Academy", "Trainer Kit", "Training Kit",
              "Trick or Trade", "Energies", "Prize Pack", "My First Battle",
              "Trading Card Game Classic", "First Partner", "Exclusives", "Deck",
              "Jumbo", "Gallery", "Shiny Vault", "Classic Collection",
              "Radiant Collection", "Kids WB", "e-Reader", "League",
              "Miscellaneous", "Calendar"]

def is_junk(name):
    for word in JUNK_WORDS:
        if word.lower() in name.lower():
            return True
    return False

real_sets = sets[
(~sets["isSupplemental"])
    & (~sets["name"].apply(is_junk))
    & (sets["released"] <= END_DATE)    
]

print(len(sets), "sets total,", len(real_sets), "real sets")
print(real_sets[["groupId", "name", "released"]].sort_values("released", ascending=False).head(15))
real_sets.to_csv(cache / "real_sets.csv", index=False)