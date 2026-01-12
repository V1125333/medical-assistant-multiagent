from pathlib import Path
from typing import cast
from pypdf import PdfReader
from PIL import Image
import pytesseract

from graph.state import MedicalState

def input_handler_agent(state: MedicalState) -> MedicalState:
    report_path = state.get("report_file")

    if not report_path:
        state.setdefault("chat_history", []).append(
            "No medical report file was provided."
        )
        return state

    path = Path(cast(str, report_path))
    extracted_text = ""

    try:
        if path.suffix.lower() == ".pdf":
            reader = PdfReader(path)
            for page in reader.pages:
                extracted_text += (page.extract_text() or "") + "\n"
        elif path.suffix.lower() in [".png", ".jpg", ".jpeg"]:
            image = Image.open(path)
            extracted_text = pytesseract.image_to_string(image)
        else:
            extracted_text = path.read_text(encoding="utf-8", errors="ignore")

    except Exception as e:
        state.setdefault("chat_history", []).append(
            f"Failed to read medical report: {str(e)}"
        )
        return state

    state["report_text"] = extracted_text.strip()

    state.setdefault("chat_history", []).append(
        "Medical report successfully processed and text extracted."
    )

    return state
