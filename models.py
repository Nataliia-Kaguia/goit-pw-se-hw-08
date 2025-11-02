# models.py
from mongoengine import (
    Document,
    StringField,
    DateTimeField,
    ReferenceField,
    ListField,
    connect,
    IntField
)
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise RuntimeError("Please set MONGO_URI in .env")

# Підключаємося
connect(host=MONGO_URI)


class Author(Document):
    fullname = StringField(required=True, unique=True)
    born_date = StringField()
    born_location = StringField()
    description = StringField()

    meta = {"collection": "authors"}


class Quote(Document):
    author = ReferenceField(Author, required=True, reverse_delete_rule=2)  # CASCADE-like behaviour
    tags = ListField(StringField())
    quote = StringField(required=True)
    created_at = DateTimeField(default=datetime.utcnow)

    meta = {"collection": "quotes"}
