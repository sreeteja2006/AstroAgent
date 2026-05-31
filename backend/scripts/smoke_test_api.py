import httpx
import json
import time

def test_stream():
    url = "http://127.0.0.1:8000/api/chat"
    payload = {
        "message": "Compute my birth chart and explain it.",
        "birth_data": {
            "name": "adios123",
            "date": "2004-05-12",
            "time": "14:30",
            "place": "Hyderabad, India"
        },
        "thread_id": f"test_stream_{int(time.time())}"
    }

    print("[*] [API] Initializing request...")
    try:
        with httpx.stream("POST", url, json=payload, timeout=60.0) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data_str = line[len("data: "):]
                    try:
                        data = json.loads(data_str)
                        if data["type"] == "token":
                            print(data["content"], end="", flush=True)
                        elif data["type"] == "tool_start":
                            print(f"\n[~] [TOOL:START] {data['name']}")
                        elif data["type"] == "tool_end":
                            print(f"[+] [TOOL:END]   {data['name']}")
                        elif data["type"] == "done":
                            print("\n[*] [API] Stream complete.")
                    except json.JSONDecodeError:
                        pass
    except Exception as e:
        print(f"\n[!] [ERR] Connection failed: {e}")

if __name__ == "__main__":
    test_stream()
