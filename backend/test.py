from app.graph.graph import graph


user_data = {
    "name": "adios123",
    "date": "2004-05-12",
    "time": "14:30",
    "place": "Hyderabad, India",
}


response = graph.invoke(
    {
        "birth_data": user_data,
        "messages": [
            (
                "user",
                f"""
                User birth details:

                {user_data}

                Compute my birth chart and explain it.
                """
            )
        ],
    },
    config={"configurable": {"thread_id": "test_thread"}}
)

print(response)
