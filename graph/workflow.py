from langgraph.graph import StateGraph, START, END
from graph.state import MedicalState
from agents.input_handler import input_handler_agent
from agents.report_analyzer import report_analyzer_agent
from agents.doctor_recommender import doctor_recommender_agent
from agents.appointment_booking import appointment_booking_agent
from agents.notifier import notifier_agent

def build_analysis_app():
    builder = StateGraph(MedicalState)
    builder.add_node("input_handler", input_handler_agent)
    builder.add_node("analyzer", report_analyzer_agent)
    builder.add_node("doctor_recommender", doctor_recommender_agent)
    builder.add_edge(START, "input_handler")
    builder.add_edge("input_handler", "analyzer")
    builder.add_edge("analyzer", "doctor_recommender")
    builder.add_edge("doctor_recommender", END)
    return builder.compile()

def build_booking_app():
    builder = StateGraph(MedicalState)
    builder.add_node("booking", appointment_booking_agent)
    builder.add_node("notifier", notifier_agent)
    builder.add_edge(START, "booking")
    builder.add_edge("booking", "notifier")
    builder.add_edge("notifier", END)
    return builder.compile()

analysis_app = build_analysis_app()
booking_app = build_booking_app()
