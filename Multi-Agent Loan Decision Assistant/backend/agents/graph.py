from langgraph.graph import StateGraph, START, END
from agents.state import LoanAgentState
from agents.profile_agent import applicant_profile_agent
from agents.risk_agent import financial_risk_agent
from agents.decision_agent import loan_decision_agent
from agents.notification_agent import notification_agent

def build_graph():
    builder = StateGraph(LoanAgentState)

    builder.add_node("profile", applicant_profile_agent)
    builder.add_node("risk", financial_risk_agent)
    builder.add_node("loan_decision", loan_decision_agent)
    builder.add_node("notify", notification_agent)

    builder.set_entry_point("profile")
    builder.add_edge("profile", "risk")
    builder.add_edge("risk", "loan_decision")
    builder.add_edge("loan_decision", "notify")
    builder.set_finish_point("notify")

    return builder.compile()

graph = build_graph()