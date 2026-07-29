import logging

logger = logging.getLogger(__name__)

def financial_risk_agent(state: dict) -> dict:
    app = state["application"]

    income = app.get("annual_income", 0)
    loan = app.get("loan_amount", 0)
    liabilities = app.get("existing_liabilities", 0)
    credit_score = app.get("credit_score", 300)
    tenure_months = app.get("tenure_months", 60)
    previous_defaults = app.get("previous_defaults", 0)
    active_loans = app.get("active_loans", 0)

    if income <= 0:
        dti = float('inf')
        risk_score = 1.0
    else:
        monthly_income = income / 12
        monthly_loan_payment = loan / tenure_months if tenure_months > 0 else loan
        monthly_liability_payment = liabilities / 60 if liabilities > 0 else 0
        total_monthly_debt = monthly_loan_payment + monthly_liability_payment

        dti = total_monthly_debt / monthly_income if monthly_income > 0 else float('inf')

        risk_score = min(max(dti / 3.5, 0), 1)

    credit_risk = 0.0
    if credit_score < 580:
        credit_risk = 0.3
    elif credit_score < 670:
        credit_risk = 0.15
    elif credit_score < 740:
        credit_risk = 0.05
    elif credit_score >= 740:
        credit_risk = 0.0

    default_risk = previous_defaults * 0.2
    loan_risk = min(active_loans * 0.05, 0.2)

    combined_risk = min(risk_score + credit_risk + default_risk + loan_risk, 1.0)

    dti_rounded = round(dti, 2) if dti != float('inf') else float('inf')

    logger.info(
        f"Risk analysis for {app.get('applicant_id')}: "
        f"DTI={dti_rounded}, CreditScore={credit_score}, Risk={combined_risk:.2f}"
    )

    return {
        "dti_ratio": dti_rounded,
        "risk_score": round(combined_risk, 2)
    }
