import os
import json
from dotenv import load_dotenv

load_dotenv()

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from graph.state import MedicalState

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    temperature=0.2,
    api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"),
)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical report assistant.

Rules:
- Do NOT provide diagnosis or treatment advice
- Use simple, non-technical language
- Be concise
- Output ONLY valid JSON
- Do not add explanations outside JSON

Required JSON format (example):
{{"summary":"...","severity":"normal|mild|critical","department":"..."}}

Medical Report:
\"\"\"{report_text}\"\"\"
"""
)



def report_analyzer_agent(state: MedicalState) -> MedicalState:
    report_text = state.get("report_text")

    if not report_text:
        state.setdefault("chat_history", []).append(
            "No report text available for analysis."
        )
        return state

    try:
        chain = prompt | llm
        response = chain.invoke({"report_text": report_text})

        raw_output = response.content.strip()

        if raw_output.startswith("```"):
            raw_output = raw_output.strip("`")
            if raw_output.lower().startswith("json"):
                raw_output = raw_output[4:].strip()

        data = json.loads(raw_output)

        state["summary"] = data.get("summary")
        state["severity"] = data.get("severity")
        state["department"] = data.get("department")

        state.setdefault("chat_history", []).append(
            "Medical report analyzed successfully."
        )

    except Exception as e:
        state.setdefault("chat_history", []).append(
            f"Medical analysis failed: {str(e)}"
        )

    return state
