import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

from db import get_collection
from export_csv import export_to_csv
from user import EXPENSE_CATEGORIES, User

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret")


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        try:
            expenses = {}
            for cat in EXPENSE_CATEGORIES:
                # amount counts only if its checkbox is ticked
                if request.form.get(f"chk_{cat}"):
                    expenses[cat] = request.form.get(f"amt_{cat}") or 0
            user = User(
                age=request.form["age"],
                gender=request.form["gender"],
                total_income=request.form["total_income"],
                expenses=expenses,
            )
        except (ValueError, KeyError) as e:
            flash(f"Invalid input: {e}", "error")
            return render_template("index.html", categories=EXPENSE_CATEGORIES), 400

        doc = user.to_document()
        doc["submitted_at"] = datetime.now(timezone.utc)
        get_collection().insert_one(doc)
        return redirect(url_for("success"))
    return render_template("index.html", categories=EXPENSE_CATEGORIES)


@app.route("/success")
def success():
    return render_template("success.html")


@app.route("/export")
def export():
    n = export_to_csv()
    return f"Exported {n} records to data/users.csv"


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(debug=True)
