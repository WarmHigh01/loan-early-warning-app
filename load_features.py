import csv
import sqlite3

con = sqlite3.connect("loans.db")

with open("schema.sql", encoding="utf-8") as f:
    con.executescript(f.read())

with open("loan_features.csv", newline="", encoding="utf-8") as f:
    rows = [
        (
            int(r["loan_id"]),
            float(r["avg_balance"]),
            float(r["min_balance"]),
            float(r["low_balance_share"]),
            int(r["n_transactions"]),
        )
        for r in csv.DictReader(f)
    ]

con.execute("DELETE FROM loan_features")
con.executemany("INSERT INTO loan_features VALUES (?, ?, ?, ?, ?)", rows)
con.commit()
print("Loaded features for", len(rows), "loans")
con.close()