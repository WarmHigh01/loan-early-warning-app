CREATE TABLE IF NOT EXISTS loans (
    loan_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL,
    loan_date TEXT NOT NULL,
    amount REAL NOT NULL,
    duration_months INTEGER NOT NULL,
    monthly_payment REAL NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS risk_scores (
    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
    loan_id INTEGER NOT NULL REFERENCES loans(loan_id),
    score_date TEXT NOT NULL,
    score REAL NOT NULL,
    reasons TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS flags (
    flag_id INTEGER PRIMARY KEY AUTOINCREMENT,
    score_id INTEGER NOT NULL REFERENCES risk_scores(score_id),
    flagged_on TEXT NOT NULL,
    review_status TEXT NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS decisions (
    decision_id INTEGER PRIMARY KEY AUTOINCREMENT,
    flag_id INTEGER NOT NULL REFERENCES flags(flag_id),
    action TEXT NOT NULL,
    notes TEXT,
    decided_by TEXT NOT NULL,
    decided_on TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS loan_features (
    loan_id INTEGER PRIMARY KEY REFERENCES loans(loan_id),
    avg_balance REAL NOT NULL,
    min_balance REAL NOT NULL,
    low_balance_share REAL NOT NULL,
    n_transactions INTEGER NOT NULL
);