"""All web routes: dashboard, list, add, edit, delete and health check."""
import sqlite3

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

from .db import get_db
from .validation import DEPARTMENTS, clean_student_form

bp = Blueprint("students", __name__)


def _escape_like(text):
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _get_student_or_404(student_id):
    student = get_db().execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    if student is None:
        abort(404)
    return student


def _find_duplicates(db, data, ignore_id=None):
    """Return an error dict if reg_no or email already belongs to someone else."""
    errors = {}
    for field in ("reg_no", "email"):
        row = db.execute(
            f"SELECT id FROM students WHERE {field} = ?", (data[field],)
        ).fetchone()
        if row is not None and row["id"] != ignore_id:
            label = "Registration number" if field == "reg_no" else "Email"
            errors[field] = f"{label} is already used by another student."
    return errors


@bp.route("/")
def dashboard():
    db = get_db()
    stats = db.execute(
        "SELECT COUNT(*) AS total, "
        "COUNT(DISTINCT department) AS departments, "
        "ROUND(AVG(semester), 1) AS avg_semester FROM students"
    ).fetchone()
    by_department = db.execute(
        "SELECT department, COUNT(*) AS count FROM students "
        "GROUP BY department ORDER BY count DESC, department"
    ).fetchall()
    recent = db.execute(
        "SELECT * FROM students ORDER BY id DESC LIMIT 5"
    ).fetchall()
    return render_template(
        "dashboard.html", stats=stats, by_department=by_department, recent=recent
    )


@bp.route("/students")
def list_students():
    query = request.args.get("q", "").strip()
    department = request.args.get("department", "").strip()

    sql = "SELECT * FROM students WHERE 1 = 1"
    params = []
    if query:
        like = f"%{_escape_like(query)}%"
        sql += (
            " AND (name LIKE ? ESCAPE '\\' OR email LIKE ? ESCAPE '\\'"
            " OR reg_no LIKE ? ESCAPE '\\')"
        )
        params += [like, like, like]
    if department:
        sql += " AND department = ?"
        params.append(department)
    sql += " ORDER BY id"

    students = get_db().execute(sql, params).fetchall()
    return render_template(
        "students.html",
        students=students,
        query=query,
        selected_department=department,
        departments=DEPARTMENTS,
    )


@bp.route("/students/add", methods=["GET", "POST"])
def add_student():
    data, errors = {}, {}
    if request.method == "POST":
        data, errors = clean_student_form(request.form)
        db = get_db()
        if not errors:
            errors = _find_duplicates(db, data)
        if not errors:
            try:
                db.execute(
                    "INSERT INTO students (reg_no, name, email, department, semester, phone) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        data["reg_no"],
                        data["name"],
                        data["email"],
                        data["department"],
                        data["semester"],
                        data["phone"] or None,
                    ),
                )
                db.commit()
            except sqlite3.IntegrityError:
                errors = {"reg_no": "Could not save: registration number or email already exists."}
            else:
                flash(f"Student {data['name']} was added successfully.", "success")
                return redirect(url_for("students.list_students"))
        flash("Please fix the errors below and try again.", "error")
        return (
            render_template(
                "student_form.html",
                mode="add",
                data=data,
                errors=errors,
                departments=DEPARTMENTS,
            ),
            400,
        )
    return render_template(
        "student_form.html", mode="add", data=data, errors=errors, departments=DEPARTMENTS
    )


@bp.route("/students/<int:student_id>/edit", methods=["GET", "POST"])
def edit_student(student_id):
    student = _get_student_or_404(student_id)
    if request.method == "POST":
        data, errors = clean_student_form(request.form)
        db = get_db()
        if not errors:
            errors = _find_duplicates(db, data, ignore_id=student_id)
        if not errors:
            db.execute(
                "UPDATE students SET reg_no = ?, name = ?, email = ?, "
                "department = ?, semester = ?, phone = ? WHERE id = ?",
                (
                    data["reg_no"],
                    data["name"],
                    data["email"],
                    data["department"],
                    data["semester"],
                    data["phone"] or None,
                    student_id,
                ),
            )
            db.commit()
            flash(f"Student {data['name']} was updated successfully.", "success")
            return redirect(url_for("students.list_students"))
        flash("Please fix the errors below and try again.", "error")
        return (
            render_template(
                "student_form.html",
                mode="edit",
                student_id=student_id,
                data=data,
                errors=errors,
                departments=DEPARTMENTS,
            ),
            400,
        )
    return render_template(
        "student_form.html",
        mode="edit",
        student_id=student_id,
        data=dict(student),
        errors={},
        departments=DEPARTMENTS,
    )


@bp.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    student = _get_student_or_404(student_id)
    db = get_db()
    db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
    flash(f"Student {student['name']} was deleted.", "success")
    return redirect(url_for("students.list_students"))


@bp.route("/health")
def health():
    get_db().execute("SELECT 1").fetchone()
    return jsonify(status="ok", version=current_app.config["APP_VERSION"])
