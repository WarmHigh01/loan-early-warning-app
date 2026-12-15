from scoring import FLAG_THRESHOLD, score_loan


def test_size_alone_never_triggers_a_flag():
    # Biggest loan, healthy account: no payment burden, no low balances.
    score, reasons = score_loan(
        amount=500000, monthly_payment=1000, avg_balance=50000, low_balance_share=0.0
    )
    assert score < FLAG_THRESHOLD
    assert "Large loan" in reasons


def test_risky_account_behaviour_is_flagged():
    # Payment is 20% of the balance and the balance is often too low.
    score, reasons = score_loan(
        amount=250000, monthly_payment=8000, avg_balance=40000, low_balance_share=0.10
    )
    assert score == 100
    assert score >= FLAG_THRESHOLD
    assert "payment burden" in reasons


def test_small_safe_loan_scores_zero():
    score, reasons = score_loan(
        amount=20000, monthly_payment=800, avg_balance=40000, low_balance_share=0.0
    )
    assert score == 0
    assert reasons == ""


def test_middle_tiers_add_up():
    # 10 for size, 10 for an 8% burden, 10 for a 2% low-balance share.
    score, reasons = score_loan(
        amount=150000, monthly_payment=4000, avg_balance=50000, low_balance_share=0.02
    )
    assert score == 30
    assert "Moderate payment burden" in reasons