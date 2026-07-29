import logging
from typing import Dict, Any
from services.claude_service import generate_explanation

logger = logging.getLogger(__name__)

def loan_decision_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    risk = state.get("risk_score", 1.0)
    stability = state.get("income_stability_score", 0.0)
    dti = state.get("dti_ratio", float('inf'))
    app = state.get("application", {})

    if risk < 0.4 and stability > 0.7 and dti < 3.5:
        decision = "APPROVED"
    elif risk > 0.8 or dti > 5:
        decision = "REJECTED"
    else:
        decision = "MANUAL_REVIEW"

    confidence = round(max(0, min(1, 1 - risk)), 2)

    prompt = f"""
    You are a professional loan approval AI system. Provide a concise, professional explanation.

    Applicant: {app.get('applicant_name', 'N/A')}

    Financial Metrics:
    - Risk Score: {risk:.2f}/1.0
    - Income Stability: {stability:.2f}/1.0
    - Debt-to-Income Ratio: {dti:.2f}
    - Credit Score: {app.get('credit_score', 'N/A')}

    Decision: {decision}

    Provide a brief explanation (max 3 sentences):
    1. Primary reason for decision
    2. Key risk factors
    3. Recommendation for human review (if applicable)
    """

    try:
        explanation = generate_explanation(prompt)
    except Exception as e:
        logger.warning(f"Failed to generate explanation, using default: {e}")
        explanation = f"Decision: {decision}. Risk Score: {risk:.2f}, Income Stability: {stability:.2f}"

    logger.info(
        f"Decision for {app.get('applicant_id')}: {decision} "
        f"(Risk={risk:.2f}, Stability={stability:.2f}, Confidence={confidence})"
    )

    return {
        "decision": decision,
        "confidence": confidence,
        "explanation": explanation
    }