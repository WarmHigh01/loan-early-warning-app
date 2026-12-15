import sqlite3
from datetime import date

DB_FILE = "loans.db"
FLAG_THRESHOLD = 60  # loans at or above this score go on the review list


def score_loan(amount, monthly_payment, avg_balance, low_balance_share):
    """Return (score, reasons) for one loan. The maximum score is 100."""
    score = 0
    reasons = []

    if amount >= 200000:
        score += 25
        reasons.append("Large loan (200k or more)")
    elif amount >= 100000:
        score += 10
        reasons.append("Medium-large loan (100k to 200k)")

    burden = monthly_payment / max(avg_balance, 1)
    if burden >= 0.12:
        score += 35
        reasons.append(f"High payment burden ({burden:.0%} of average balance)")
    elif burden >= 0.06:
        score += 10
        reasons.append(f"Moderate payment burden ({burden:.0%} of average balance)")

    if low_balance_share >= 0.03:
        score += 40
        reasons.append(
            f"Balance often below the monthly payment ({low_balance_share:.1%} of transactions)"
        )
    elif low_balance_share >= 0.01:
        score += 10
        reasons.append(
            f"Balance sometimes below the monthly payment ({low_balance_share:.1%} of transactions)"
        )

    return score, "; ".join(reasons)


def run_scoring(today=None):
    """Score every active loan (status C or D) and flag the risky ones."""
    today = today or date.today().isoformat()
    con = sqlite3.connect(DB_FILE)

    # Never wipe scores that analysts have already acted on (audit history).
    reviewed = con.execute(
        """
        SELECT COUNT(*)
        FROM decisions d
        JOIN flags fl ON fl.flag_id = d.flag_id
        JOIN risk_scores rs ON rs.score_id = fl.score_id
        WHERE rs.score_date = ?
        """,
        (today,),
    ).fetchone()[0]
    if reviewed:
        print(f"Decisions already exist for {today}. Not re-scoring, to protect the audit history.")
        con.close()
        return

    # Safe to re-run before any decisions exist: clear today's scores and flags.
    con.execute(
        "DELETE FROM flags WHERE score_id IN "
        "(SELECT score_id FROM risk_scores WHERE score_date = ?)",
        (today,),
    )
    con.execute("DELETE FROM risk_scores WHERE score_date = ?", (today,))

    loans = con.execute(
        """
        SELECT lo.loan_id, lo.amount, lo.monthly_payment,
               lf.avg_balance, lf.low_balance_share
        FROM loans lo
        JOIN loan_features lf ON lf.loan_id = lo.loan_id
        WHERE lo.status IN ('C', 'D')
        """
    ).fetchall()

    flagged = 0
    for loan_id, amount, payment, avg_balance, low_share in loans:
        score, reasons = score_loan(amount, payment, avg_balance, low_share)
        cur = con.execute(
            "INSERT INTO risk_scores (loan_id, score_date, score, reasons) VALUES (?, ?, ?, ?)",
            (loan_id, today, score, reasons),
        )
        if score >= FLAG_THRESHOLD:
            con.execute(
                "INSERT INTO flags (score_id, flagged_on) VALUES (?, ?)",
                (cur.lastrowid, today),
            )
            flagged += 1

    con.commit()
    print(f"Scored {len(loans)} active loans, flagged {flagged}")

    top = con.execute(
        """
        SELECT lo.loan_id, lo.status, rs.score, rs.reasons
        FROM flags fl
        JOIN risk_scores rs ON rs.score_id = fl.score_id
        JOIN loans lo ON lo.loan_id = rs.loan_id
        WHERE rs.score_date = ?
        ORDER BY rs.score DESC, lo.loan_id
        LIMIT 5
        """,
        (today,),
    ).fetchall()
    for loan_id, status, score, reasons in top:
        print(f"Loan {loan_id} (status {status}) score {score}: {reasons}")
    con.close()


if __name__ == "__main__":
    run_scoring()