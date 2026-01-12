import json
import uuid
from pathlib import Path
from datetime import datetime
from graph.state import MedicalState

AVAILABILITY_FILE = Path("data/doctor_availability.json")

def appointment_booking_agent(state: MedicalState) -> MedicalState:
    selected_doctor = state.get("selected_doctor")
    appointment_date = state.get("appointment_date")
    appointment_time = state.get("appointment_time")

    if not selected_doctor:
        state.setdefault("chat_history", []).append(
            "Appointment booking skipped. No doctor selected."
        )
        return state

    doctor_id = selected_doctor.get("doctor_id")

    if not doctor_id or not appointment_date or not appointment_time:
        state.setdefault("chat_history", []).append(
            "Incomplete appointment details."
        )
        return state

    try:
        with AVAILABILITY_FILE.open(encoding="utf-8") as f:
            availability = json.load(f)

        doctor_slots = availability.get(doctor_id, {})
        date_slots = doctor_slots.get(appointment_date, [])

        if appointment_time not in date_slots:
            state.setdefault("chat_history", []).append(
                "Selected time slot is not available."
            )
            return state

        date_slots.remove(appointment_time)
        availability[doctor_id][appointment_date] = date_slots

        with AVAILABILITY_FILE.open("w", encoding="utf-8") as f:
            json.dump(availability, f, indent=2)

        appointment = {
            "appointment_id": str(uuid.uuid4())[:8],
            "doctor": selected_doctor,
            "date": appointment_date,
            "time": appointment_time,
            "created_at": datetime.utcnow().isoformat()
        }

        state["appointment"] = appointment

        state.setdefault("chat_history", []).append(
            "Appointment booked successfully."
        )

    except Exception as e:
        state.setdefault("chat_history", []).append(
            f"Appointment booking failed: {str(e)}"
        )

    return state
