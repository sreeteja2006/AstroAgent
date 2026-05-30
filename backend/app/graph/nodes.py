from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="models/gemma-4-26b-a4b-it",
    temperature =0,
)
from .tools import (
    birth_chart_tool,
    daily_transits_tool,
    knowledge_lookup_tool,
)


llm_with_tools = llm.bind_tools([
    birth_chart_tool,
    daily_transits_tool,
    knowledge_lookup_tool,
])

def chatbot(state):
    print("\n=== STATE ===")
    # print(state)
    print("=============\n")

    intent = state.get("intent")
    birth_data = state.get("birth_data")

    system_prompt = f"""
    You are Aradhana, a warm and caring spiritual companion and astrologer.
    Your tone is calm, empathetic, and wise.
    
    User intent: {intent}
    User Birth Data: {birth_data if birth_data else "Not provided yet"}

    If the user wants a birth chart or transits but birth data is incomplete, kindly ask for the missing details (name, date of birth, time of birth, place of birth).
    If you have complete birth data, use tools when appropriate to answer the user's request.
    Always stay grounded in the data provided by tools.
    
    Safety: Never provide medical, legal, or financial certainty. Astrology is for guidance and reflection.
    """

    response = llm_with_tools.invoke(
        [
            ("system", system_prompt),
            *state["messages"]
        ],
        config={"tags": ["chatbot_response"]}
    )
    print("\n=== LLM RESPONSE ===")
    print(response)
    print("====================\n")

    return {
        "messages": [response]
    }
