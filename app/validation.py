"""Input checks for the student form."""
import re

DEPARTMENTS = [
    "Software Engineering",
    "Computer Science",
    "Information Technology",
    "Artificial Intelligence",
    "Electrical Engineering",
    "Business Administration",
]

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
REG_NO_RE = re.compile(r"^[A-Z0-9-]{3,20}$")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,99}$")
PHONE_RE = re.compile(r"^\+?[0-9 -]{7,15}$")


def clean_student_form(form):
    """Return (data, errors). `errors` maps a field name to a message."""
    data = {
        "reg_no": form.get("reg_no", "").strip().upper(),
        "name": " ".join(form.get("name", "").split()),
        "email": form.get("email", "").strip().lower(),
        "department": form.get("department", "").strip(),
        "semester": form.get("semester", "").strip(),
        "phone": form.get("phone", "").strip(),
    }
    errors = {}

    if not REG_NO_RE.match(data["reg_no"]):
        errors["reg_no"] = "Use 3-20 letters, digits or dashes (for example 02-131232-027)."
    if not NAME_RE.match(data["name"]):
        errors["name"] = "Enter a valid name (letters, spaces, dots, dashes only)."
    if not EMAIL_RE.match(data["email"]) or len(data["email"]) > 120:
        errors["email"] = "Enter a valid email address."
    if data["department"] not in DEPARTMENTS:
        errors["department"] = "Choose a department from the list."
    try:
        semester = int(data["semester"])
        if not 1 <= semester <= 8:
            raise ValueError
        data["semester"] = semester
    except ValueError:
        errors["semester"] = "Semester must be a number from 1 to 8."
    if data["phone"] and not PHONE_RE.match(data["phone"]):
        errors["phone"] = "Phone must have 7-15 digits (a leading + is allowed)."

    return data, errors
