import json
import time
from pathlib import Path

import pandas as pd
import requests

import py7zr
from datetime import date, timedelta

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

# ---------- 5c: every real set's prices ----------
extracted_dir = cache / "extracted"
end = date(2026, 11, 30)
days = [(end - timedelta(days=i)).isoformat() for i in range(60)]

real_ids = set(real_sets["groupId"].astype(str))
card_ids = set(cards_info["productId"])

all_prices = []
for day in days:
    archive_path = cache / f"prices_{day}.ppmd.7z"
    if not archive_path.exists():
        print("Missing archive for", day, "- run step3.py first")
        continue

    with py7zr.SevenZipFile(archive_path, "r") as z:
        names = z.getnames()

    targets = []
    for name in names:
        parts = name.split("/")
        if len(parts) == 4 and parts[1] == "3" and parts[2] in real_ids and parts[3] == "prices":
            targets.append(name)

    missing = [t for t in targets if not (extracted_dir / t).exists()]
    if missing:
        with py7zr.SevenZipFile(archive_path, "r") as z:
            z.extract(path=extracted_dir, targets=missing)

    for t in targets:
        group_id = int(t.split("/")[2])
        data = json.loads((extracted_dir / t).read_text(encoding="utf-8"))
        for p in data["results"]:
            if p["productId"] in card_ids and p["marketPrice"] is not None:
                all_prices.append((day, group_id, p["productId"], p["subTypeName"], p["marketPrice"]))
    print(day, "done")

history = pd.DataFrame(all_prices, columns=["date", "groupId", "productId", "subTypeName", "marketPrice"])
print(len(history), "price rows across", history["groupId"].nunique(), "sets and", history["date"].nunique(), "days")
history.to_csv(cache / "all_history.csv", index=False)

# ---------- 5d: volatility per set ----------
MIN_PRICE = 2.00
MIN_DAYS = 30
keys = ["groupId", "productId", "subTypeName"]

history = history.sort_values(keys + ["date"])
history["pct_change"] = history.groupby(keys)["marketPrice"].pct_change()

per_card = history.groupby(keys).agg(
    volatility=("pct_change", "std"),
    price=("marketPrice", "last"),
    days=("marketPrice", "count"),
).reset_index()

real_cards = per_card[(per_card["price"] >= MIN_PRICE) & (per_card["days"] >= MIN_DAYS)]
print(len(per_card), "card versions,", len(real_cards), "after filters")

per_set = real_cards.groupby("groupId").agg(
    median_volatility=("volatility", "median"),
    cards=("volatility", "count"),
).reset_index()

per_set = per_set.merge(real_sets[["groupId", "name", "released"]], on="groupId")
per_set = per_set.sort_values("median_volatility", ascending=False)

print(len(per_set), "sets with at least one $2+ card")
print(per_set.head(10))
print(per_set.tail(10))
print(per_set[per_set["groupId"] == 24541])
per_set.to_csv(cache / "set_volatility.csv", index=False)