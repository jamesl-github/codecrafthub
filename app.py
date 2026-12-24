from flask import Flask, jsonify, request
from pathlib import Path
from datetime import datetime
import json
import os

app = Flask(__name__)

DATA_FILE = Path("data/courses.json")
VALID_STATUSES = {"Not Started", "In Progress", "Completed"}


def read_courses():
    """Read all courses from the JSON file."""
    if not DATA_FILE.exists():
        return []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_courses(courses):
    """Write courses to the JSON file."""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Write to a temporary file first, then replace the original.
    # This reduces the chance of leaving corrupted JSON if writing fails.
    temporary_file = DATA_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(courses, file, indent=2)

    os.replace(temporary_file, DATA_FILE)


def validate_course_data(data, partial=False):
    """Validate incoming course data."""
    required_fields = {
        "name",
        "description",
        "target_completion_date",
        "status"
    }

    if not partial:
        missing_fields = required_fields - data.keys()

        if missing_fields:
            return f"Missing fields: {', '.join(sorted(missing_fields))}"

    if "name" in data and not isinstance(data["name"], str):
        return "name must be a string"

    if "description" in data and not isinstance(data["description"], str):
        return "description must be a string"

    if "status" in data and data["status"] not in VALID_STATUSES:
        return (
            "status must be one of: "
            + ", ".join(sorted(VALID_STATUSES))
        )

    if "target_completion_date" in data:
        try:
            datetime.strptime(
                data["target_completion_date"],
                "%Y-%m-%d"
            )
        except ValueError:
            return "target_completion_date must use YYYY-MM-DD format"

    return None


@app.get("/api/courses")
def get_courses():
    courses = read_courses()
    return jsonify(courses)


@app.get("/api/courses/<int:course_id>")
def get_course(course_id):
    courses = read_courses()

    course = next(
        (course for course in courses if course["id"] == course_id),
        None
    )

    if course is None:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(course)


@app.post("/api/courses")
def create_course():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must contain JSON"}), 400

    validation_error = validate_course_data(data)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    courses = read_courses()

    new_id = max(
        (course["id"] for course in courses),
        default=0
    ) + 1

    new_course = {
        "id": new_id,
        "name": data["name"],
        "description": data["description"],
        "target_completion_date": data["target_completion_date"],
        "status": data["status"]
    }

    courses.append(new_course)
    write_courses(courses)

    return jsonify(new_course), 201


@app.put("/api/courses/<int:course_id>")
def replace_course(course_id):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must contain JSON"}), 400

    validation_error = validate_course_data(data)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    courses = read_courses()

    for index, course in enumerate(courses):
        if course["id"] == course_id:
            updated_course = {
                "id": course_id,
                "name": data["name"],
                "description": data["description"],
                "target_completion_date": data["target_completion_date"],
                "status": data["status"]
            }

            courses[index] = updated_course
            write_courses(courses)

            return jsonify(updated_course)

    return jsonify({"error": "Course not found"}), 404


@app.patch("/api/courses/<int:course_id>")
def update_course(course_id):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must contain JSON"}), 400

    validation_error = validate_course_data(data, partial=True)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    courses = read_courses()

    for course in courses:
        if course["id"] == course_id:
            allowed_fields = {
                "name",
                "description",
                "target_completion_date",
                "status"
            }

            for field in allowed_fields:
                if field in data:
                    course[field] = data[field]

            write_courses(courses)
            return jsonify(course)

    return jsonify({"error": "Course not found"}), 404


@app.delete("/api/courses/<int:course_id>")
def delete_course(course_id):
    courses = read_courses()

    remaining_courses = [
        course for course in courses
        if course["id"] != course_id
    ]

    if len(remaining_courses) == len(courses):
        return jsonify({"error": "Course not found"}), 404

    write_courses(remaining_courses)

    return jsonify({
        "message": "Course deleted successfully"
    })


if __name__ == "__main__":
    app.run(debug=True)

