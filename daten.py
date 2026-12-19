import os
import json
import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "icon.png")
SAVE_DIR = os.path.join(BASE_DIR, "Gespeichert")
PRICE_DB_PATH = os.path.join(BASE_DIR, "preise.json")

os.makedirs(SAVE_DIR, exist_ok=True)

DEFAULT_PRICES = {
    "milch": 1.15, "brot": 2.49, "brötchen": 0.45, "butter": 2.29,
    "käse": 2.79, "eier": 2.59, "äpfel": 2.49, "bananen": 1.49,
    "wasser": 0.69, "kaffee": 5.99, "nudeln": 1.19, "reis": 1.79,
    "tomaten": 2.29, "kartoffeln": 2.99, "wurst": 1.99, "joghurt": 0.89,
    "mehl": 0.99, "zucker": 1.49, "öl": 2.99, "pizza": 3.49
}

def load_prices():
    if os.path.exists(PRICE_DB_PATH):
        try:
            with open(PRICE_DB_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_prices(DEFAULT_PRICES)
    return DEFAULT_PRICES.copy()

def save_prices(prices):
    with open(PRICE_DB_PATH, "w", encoding="utf-8") as f:
        json.dump(prices, f, ensure_ascii=False, indent=2)

def estimate_price(item_name, prices):
    clean = item_name.lower().strip()
    for key, price in prices.items():
        if key in clean:
            return price
    return 1.99
