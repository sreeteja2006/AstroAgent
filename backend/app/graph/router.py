from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from typing import Literal, Optional
from .state import AstroState

class IntentResponse(BaseModel):
    intent: Literal["birth_chart", "transits", "knowledge", "chat"] = Field(description="The user's intent")
    extracted_birth_data: Optional[dict] = Field(description="Extracted birth data from the message, if any. Fields: name, date (YYYY-MM-DD), time (HH:MM), place")

llm = ChatGoogleGenerativeAI(model="models/gemma-4-26b-a4b-it", temperature=0)
structured_llm = llm.with_structured_output(IntentResponse)

def route_intent(state: AstroState):
    last_message = state["messages"][-1]
    
    if isinstance(last_message, tuple):
        content = last_message[1]
    else:
        content = last_message.content

    prompt = f"""
    Analyze the user message and determine their intent.
    Also, extract any birth data if provided (name, date, time, place).
    
    User message: {content}
    
    Intents:
    - birth_chart: Requesting a natal/birth chart.
    - transits: Asking about today's energy, transits, or horoscope.
    - knowledge: Asking about astrological meanings, signs, or general knowledge.
    - chat: General conversation or if intent is unclear.
    """
    
    response = structured_llm.invoke(prompt)
    
    update = {"intent": response.intent}
    if response.extracted_birth_data:
        # Merge with existing birth_data if some fields are missing
        current_data = state.get("birth_data") or {}
        new_data = {**current_data, **{k: v for k, v in response.extracted_birth_data.items() if v}}
        if all(k in new_data for k in ["name", "date", "time", "place"]):
            update["birth_data"] = new_data
            
    return update
