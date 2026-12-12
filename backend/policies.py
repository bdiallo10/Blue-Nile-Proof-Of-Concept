
import json
from pathlib import Path
from schemas import Policy

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "policies.json"


def get_all_policies() -> list[Policy]:
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return [Policy(**item) for item in json.load(file)]


def search_policies(keyword: str) -> list[Policy]:

    policies = get_all_policies()
    keyword = keyword.lower().strip()

    return [
        policy for policy in policies
        if keyword in policy.title.lower()
        or keyword in policy.category.lower()
        or keyword in policy.description.lower()
    ]
