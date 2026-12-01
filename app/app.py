import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_

app = Flask(__name__)

app.config["SECRET_KEY"] = "student-management-secret"
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "sqlite:///students.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Student database model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)


# Display all students and add new students
@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        department = request.form["department"].strip()

        if not name or not email or not department:
            flash("All fields are required.", "danger")
            return redirect(url_for("index"))

        existing_student = Student.query.filter_by(email=email).first()

        if existing_student:
            flash("Email already exists.", "danger")
            return redirect(url_for("index"))

        student = Student(
            name=name,
            email=email,
            department=department
        )

        db.session.add(student)
        db.session.commit()

        flash("Student added successfully!", "success")
        return redirect(url_for("index"))

    search_query = request.args.get("search", "").strip()
    
    if search_query:
        students = Student.query.filter(
       or_(
       Student.name.ilike(f"%{search_query}%"),
       Student.email.ilike(f"%{search_query}%"),
       Student.department.ilike(f"%{search_query}%")
     )
    ).order_by(Student.id).all()
    else:
     students = Student.query.order_by(Student.id).all()
    return render_template(
    "index.html",
    students=students,
    search_query=search_query)


# Update student
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_student(id):

    student = db.get_or_404(Student, id)

    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        department = request.form["department"].strip()

        existing_student = Student.query.filter(
            Student.email == email,
            Student.id != id
        ).first()

        if not name or not email or not department:
            flash("All fields are required.", "danger")
        elif existing_student:
            flash("Email already belongs to another student.", "danger")
        else:
            student.name = name
            student.email = email
            student.department = department

            db.session.commit()
            flash("Student updated successfully!", "success")
            return redirect(url_for("index"))

    return render_template("index.html", students=Student.query.all(),
                           edit_student=student)


# Delete student
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("index"))


# Create database tables
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
