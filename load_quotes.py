# load_quotes.py
import json
from pathlib import Path
from models import Author, Quote
from mongoengine.errors import DoesNotExist

def load_quotes(json_path="qoutes.json"):
    p = Path(json_path)
    if not p.exists():
        print(f"{json_path} не знайдено.")
        return

    data = json.loads(p.read_text(encoding="utf-8"))
    for item in data:
        author_name = item.get("author")
        quote_text = item.get("quote")
        tags = item.get("tags", [])

        if not author_name or not quote_text:
            continue

        # знайти автора у колекції authors
        author = Author.objects(fullname=author_name).first()
        if not author:
            # можна створити автоматично, або пропустити; тут — створюємо мінімально
            print(f"Author '{author_name}' not found in authors collection -> creating minimal record.")
            author = Author(fullname=author_name)
            author.save()

        q = Quote(author=author, quote=quote_text, tags=[t.strip() for t in tags])
        q.save()
        print(f"Saved quote by {author_name}")

if __name__ == "__main__":
    load_quotes()
    print("Done.")

# у терміналі виконуємо python load_quotes.py