
import json
from pathlib import Path
from schemas import Order


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "synthetic_orders.json"
)


def get_all_orders() -> list[Order]:

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return [Order(**item) for item in json.load(file)]


def find_order(order_number: str) -> Order | None:

    orders = get_all_orders()

    order_number = order_number.strip().upper()

    for order in orders:
        if order.order_number.upper() == order_number:
            return order

    return None
