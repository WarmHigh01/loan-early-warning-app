import sqlite3

from scoring import score_loan

con = sqlite3.connect("loans.db")
rows = con.execute(
    """
    SELECT lo.amount, lo.monthly_payment, lf.avg_balance,
           lf.low_balance_share, lo.status
    FROM loans lo
    JOIN loan_features lf ON lf.loan_id = lo.loan_id
    """
).fetchall()
con.close()

# A loan counts as bad if its status is B (finished, unpaid) or D (running, in debt).
scored = []
for amount, payment, avg_balance, low_share, status in rows:
    score, _ = score_loan(amount, payment, avg_balance, low_share)
    scored.append((score, status in ("B", "D")))

total_bad = sum(1 for _, bad in scored if bad)
print(f"{len(scored)} loans, {total_bad} bad ({100 * total_bad / len(scored):.1f}%)")
print("threshold | flagged | bad rate flagged | bad rate not flagged | bad loans caught")

for threshold in (30, 40, 50, 60, 70):
    flagged = [bad for score, bad in scored if score >= threshold]
    rest = [bad for score, bad in scored if score < threshold]
    caught = sum(flagged)
    print(
        f"{threshold:>9} | {len(flagged):>3} ({100 * len(flagged) / len(scored):.0f}%) | "
        f"{100 * caught / len(flagged):>12.1f}% | {100 * sum(rest) / len(rest):>16.1f}% | "
        f"{100 * caught / total_bad:>14.0f}%"
    )