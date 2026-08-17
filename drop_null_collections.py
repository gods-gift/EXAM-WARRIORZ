"""
Drops all collections where correct_option is null so webscraping.py re-scrapes them.
Run this ONCE, then run: python webscraping.py
"""
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
db = client["questionsDatabase"]

dropped = []
kept = []

for col_name in sorted(db.list_collection_names()):
    col = db[col_name]
    total = col.count_documents({})
    null_count = col.count_documents({"correct_option": None})

    if null_count > 0:
        db[col_name].drop()
        dropped.append(f"  DROPPED  {col_name}  ({null_count}/{total} null)")
    else:
        kept.append(f"  KEPT     {col_name}  ({total} questions, all OK)")

print("=== Collections KEPT (already have correct answers) ===")
for k in kept:
    print(k)

print(f"\n=== Collections DROPPED ({len(dropped)}) — will be re-scraped ===")
for d in dropped:
    print(d)

print(f"\nDone. Now run:  python webscraping.py")
client.close()
