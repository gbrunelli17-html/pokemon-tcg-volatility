import requests
import pandas as pd

headers = {"User-Agent": "GioProject/1.0"}
group_id = 24541    # ME: Ascended Heroes

products_url = f"https://tcgcsv.com/tcgplayer/3/{group_id}/products"
products = pd.DataFrame(requests.get(products_url, headers=headers).json()["results"])

prices_url = f"https://tcgcsv.com/tcgplayer/3/{group_id}/prices"
prices = pd.DataFrame(requests.get(prices_url, headers=headers).json()["results"])

cards = pd.merge(products, prices, on="productId")

print(len(products), "products,", len(prices), "prices,", len(cards), "rows after merge")
print(cards[["name", "subTypeName", "marketPrice"]].head(20))
print(cards.sort_values("marketPrice", ascending=False) [["name", "marketPrice"]].head(10))