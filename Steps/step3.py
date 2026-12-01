import json
import requests
import py7zr
import pandas as pd
from pathlib import Path

headers = {"User-Agent": "GioProject/1.0"}
day = "2026-11-30"
cache = Path("tcgcsv_cache")
cache.mkdir(exist_ok=True)
archive_path = cache / f"prices_{day}.ppmd.7z"

if archive_path.exists():
    print("Already have", day)
else:
    url = f"https://tcgcsv.com/archive/tcgplayer/prices-{day}.ppmd.7z"
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    archive_path.write_bytes(r.content)
    print("Downloaded", day, "-", len(r.content), "bytes")
with py7zr.SevenZipFile(archive_path, "r") as z:
    names = z.getnames()

print(len(names), "files and folders in the archive")
print(names[:10])

pokemon_files = []
for name in names:
    parts = name.split("/")
    if len(parts) == 4 and parts[1] == "3" and parts[3] == "prices":
        pokemon_files.append(name)

print(len(pokemon_files), "Pokemon price files")
print(pokemon_files[:5])

group_id = 24541    # ME: Ascended Heroes
target = f"{day}/3/{group_id}/prices"
extracted_dir = cache / "extracted"

with py7zr.SevenZipFile(archive_path, "r") as z:
    z.extract(path=extracted_dir, targets=[target])

price_file = extracted_dir / target
data = json.loads(price_file.read_text(encoding="utf-8"))
day_prices = pd.DataFrame(data["results"])
day_prices["date"] = day

print(len(day_prices), "price rows for this set")
print(day_prices[["date", "productId", "subTypeName", "marketPrice"]].head(10))