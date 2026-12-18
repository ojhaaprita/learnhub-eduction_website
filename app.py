from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("education.db")

COURSES = [
    {"id": 1, "title": "Python for Beginners", "category": "Programming",
     "level": "Beginner", "duration": "4 weeks",
     "description": "Learn Python basics, variables, conditions, loops and functions.",
     "lessons": ["Introduction to Python", "Variables and data types", "If-else conditions", "Loops", "Functions"]},
    {"id": 2, "title": "HTML & CSS", "category": "Web Development",
     "level": "Beginner", "duration": "3 weeks",
     "description": "Create beautiful web pages using HTML and CSS.",
     "lessons": ["HTML structure", "Headings and links", "CSS selectors", "Colors and layouts", "Responsive design"]},
    {"id": 3, "title": "JavaScript Basics", "category": "Programming",
     "level": "Beginner", "duration": "4 weeks",
     "description": "Make websites interactive with JavaScript.",
     "lessons": ["JavaScript introduction", "Variables", "Functions", "DOM basics", "Events"]},
    {"id": 4, "title": "Computer Fundamentals", "category": "Computer",
     "level": "Beginner", "duration": "2 weeks",
     "description": "Understand computer parts, software, internet and files.",
     "lessons": ["What is a computer?", "Hardware and software", "Operating systems", "Internet basics"]}
]

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS enrollments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                email TEXT NOT NULL,
                course_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/")
def home():
    return render_template("index.html", courses=COURSES)

@app.route("/courses")
def courses():
    query = request.args.get("q", "").strip().lower()
    filtered = [c for c in COURSES if query in (c["title"] + " " + c["category"] + " " + c["description"]).lower()]
    return render_template("courses.html", courses=filtered, query=query)

@app.route("/course/<int:course_id>")
def course_detail(course_id):
    course = next((c for c in COURSES if c["id"] == course_id), None)
    if course is None:
        return render_template("404.html"), 404
    return render_template("course.html", course=course)

@app.route("/enroll/<int:course_id>", methods=["POST"])
def enroll(course_id):
    course = next((c for c in COURSES if c["id"] == course_id), None)
    if course is None:
        return render_template("404.html"), 404
    name = request.form.get("student_name", "").strip()
    email = request.form.get("email", "").strip()
    if not name or not email or "@" not in email:
        flash("Please enter your name and a valid email address.", "error")
        return redirect(url_for("course_detail", course_id=course_id))
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO enrollments (student_name, email, course_id) VALUES (?, ?, ?)",
            (name, email, course_id)
        )
    flash("You have successfully enrolled in " + course["title"] + "!", "success")
    return redirect(url_for("course_detail", course_id=course_id))

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
