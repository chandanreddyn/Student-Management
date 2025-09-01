from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Student
from sqlalchemy.exc import IntegrityError

app = Flask(__name__)
app.secret_key = "supersecretkey"

# SQLite database config
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# ================== Routes ==================
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        full_name = request.form["full_name"]
        email = request.form["email"]

        if not full_name.strip():
            flash("Full name is required!", "danger")
        else:
            try:
                new_student = Student(full_name=full_name, email=email or None)
                db.session.add(new_student)
                db.session.commit()
                flash("Student added successfully!", "success")
            except IntegrityError:
                db.session.rollback()
                flash("Email already exists!", "warning")

        return redirect(url_for("students"))

    # Search functionality
    search_query = request.args.get("search")
    if search_query:
        students_list = Student.query.filter(Student.full_name.like(f"%{search_query}%")).all()
    else:
        students_list = Student.query.all()

    return render_template("students.html", students=students_list)

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit(student_id):
    student = Student.query.get_or_404(student_id)

    if request.method == "POST":
        full_name = request.form["full_name"]
        email = request.form["email"]

        if not full_name.strip():
            flash("Full name is required!", "danger")
        else:
            try:
                student.full_name = full_name
                student.email = email or None
                db.session.commit()
                flash("Student updated successfully!", "success")
                return redirect(url_for("students"))
            except IntegrityError:
                db.session.rollback()
                flash("Email already exists!", "warning")

    return render_template("edit.html", student=student)

@app.route("/delete/<int:student_id>")
def delete(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted successfully!", "info")
    return redirect(url_for("students"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
