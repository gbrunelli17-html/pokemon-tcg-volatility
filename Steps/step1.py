import requests
import pandas as pd

url = "https://tcgcsv.com/tcgplayer/3/groups"
headers = {"User-Agent": "GioProject/1.0"}

data = requests.get(url, headers=headers).json()
sets = pd.DataFrame(data["results"])

print(sets.columns)
print(sets[["groupId", "name", "publishedOn"]].head(10))
print(len(sets), "sets total")
print(sets["name"].tolist())