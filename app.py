import sqlite3
from datetime import date

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)
DB_FILE = "loans.db"
ACTIONS = ["Contact customer", "Restructure payments", "No action"]


def get_db():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    return con


@app.route("/")
def review_list():
    """Show the flagged loans from the latest scoring run, highest risk first."""
    con = get_db()
    latest = con.execute("SELECT MAX(score_date) FROM risk_scores").fetchone()[0]
    rows = con.execute(
        """
        SELECT fl.flag_id, lo.loan_id, lo.status, lo.amount, lo.duration_months,
               rs.score, rs.reasons, fl.review_status
        FROM flags fl
        JOIN risk_scores rs ON rs.score_id = fl.score_id
        JOIN loans lo ON lo.loan_id = rs.loan_id
        WHERE rs.score_date = ?
        ORDER BY rs.score DESC, lo.loan_id
        """,
        (latest,),
    ).fetchall()
    con.close()
    return render_template("review.html", rows=rows, score_date=latest)


@app.route("/flag/<int:flag_id>", methods=["GET", "POST"])
def flag_detail(flag_id):
    """Show one flagged loan and let an analyst record a decision."""
    con = get_db()
    flag = con.execute(
        """
        SELECT fl.flag_id, fl.flagged_on, fl.review_status,
               lo.loan_id, lo.status, lo.amount, lo.duration_months,
               lo.monthly_payment, rs.score, rs.reasons
        FROM flags fl
        JOIN risk_scores rs ON rs.score_id = fl.score_id
        JOIN loans lo ON lo.loan_id = rs.loan_id
        WHERE fl.flag_id = ?
        """,
        (flag_id,),
    ).fetchone()
    if flag is None:
        con.close()
        abort(404)

    error = None
    if request.method == "POST":
        action = request.form.get("action", "")
        notes = request.form.get("notes", "").strip()
        analyst = request.form.get("analyst", "").strip()
        if action not in ACTIONS:
            error = "Choose an action."
        elif not analyst:
            error = "Enter your name."
        else:
            con.execute(
                "INSERT INTO decisions (flag_id, action, notes, decided_by, decided_on) "
                "VALUES (?, ?, ?, ?, ?)",
                (flag_id, action, notes, analyst, date.today().isoformat()),
            )
            con.execute(
                "UPDATE flags SET review_status = 'reviewed' WHERE flag_id = ?",
                (flag_id,),
            )
            con.commit()
            con.close()
            return redirect(url_for("review_list"))

    decisions = con.execute(
        """
        SELECT action, notes, decided_by, decided_on
        FROM decisions
        WHERE flag_id = ?
        ORDER BY decision_id DESC
        """,
        (flag_id,),
    ).fetchall()
    con.close()
    return render_template(
        "flag.html", flag=flag, decisions=decisions, actions=ACTIONS, error=error
    )


if __name__ == "__main__":
    app.run(debug=True)