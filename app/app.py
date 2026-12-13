import os
import time

from flask import Flask, redirect, render_template, request, url_for
from sqlalchemy.exc import OperationalError

from models import Student, db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///students.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    _init_db_with_retry(app)

    @app.route("/")
    def index():
        students = Student.query.order_by(Student.id).all()
        return render_template("index.html", students=students)

    @app.route("/add", methods=["POST"])
    def add_student():
        student = Student(
            name=request.form["name"],
            roll_no=request.form["roll_no"],
            course=request.form["course"],
        )
        db.session.add(student)
        db.session.commit()
        return redirect(url_for("index"))

    @app.route("/update/<int:student_id>", methods=["POST"])
    def update_student(student_id):
        student = db.session.get(Student, student_id)
        if student is None:
            return "Student not found", 404
        student.name = request.form["name"]
        student.roll_no = request.form["roll_no"]
        student.course = request.form["course"]
        db.session.commit()
        return redirect(url_for("index"))

    @app.route("/delete/<int:student_id>", methods=["POST"])
    def delete_student(student_id):
        student = db.session.get(Student, student_id)
        if student is None:
            return "Student not found", 404
        db.session.delete(student)
        db.session.commit()
        return redirect(url_for("index"))

    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    return app


def _init_db_with_retry(app, retries=10, delay=2):
    """Create tables, retrying while the database container finishes starting."""
    with app.app_context():
        for attempt in range(1, retries + 1):
            try:
                db.create_all()
                return
            except OperationalError:
                if attempt == retries:
                    raise
                time.sleep(delay)


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
