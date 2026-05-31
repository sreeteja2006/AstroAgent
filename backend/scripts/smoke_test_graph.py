from app.graph.graph import graph
import json

user_data = {
    "name": "adios123",
    "date": "2004-05-12",
    "time": "14:30",
    "place": "Hyderabad, India",
}

print("[*] [TEST] Invoking graph for birth chart...")
response = graph.invoke(
    {
        "birth_data": user_data,
        "messages": [
            (
                "user",
                f"Compute my birth chart and explain it for {user_data['name']}."
            )
        ],
    },
    config={"configurable": {"thread_id": "test_thread"}}
)

last_msg = response["messages"][-1].content
print(f"\n[+] [RESULT] Final Agent Response:\n{last_msg}")
