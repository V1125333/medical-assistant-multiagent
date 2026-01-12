from typing import TypedDict, List, Optional, Dict, Any, Literal

class MedicalState(TypedDict, total=False):
    report_file: Optional[str]
    report_text: Optional[str]
    summary: Optional[str]
    severity: Optional[Literal["normal", "mild", "critical"]]
    department: Optional[str]
    location: Optional[str]
    patient_name: Optional[str]
    doctors: Optional[List[Dict[str, Any]]]
    selected_doctor: Optional[Dict[str, Any]]
    appointment_date: Optional[str]
    appointment_time: Optional[str]
    appointment: Optional[Dict[str, Any]]
    notification_status: Optional[str]
    chat_history: List[str]
