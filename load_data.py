import csv
import sqlite3

DB_FILE = "loans.db"


def convert_date(yymmdd):
    """Turn 940105 into 1994-01-05."""
    s = f"{int(yymmdd):06d}"
    return f"19{s[0:2]}-{s[2:4]}-{s[4:6]}"


con = sqlite3.connect(DB_FILE)

with open("schema.sql", encoding="utf-8") as f:
    con.executescript(f.read())

with open("berka_loan.csv", newline="", encoding="utf-8") as f:
    rows = [
        (
            int(r["loan_id"]),
            int(r["account_id"]),
            convert_date(r["date"]),
            float(r["amount"]),
            int(r["duration"]),
            float(r["payments"]),
            r["status"],
        )
        for r in csv.DictReader(f)
    ]

con.execute("DELETE FROM loans")
con.executemany("INSERT INTO loans VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
con.commit()

count = con.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
print("Loaded", count, "loans")
con.close()