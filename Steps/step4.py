import json
from pathlib import Path

import pandas as pd
import requests 

headers = {"User-Agent": "GioProject/1.0"}
cache = Path("tcgcsv_cache")
group_id = 24541    # ME: Ascended Heroes

history = pd.read_csv(cache / f"history_{group_id}.csv")
print(len(history), "rows loaded")

products_file = cache / f"products_{group_id}.json"
if not products_file.exists():
    url = f"https://tcgcsv.com/tcgplayer/3/{group_id}/products"
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    products_file.write_text(r.text, encoding="utf-8")

products = json.loads(products_file.read_text(encoding="utf-8"))["results"]

card_ids = []
for p in products:
    fields = [e["name"] for e in p.get("extendedData", [])]
    if "Number" in fields:
        card_ids.append(p["productId"])

print(len(products), "products,", len(card_ids), "are single cards")

cards = history[history["productId"].isin(card_ids)].copy()
print(len(cards), "rows left after removing sealed product")

cards = cards.sort_values(["productId", "subTypeName", "date"])
cards["pct_change"] = cards.groupby(["productId", "subTypeName"])["marketPrice"].pct_change()

vol = cards.groupby(["productId", "subTypeName"])["pct_change"].std().reset_index(name="volatility")
print(len(vol), "card versions")
print(vol.sort_values("volatility", ascending=False).head(10))