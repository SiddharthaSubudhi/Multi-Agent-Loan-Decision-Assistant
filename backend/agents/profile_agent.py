import logging

logger = logging.getLogger(__name__)

def applicant_profile_agent(state: dict) -> dict:
    app = state["application"]

    income = app.get("annual_income", 0)
    years = app.get("years_employed", 0)
    employment_type = app.get("employment_type", "Unknown")
    payment_history = app.get("payment_history", "Unknown")
    previous_defaults = app.get("previous_defaults", 0)
    age = app.get("age", 0)

    stability = 0.4
    if years >= 5:
        stability = 0.9
    elif years >= 2:
        stability = 0.7

    if employment_type == "Self-Employed":
        stability *= 0.8
    elif employment_type == "Retired":
        stability *= 0.85

    if payment_history == "Good":
        stability = min(stability + 0.1, 1.0)
    elif payment_history == "Poor":
        stability = max(stability - 0.2, 0.0)

    if previous_defaults > 0:
        stability = max(stability - (0.1 * previous_defaults), 0.0)

    if age < 25:
        stability *= 0.85
    elif age > 60:
        stability *= 0.9

    employment_risk = "Low" if stability >= 0.7 else "Medium" if stability >= 0.4 else "High"

    summary = (
        f"Applicant: {app.get('applicant_name', 'N/A')}, Age {age}, "
        f"Annual Income: ${income:,.0f}, "
        f"Employment: {employment_type} ({years} years), "
        f"Payment History: {payment_history}, "
        f"Previous Defaults: {previous_defaults}"
    )

    logger.info(f"Profile analysis: {app.get('applicant_id')} - Stability: {stability:.2f}")

    return {
        "income_stability_score": round(stability, 2),
        "employment_risk": employment_risk,
        "profile_summary": summary
    }