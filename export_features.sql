.headers on
.mode csv
.output ../loan-early-warning-app/loan_features.csv

SELECT lo.loan_id,
       ROUND(AVG(t.balance), 2) AS avg_balance,
       MIN(t.balance) AS min_balance,
       ROUND(1.0 * SUM(CASE WHEN t.balance < lo.payments THEN 1 ELSE 0 END) / COUNT(*), 4) AS low_balance_share,
       COUNT(*) AS n_transactions
FROM loan lo
JOIN trans t ON t.account_id = lo.account_id AND t.date < lo.date
GROUP BY lo.loan_id
ORDER BY lo.loan_id;

.output stdout