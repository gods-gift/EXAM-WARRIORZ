"""
Run this script to check and report how many questions have null correct_option.
Usage: python fix_correct_options.py
"""
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
db = client["questionsDatabase"]

print("=== Checking all collections for null correct_option ===\n")

total_null = 0
total_questions = 0

for col_name in sorted(db.list_collection_names()):
    col = db[col_name]
    total = col.count_documents({})
    null_count = col.count_documents({"correct_option": None})
    total_questions += total
    total_null += null_count

    status = "OK" if null_count == 0 else f"⚠  {null_count} null"
    print(f"  {col_name:<55} total:{total:>4}  correct_option: {status}")

print(f"\nTotal questions: {total_questions}")
print(f"Total with null correct_option: {total_null}")

if total_null > 0:
    print("\nThese questions will show 'Correct Option: null' in the test.")
    print("You need to re-scrape these collections with the fixed webscraping.py.")
    print("\nTo re-scrape a specific collection, delete it first:")
    print("  python3 -c \"from pymongo import MongoClient; MongoClient()['questionsDatabase']['COLLECTION_NAME'].drop()\"")
    print("Then run: python webscraping.py")

client.close()
