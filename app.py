
import os
import sqlite3
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "placement_project_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "placement.db")


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS attempts(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                category TEXT,
                score INTEGER,
                total INTEGER,
                created_at TEXT
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS interviews(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                category TEXT,
                question TEXT,
                answer TEXT,
                score INTEGER,
                feedback TEXT,
                created_at TEXT
            )
        """)


QUIZZES = {
    "Aptitude": [
        {
            "q": "What is 25% of 200?",
            "options": ["25", "40", "50", "100"],
            "answer": "50"
        },
        {
            "q": "A train travels 100 km in 2 hours. Find its speed.",
            "options": ["25 km/h", "50 km/h", "60 km/h", "100 km/h"],
            "answer": "50 km/h"
        },
        {
            "q": "What is 12 x 5?",
            "options": ["50", "55", "60", "65"],
            "answer": "60"
        },
        {
            "q": "Find the next number: 2, 4, 8, 16, ?",
            "options": ["20", "24", "30", "32"],
            "answer": "32"
        },
        {
            "q": "What is the square of 9?",
            "options": ["18", "72", "81", "99"],
            "answer": "81"
        }
    ],
    "Logical Reasoning": [
        {
            "q": "Which is different?",
            "options": ["Apple", "Mango", "Carrot", "Banana"],
            "answer": "Carrot"
        },
        {
            "q": "Find the next number: 5, 10, 15, 20, ?",
            "options": ["22", "25", "30", "35"],
            "answer": "25"
        },
        {
            "q": "How many sides does a hexagon have?",
            "options": ["4", "5", "6", "8"],
            "answer": "6"
        },
        {
            "q": "If CAT becomes DBU, DOG becomes?",
            "options": ["EPH", "FOH", "DPG", "EOG"],
            "answer": "EPH"
        },
        {
            "q": "Which is the odd one out?",
            "options": ["Circle", "Square", "Triangle", "Table"],
            "answer": "Table"
        }
    ],
    "Verbal Ability": [
        {
            "q": "Synonym of Rapid?",
            "options": ["Slow", "Quick", "Weak", "Late"],
            "answer": "Quick"
        },
        {
            "q": "Antonym of Expand?",
            "options": ["Increase", "Grow", "Contract", "Extend"],
            "answer": "Contract"
        },
        {
            "q": "Plural of Child?",
            "options": ["Childs", "Children", "Childes", "Childrens"],
            "answer": "Children"
        },
        {
            "q": "Choose the correct sentence.",
            "options": [
                "She go to school.",
                "She goes to school.",
                "She going school.",
                "She gone school."
            ],
            "answer": "She goes to school."
        },
        {
            "q": "Fill in: He is good ___ mathematics.",
            "options": ["in", "at", "on", "for"],
            "answer": "at"
        }
    ]
}


TECHNICAL = {
    "Python": [
        ("What is Python?",
         "Python is a high-level interpreted programming language."),
        ("What is a list?",
         "A list is a mutable collection of elements in Python."),
        ("What is a tuple?",
         "A tuple is an immutable collection of elements."),
        ("What is a dictionary?",
         "A dictionary stores data in key value pairs.")
    ],
    "Java": [
        ("What is Java?",
         "Java is an object oriented programming language."),
        ("What is JVM?",
         "JVM means Java Virtual Machine. It executes Java bytecode."),
        ("What is inheritance?",
         "Inheritance allows a class to acquire properties of another class."),
        ("What is polymorphism?",
         "Polymorphism allows methods to have different implementations.")
    ],
    "SQL & DBMS": [
        ("What is SQL?",
         "SQL is Structured Query Language used to manage relational databases."),
        ("What is a primary key?",
         "A primary key uniquely identifies each record in a table."),
        ("What is a foreign key?",
         "A foreign key connects records between related tables."),
        ("What is normalization?",
         "Normalization reduces redundancy in database tables.")
    ],
    "OOP Concepts": [
        ("What are the four pillars of OOP?",
         "Encapsulation, abstraction, inheritance and polymorphism."),
        ("What is encapsulation?",
         "Encapsulation combines data and methods into a single unit."),
        ("What is abstraction?",
         "Abstraction hides implementation details."),
        ("What is method overloading?",
         "Method overloading defines methods with the same name but different parameters.")
    ]
}


HR_QUESTIONS = [
    "Tell me about yourself.",
    "What are your strengths and weaknesses?",
    "Why should we hire you?",
    "Where do you see yourself in five years?",
    "Why do you want to join our company?",
    "Describe a challenge you faced.",
    "Are you comfortable working in a team?"
]


COMPANIES = [
    ("TCS", "Aptitude, coding, Java, Python and SQL"),
    ("Infosys", "Logical reasoning, programming and communication"),
    ("Wipro", "Aptitude, coding and technical fundamentals"),
    ("Accenture", "Cognitive assessment, coding and communication"),
    ("Cognizant", "Programming, SQL and technical interviews")
]


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


def evaluate_answer(answer, reference):
    """
    Practice-only scoring based on answer length and
    overlap with reference keywords.
    """
    answer_words = {
        word.strip(".,!?;:()").lower()
        for word in answer.split()
        if len(word.strip(".,!?;:()")) > 3
    }

    reference_words = {
        word.strip(".,!?;:()").lower()
        for word in reference.split()
        if len(word.strip(".,!?;:()")) > 3
    }

    if not answer_words:
        return 0, "Please provide an answer."

    overlap = len(answer_words & reference_words)
    relevance = overlap / max(len(reference_words), 1)
    length_score = min(len(answer_words) / 25, 1)

    score = round((relevance * 60) + (length_score * 40))
    score = min(score, 100)

    if len(answer_words) < 8:
        feedback = "Your answer is too short. Explain the concept with an example."
    elif score >= 70:
        feedback = "Good answer! Add a practical example to make it stronger."
    elif score >= 40:
        feedback = "Good attempt. Include more important technical points."
    else:
        feedback = "Keep practising. Start with a definition and explain the concept clearly."

    return score, feedback


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or len(password) < 6:
            flash("Enter all details. Password must have 6 characters.", "danger")
            return redirect(url_for("register"))

        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                    (name, email, generate_password_hash(password))
                )
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        with get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE email=?", (email,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    with get_db() as db:
        quizzes = db.execute(
            "SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC",
            (session["user_id"],)
        ).fetchall()

        interviews = db.execute(
            "SELECT * FROM interviews WHERE user_id=? ORDER BY id DESC",
            (session["user_id"],)
        ).fetchall()

    average = round(
        sum((x["score"] / x["total"]) * 100 for x in quizzes) / len(quizzes)
    ) if quizzes else 0

    interview_average = round(
        sum(x["score"] for x in interviews) / len(interviews)
    ) if interviews else 0

    return render_template(
        "dashboard.html",
        quiz_count=len(quizzes),
        average=average,
        interview_count=len(interviews),
        interview_average=interview_average,
        quizzes=quizzes[:5]
    )


@app.route("/quiz")
@login_required
def quiz_home():
    return render_template("quiz_home.html", categories=QUIZZES.keys())


@app.route("/quiz/<category>", methods=["GET", "POST"])
@login_required
def take_quiz(category):
    if category not in QUIZZES:
        return redirect(url_for("quiz_home"))

    questions = QUIZZES[category]

    if request.method == "POST":
        score = 0
        results = []

        for i, q in enumerate(questions):
            selected = request.form.get(f"q{i}", "")
            correct = selected == q["answer"]
            score += int(correct)

            results.append({
                "question": q["q"],
                "selected": selected or "Not answered",
                "answer": q["answer"],
                "correct": correct
            })

        with get_db() as db:
            db.execute(
                """INSERT INTO attempts
                (user_id,category,score,total,created_at)
                VALUES(?,?,?,?,?)""",
                (
                    session["user_id"],
                    category,
                    score,
                    len(questions),
                    datetime.now().isoformat(timespec="seconds")
                )
            )

        return render_template(
            "quiz_result.html",
            score=score,
            total=len(questions),
            category=category,
            results=results
        )

    return render_template(
        "quiz.html",
        category=category,
        questions=questions
    )


@app.route("/technical")
@login_required
def technical_home():
    return render_template(
        "technical_home.html",
        categories=TECHNICAL.keys()
    )


@app.route("/technical/<category>")
@login_required
def question_bank(category):
    if category not in TECHNICAL:
        return redirect(url_for("technical_home"))

    return render_template(
        "question_bank.html",
        category=category,
        questions=TECHNICAL[category]
    )


@app.route("/hr")
@login_required
def hr():
    return render_template("hr.html", questions=HR_QUESTIONS)


@app.route("/mock-interview", methods=["GET", "POST"])
@login_required
def mock_interview():
    categories = list(TECHNICAL.keys()) + ["HR"]

    if request.method == "POST":
        category = request.form["category"]
        question = request.form["question"]
        answer = request.form["answer"].strip()

        if category == "HR":
            reference = (
                "Introduction education skills project experience "
                "strengths communication teamwork career goals examples"
            )
        else:
            bank = dict(TECHNICAL[category])
            reference = bank.get(question, "")

        if not answer:
            flash("Please enter your answer.", "danger")
            return redirect(url_for("mock_interview"))

        score, feedback = evaluate_answer(answer, reference)

        with get_db() as db:
            db.execute(
                """INSERT INTO interviews
                (user_id,category,question,answer,score,feedback,created_at)
                VALUES(?,?,?,?,?,?,?)""",
                (
                    session["user_id"],
                    category,
                    question,
                    answer,
                    score,
                    feedback,
                    datetime.now().isoformat(timespec="seconds")
                )
            )

        return render_template(
            "interview_result.html",
            question=question,
            score=score,
            feedback=feedback
        )

    return render_template(
        "mock_interview.html",
        categories=categories,
        technical=TECHNICAL,
        hr_questions=HR_QUESTIONS
    )


@app.route("/placement")
@login_required
def placement():
    return render_template("placement.html", companies=COMPANIES)


@app.route("/history")
@login_required
def history():
    with get_db() as db:
        quizzes = db.execute(
            "SELECT * FROM attempts WHERE user_id=? ORDER BY id DESC",
            (session["user_id"],)
        ).fetchall()

        interviews = db.execute(
            "SELECT * FROM interviews WHERE user_id=? ORDER BY id DESC",
            (session["user_id"],)
        ).fetchall()

    return render_template(
        "history.html",
        quizzes=quizzes,
        interviews=interviews
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)
