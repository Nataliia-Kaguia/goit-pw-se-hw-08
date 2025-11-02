# load_authors.py
import json
from models import Author
from pathlib import Path

def load_authors(json_path="authors.json"):
    p = Path(json_path)
    if not p.exists():
        print(f"{json_path} не знайдено.")
        return

    data = json.loads(p.read_text(encoding="utf-8"))
    for item in data:
        fullname = item.get("fullname")
        if not fullname:
            continue
        # create or update
        author, created = Author.objects(fullname=fullname).modify(
            upsert=True,
            new=True,
            set__born_date=item.get("born_date"),
            set__born_location=item.get("born_location"),
            set__description=item.get("description")
        ), None
        # note: modify(..., upsert=True) повертає документ
        print(f"Saved: {fullname}")

if __name__ == "__main__":
    load_authors()
    print("Done.")

# у терміналі виконуємо python load_authors.py