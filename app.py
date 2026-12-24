
from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)

CSV_FILE = "student.csv"


@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    error = None

    # Student Form Submission
    if request.method == "POST":

        try:
            name = request.form.get("name", "").strip()

            if not name:
                raise ValueError("Please enter student name.")

            subjects = {
                "Mathematics": float(request.form["math"]),
                "Science": float(request.form["science"]),
                "English": float(request.form["english"]),
                "Computer": float(request.form["computer"])
            }

            # Validate Marks
            if any(mark < 0 or mark > 100 for mark in subjects.values()):
                raise ValueError("Marks must be between 0 and 100.")

            # Calculate Result
            total = sum(subjects.values())
            percentage = total / 4

            if percentage >= 75:
                grade = "A"
            elif percentage >= 60:
                grade = "B"
            elif percentage >= 40:
                grade = "C"
            else:
                grade = "Needs Improvement"

            status = "Pass" if all(
                mark >= 35 for mark in subjects.values()
            ) else "Fail"

            result = {
                "name": name,
                "subjects": subjects,
                "total": round(total, 2),
                "percentage": round(percentage, 2),
                "grade": grade,
                "status": status
            }

            # Save Student Data
            record = {
                "Student Name": name,
                **subjects,
                "Total Marks": round(total, 2),
                "Percentage": round(percentage, 2),
                "Grade": grade,
                "Status": status
            }

            new_data = pd.DataFrame([record])

            if os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > 0:
                new_data.to_csv(
                    CSV_FILE,
                    mode="a",
                    header=False,
                    index=False
                )
            else:
                new_data.to_csv(CSV_FILE, index=False)

        except ValueError as e:
            error = str(e)

        except Exception as e:
            error = "Something went wrong: " + str(e)

    # Read Student Records
    records = []

    if os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > 0:
        df = pd.read_csv(CSV_FILE)
        df = df.fillna("")
        records = df.to_dict(orient="records")

    # Dashboard Analytics
    total_students = len(records)

    if total_students > 0:

        average_percentage = round(
            sum(float(s["Percentage"]) for s in records)
            / total_students, 2
        )

        highest_percentage = max(
            float(s["Percentage"]) for s in records
        )

        pass_students = sum(
            1 for s in records if s["Status"] == "Pass"
        )

        fail_students = total_students - pass_students

    else:
        average_percentage = 0
        highest_percentage = 0
        pass_students = 0
        fail_students = 0

    # Display Dashboard
    return render_template(
        "index.html",
        result=result,
        error=error,
        records=records,
        total_students=total_students,
        average_percentage=average_percentage,
        highest_percentage=highest_percentage,
        pass_students=pass_students,
        fail_students=fail_students
    )


if __name__ == "__main__":
    app.run(debug=True)
