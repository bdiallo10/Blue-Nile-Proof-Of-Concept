
import json
from pathlib import Path
from schemas import Product

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "products.json"


def get_all_products() -> list[Product]:
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return [Product(**item) for item in json.load(file)]


def search_products(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None
) -> list[Product]:

    products = get_all_products()

    if category:
        products = [
            p for p in products
            if category.lower() in p.category.lower()
        ]

    if min_price is not None:
        products = [
            p for p in products
            if p.price >= min_price
        ]

    if max_price is not None:
        products = [
            p for p in products
            if p.price <= max_price
        ]

    return products
