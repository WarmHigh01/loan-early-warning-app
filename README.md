# Loan early-warning app

A small web app that scores active bank loans for risk, shows analysts a ranked review list with the reasons for each flag, and records their decisions as an audit history.

It is a first working version of the system specified in my business analysis case, [loan-early-warning](https://github.com/WarmHigh01/loan-early-warning). It is built with Python, Flask and SQLite on the public Berka dataset (anonymised data from a Czech bank, 1993 to 1998). It is a portfolio project, not a real bank system.

## What it does

- Scores every active loan (status C, running, or D, running in debt) from 0 to 100.
- Flags loans scoring 60 or more and ranks them from highest risk down.
- Shows why each loan was flagged.
- Lets an analyst record a decision (contact customer, restructure payments, no action) with notes.
- Keeps every decision and never overwrites one. Re-scoring is refused for a day that already has decisions.

**Not built yet:** the weekly manager summary (a "Could" in the requirements), user logins and the POPIA data protection controls.

## How the score works

| Factor | Points |
|---|---|
| Loan size | 25 if 200k or more, 10 if 100k to under 200k |
| Payment burden (monthly payment divided by average balance before the loan) | 35 if 12% or more, 10 if 6% to under 12% |
| Low-balance share (share of earlier transactions where the balance was below the monthly payment) | 40 if 3% or more, 10 if 1% to under 3% |

Loan size can add at most 25 points, so size alone can never reach the flag line of 60. This meets the requirement that the score must not rely on loan size alone, and a test checks it. The loan's own status is never used as an input, because it records the outcome.

## Does the score work?

`backtest.py` scores all 682 loans and compares the result with what happened (76 loans, 11.1%, ended up bad: status B or D).

| Flag line | Loans flagged | Bad rate, flagged | Bad rate, not flagged | Bad loans caught |
|---|---|---|---|---|
| 30 | 409 (60%) | 17.1% | 2.2% | 92% |
| 40 | 333 (49%) | 20.7% | 2.0% | 91% |
| 50 | 222 (33%) | 27.5% | 3.3% | 80% |
| 60 | 170 (25%) | 30.0% | 4.9% | 67% |
| 70 | 123 (18%) | 36.6% | 5.5% | 59% |

I use 60. It flags about a quarter of loans, 30.0% of those went bad against 4.9% of the rest, and it catches 67% of all bad loans. In the business case the credit risk manager owns this line.

## Limits

- The points were chosen by looking at the same 682 loans used in the backtest, so the results are optimistic. A proper test needs later loans the score has not seen.
- Only 76 loans went bad, so the patterns are associations, not causes.
- The factors use account history from before the loan, as a stand-in for what a live system would see.
- Some flagged loans are already in debt (status D). The review list shows each loan's status for that reason.
- The analyst types their name, there is no login, and Flask's development server is not for production.

## Run it

```
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python load_data.py
python load_features.py
python scoring.py
python app.py
```

Then open http://127.0.0.1:5000. Run the tests with `python -m pytest` and the backtest with `python backtest.py`.

`berka_loan.csv` is the loan table of the Berka dataset. `loan_features.csv` comes from `export_features.sql`, run against the database built in my [sql-practise](https://github.com/WarmHigh01/sql-practise) project.

## What it looks like

![The review list: flagged loans ranked by risk, with reasons](review_list.png)