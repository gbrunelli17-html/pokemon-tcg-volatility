import json
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import py7zr
import requests

headers = {"User-Agent": "GioProject/1.0"}
cache = Path("tcgcsv_cache")
cache.mkdir(exist_ok=True)
extracted_dir = cache / "extracted"

group_id = 24541    # ME: Ascended Heroes

# The last 60 days, counting back from Nov 30
end = date(2026, 11, 30)
days = [(end - timedelta(days=i)).isoformat() for i in range(60)]

all_days = []
for day in days:
    archive_path = cache / f"prices_{day}.ppmd.7z"

    # Download each day's archive only once (TCGCSV's rule)
    if not archive_path.exists():
        url = f"https://tcgcsv.com/archive/tcgplayer/prices-{day}.ppmd.7z"
        r = requests.get(url, headers=headers)
        if r.status_code != 200:
            print("No archive for", day, "- skipping")
            continue
        archive_path.write_bytes(r.content)
        print("Downloaded", day)
        time.sleep(0.1)

    # Pull out just this set's prices file
    target = f"{day}/3/{group_id}/prices"
    price_file = extracted_dir / target
    if not price_file.exists():
        with py7zr.SevenZipFile(archive_path, "r") as z:
            z.extract(path=extracted_dir, targets=[target])
    if not price_file.exists():
        print("Set not in archive for", day, "- skipping")
        continue

    data = json.loads(price_file.read_text(encoding="utf-8"))
    one_day = pd.DataFrame(data["results"])
    one_day["date"] = day
    all_days.append(one_day)

# Stack every day into one table and save it for Step 4
history = pd.concat(all_days, ignore_index=True)
print(len(history), "rows across", history["date"].nunique(), "days")
history.to_csv(cache / f"history_{group_id}.csv", index=False)
