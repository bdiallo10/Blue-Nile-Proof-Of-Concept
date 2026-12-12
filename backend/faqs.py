
import json
from pathlib import Path
from schemas import FAQ

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "faqs.json"


def get_all_faqs() -> list[FAQ]:
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return [FAQ(**item) for item in json.load(file)]


def search_faqs(keyword: str) -> list[FAQ]:

    faqs = get_all_faqs()
    keyword = keyword.lower().strip()

    return [
        faq for faq in faqs
        if keyword in faq.question.lower()
        or keyword in faq.answer.lower()
    ]
