import json
from pathlib import Path
from typing import Any, Dict, List
from graph.state import MedicalState

ROOT_DIR = Path(__file__).resolve().parents[1]  # project root
DOCTORS_FILE = ROOT_DIR / "data" / "doctors.json"

def _norm(text: str) -> str:
    return (text or "").strip().lower()

def _norm_department(dep: str) -> str:
    d = _norm(dep)
    d = d.replace("&", "and").replace("-", " ").replace("/", " ")
    d = " ".join(d.split())

    mapping = {
        "ent": "ent",
        "ear nose throat": "ent",
        "ear nose and throat": "ent",
        "general medicine": "general_medicine",
        "general physician": "general_medicine",
        "internal medicine": "general_medicine",
        "ortho": "orthopedics",
        "orthopaedics": "orthopedics",
        "obgyn": "gynecology",
        "ob gyn": "gynecology",
        "gyn": "gynecology",
        "eye": "ophthalmology",
    }
    if d in mapping:
        return mapping[d]
    return d.replace(" ", "_")

def doctor_recommender_agent(state: MedicalState) -> MedicalState:
    department = state.get("department")
    location = state.get("location")

    state.setdefault("chat_history", []).append("Doctor recommender started.")

    if not department or not location:
        state.setdefault("chat_history", []).append(
            f"Doctor recommendation skipped. department={department}, location={location}"
        )
        state["doctors"] = []
        return state

    dept = _norm_department(str(department))
    loc = _norm(str(location))

    try:
        if not DOCTORS_FILE.exists():
            state.setdefault("chat_history", []).append(
                f"doctors.json not found at: {DOCTORS_FILE}"
            )
            state["doctors"] = []
            return state

        doctors: List[Dict[str, Any]] = json.loads(DOCTORS_FILE.read_text(encoding="utf-8"))

        matched = [
            d for d in doctors
            if _norm(str(d.get("department", ""))) == dept
            and _norm(str(d.get("city", ""))) == loc
        ]

        matched.sort(key=lambda x: int(x.get("experience_years", 0)), reverse=True)
        state["doctors"] = matched
        state.setdefault("chat_history", []).append(
            f"Doctor recommender finished. dept={dept}, city={loc}, matched={len(matched)}"
        )

    except Exception as e:
        state.setdefault("chat_history", []).append(f"Doctor recommender error: {str(e)}")
        state["doctors"] = []

    return state
