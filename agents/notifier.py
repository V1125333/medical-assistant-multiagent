from graph.state import MedicalState

def notifier_agent(state: MedicalState) -> MedicalState:
    appointment = state.get("appointment")

    if not appointment:
        state.setdefault("chat_history", []).append(
            "Notification skipped. No appointment found."
        )
        state["notification_status"] = "skipped"
        return state

    state["notification_status"] = "sent"
    state.setdefault("chat_history", []).append(
        "Notification marked as sent for patient and doctor."
    )
    return state
