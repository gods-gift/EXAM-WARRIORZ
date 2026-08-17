from flask import Flask, render_template, request, redirect, session, flash, url_for, jsonify
from flask_session import Session
from pymongo import MongoClient, UpdateOne
from functools import wraps
import os
import random
from bson import ObjectId, json_util
from utils.auth import hash_password, check_password
from datetime import datetime
from dotenv import load_dotenv
import json

load_dotenv()

app = Flask(__name__)

client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
questions_db = client["questionsDatabase"]
users_db = client["userDatabase"]

app.config["SESSION_TYPE"] = "filesystem"
app.secret_key = os.environ.get("SECRET_KEY", "dev-fallback-not-for-production")
Session(app)

# ── Auth decorator ────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session:
            flash("Please log in to continue.")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        if not username or not password:
            flash("Username and password are required.")
            return redirect(url_for('register'))
        if len(username) < 3 or len(username) > 30:
            flash("Username must be between 3 and 30 characters.")
            return redirect(url_for('register'))
        if len(password) < 6:
            flash("Password must be at least 6 characters.")
            return redirect(url_for('register'))
        if users_db.users.find_one({"username": username}):
            flash("Username already exists.")
            return redirect(url_for('register'))

        hashed_pw = hash_password(password)
        users_db.users.insert_one({"username": username, "password": hashed_pw})
        flash("Registration successful! Please log in.")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    session.pop('_flashes', None)
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        user = users_db.users.find_one({"username": username})
        if user and check_password(password, user['password']):
            session['username'] = username
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password.", "danger")

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    session.pop('username', None)
    session.pop('test_id', None)
    flash("You have been logged out.")
    return redirect(url_for('home'))

