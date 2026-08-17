"""
Database management script for ExamWarriorz.
Choose what to clear by setting the flags below.
"""
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
questions_db = client["questionsDatabase"]
users_db = client["userDatabase"]

# ── Configure what to clear ───────────────────────────────────────────────────
CLEAR_ALL_QUESTIONS     = True   # Drop every collection in questionsDatabase
CLEAR_USER_TESTS        = False  # Delete all past test records
CLEAR_USER_ACCOUNTS     = False  # Delete all user accounts (careful!)
# ─────────────────────────────────────────────────────────────────────────────

def confirm(msg):
    ans = input(f"\n{msg} (yes/no): ").strip().lower()
    return ans == "yes"

print("=" * 60)
print("  ExamWarriorz — Database Cleaner")
print("=" * 60)

# Show current state
collections = questions_db.list_collection_names()
total_questions = sum(questions_db[c].count_documents({}) for c in collections)
total_tests = users_db.user_tests.count_documents({})
total_users = users_db.users.count_documents({})

print(f"\n  Collections    : {len(collections)}")
print(f"  Total questions: {total_questions}")
print(f"  Total tests    : {total_tests}")
print(f"  Total users    : {total_users}")
print()

# ── Clear questions ───────────────────────────────────────────────────────────
if CLEAR_ALL_QUESTIONS:
    if collections:
        print(f"Will drop {len(collections)} question collections ({total_questions} questions):")
        for c in sorted(collections):
            print(f"    {c}")
        if confirm("Confirm clear ALL questions?"):
            for c in collections:
                questions_db[c].drop()
            print(f"\n  ✓ Dropped {len(collections)} collections.")
        else:
            print("  Skipped.")
    else:
        print("  questionsDatabase is already empty.")

# ── Clear test records ────────────────────────────────────────────────────────
if CLEAR_USER_TESTS:
    if total_tests > 0:
        if confirm(f"Confirm delete all {total_tests} test records?"):
            users_db.user_tests.delete_many({})
            print(f"  ✓ Deleted {total_tests} test records.")
        else:
            print("  Skipped.")
    else:
        print("  No test records to delete.")

# ── Clear user accounts ───────────────────────────────────────────────────────
if CLEAR_USER_ACCOUNTS:
    if total_users > 0:
        if confirm(f"Confirm delete all {total_users} user accounts?"):
            users_db.users.delete_many({})
            print(f"  ✓ Deleted {total_users} user accounts.")
        else:
            print("  Skipped.")
    else:
        print("  No user accounts to delete.")

print("\n  Done. Run python webscraping.py to re-populate questions.")
print("=" * 60)
client.close()
