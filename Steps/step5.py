import json
import time
from pathlib import Path

import pandas as pd
import requests

pd.set_option('display.width', None)

headers = {"User-Agent": "GioProject/1.0"}
cache = Path("tcgcsv_cache")
END_DATE = "2026-11-30"

# ---------- 5a: pick the real sets ----------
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

# ---------- 5b: card info for every real set ----------
products_dir = cache / "products"
products_dir.mkdir(exist_ok=True)

card_rows = []
for group_id in real_sets["groupId"]:
    products_file = products_dir / f"products_{group_id}.json"
    if not products_file.exists():
        url = f"https://tcgcsv.com/tcgplayer/3/{group_id}/products"
        r = requests.get(url, headers=headers)
        r.raise_for_status()
        products_file.write_text(r.text, encoding="utf-8")
        time.sleep(0.1)

    products = json.loads(products_file.read_text(encoding="utf-8"))["results"]
    for p in products:
        fields = [e["name"] for e in p.get("extendedData", [])]
        if "Number" in fields:
            card_rows.append({"groupId": group_id, "productId": p["productId"], "name": p["name"]})

cards_info = pd.DataFrame(card_rows)
print(len(cards_info), "single cards across", cards_info["groupId"].nunique(), "sets")
print("Ascended Heroes check:", (cards_info["groupId"] == 24541).sum(), "cards")
cards_info.to_csv(cache / "cards_info.csv", index=False)