@app.route('/select_test', methods=['GET', 'POST'])
@login_required
def select_test():
    if request.method == 'POST':
        data = request.get_json()
        exam_type = data.get('exam_type')
        selected_subjects = data.get('selected_subjects', [])
        questions_per_subject = data.get('questions_per_subject', 0)
        time_limit = data.get('time_limit', 5)
        selected_chapters = data.get('selected_chapters', {})

        test_data = {
            "username": session['username'],
            "exam_type": exam_type,
            "subjects": [],
            "questions": [],
            "questions_per_subject": questions_per_subject,
            "time_limit": time_limit,
            "start_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        for subject in selected_subjects:
            subject_questions = []
            chapters = selected_chapters.get(subject, [])
            if not chapters:
                continue
            questions_per_chapter = questions_per_subject // len(chapters)
            remainder = questions_per_subject % len(chapters)

            for idx, chapter in enumerate(chapters):
                chapter_questions_count = questions_per_chapter + (1 if idx < remainder else 0)
                collection_name = f"{exam_type}_{subject}_{chapter}"
                questions = list(questions_db[collection_name].aggregate([{"$sample": {"size": chapter_questions_count}}]))
                subject_questions.extend(questions)

            test_data["subjects"].append({
                "subject": subject,
                "questions": subject_questions
            })
            test_data["questions"].extend(subject_questions)

        test_id = users_db.user_tests.insert_one(test_data).inserted_id
        session['test_id'] = str(test_id)
        return jsonify({"status": "success", "test_id": str(test_id)})

    return render_template('select_test.html')

@app.route('/start_test', methods=['GET'])
@login_required
def start_test():
    test_id = session.get('test_id') or request.args.get('test_id')
    if not test_id:
        return "Test ID is required", 400

    try:
        user_test = users_db.user_tests.find_one({"_id": ObjectId(test_id)})
    except Exception as e:
        return f"An error occurred: {e}", 500

    if not user_test:
        return "Test not found", 404

    if user_test.get("username") != session.get("username"):
        return "Unauthorized", 403

    session['test_id'] = str(test_id)
    return render_template('start_test.html', user_test=user_test)

@app.route('/api/getQuestions', methods=['GET'])
@login_required
def get_questions():
    test_id = session.get('test_id')
    if not test_id:
        return jsonify({"error": "Test ID not found in session"}), 400

    try:
        user_test = users_db.user_tests.find_one({"_id": ObjectId(test_id)})
    except Exception as e:
        return jsonify({"error": f"An error occurred: {e}"}), 500

    if not user_test:
        return jsonify({"error": "Test not found"}), 404

    if user_test.get("username") != session.get("username"):
        return jsonify({"error": "Unauthorized"}), 403

    questions = user_test.get("questions", [])
    for question in questions:
        if isinstance(question.get('_id'), ObjectId):
            question['_id'] = str(question['_id'])

    return jsonify({"questions": questions})

@app.route('/test/<test_id>', methods=['GET'])
@login_required
def test(test_id):
    try:
        user_test = users_db.user_tests.find_one({"_id": ObjectId(test_id)})
    except Exception as e:
        return f"An error occurred: {e}", 500

    if not user_test:
        return "Test not found", 404

    if user_test.get("username") != session.get("username"):
        return "Unauthorized", 403

    return render_template('test.html', user_test=user_test)

@app.route('/api/updateAnswers', methods=['POST'])
@login_required
def update_answers():
    test_id = session.get('test_id')
    if not test_id:
        return jsonify({"error": "Test ID not found in session"}), 400

    data = request.get_json()
    modified_questions = data.get("questions", [])
    total_score = data.get("total_score")
    max_marks = data.get("max_marks")
    percentage_score = data.get("percentage_score")
    correct = data.get("correct")
    incorrect = data.get("incorrect")
    attempted = data.get("attempted")
    unattempted = data.get("unattempted")
    end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subjectDetails = data.get('subjectDetails', [])

    if not modified_questions:
        return jsonify({"error": "No questions provided"}), 400

    try:
        # Verify ownership before writing
        user_test = users_db.user_tests.find_one({"_id": ObjectId(test_id)})
        if not user_test:
            return jsonify({"error": "Test not found"}), 404
        if user_test.get("username") != session.get("username"):
            return jsonify({"error": "Unauthorized"}), 403

        new_data = {
            "end_time": end_time,
            "subjectDetails": subjectDetails,
            "total_score": total_score,
            "max_marks": max_marks,
            "percentage_score": percentage_score,
            "correct": correct,
            "incorrect": incorrect,
            "attempted": attempted,
            "unattempted": unattempted
        }

        users_db.user_tests.update_one(
            {"_id": ObjectId(test_id)},
            {"$set": new_data}
        )

        # Bulk write all answer updates in a single DB round trip
        bulk_ops = [
            UpdateOne(
                {"_id": ObjectId(test_id), "questions._id": ObjectId(q['_id'])},
                {"$set": {"questions.$.selectedAnswer": q.get('selectedAnswer')}}
            )
            for q in modified_questions
        ]
        if bulk_ops:
            users_db.user_tests.bulk_write(bulk_ops)

        return jsonify({"success": True}), 200

    except Exception as e:
        return jsonify({"error": f"An error occurred: {e}"}), 500

@app.route('/test_details/<test_id>')
@login_required
def test_details(test_id):
    test = users_db.user_tests.find_one({"_id": ObjectId(test_id)})
    if not test:
        return "Test not found", 404
    if test.get("username") != session.get("username"):
        return "Unauthorized", 403
    test["_id"] = str(test["_id"])
    return render_template('test_details.html', test=test)

@app.route('/review-test')
@login_required
def review_test():
    return render_template('review_test.html')

@app.route('/review_performance')
@login_required
def review_performance():
    username = session['username']
    user_tests = list(users_db.user_tests.find({"username": username}))
    for test in user_tests:
        test["_id"] = str(test["_id"])

    user_tests = json.loads(json_util.dumps(user_tests))
    return render_template('review_performance.html', user_tests=user_tests)

if __name__ == '__main__':
    app.run(debug=True)
