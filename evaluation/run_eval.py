import json
import time
import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
import sys

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from backend.app.graph.graph import graph
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

load_dotenv("backend/.env")

CACHE_FILE = Path("evaluation/eval_cache.json")

def load_cache():
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text())
        except:
            return {}
    return {}

def save_cache(cache):
    CACHE_FILE.write_text(json.dumps(cache, indent=2))

def on_retry(retry_state):
    print(f"  Rate limit hit. Retrying in {retry_state.next_action.sleep} seconds... (Attempt {retry_state.attempt_number})")

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=5, max=60),
    retry=retry_if_exception_type(Exception),
    before_sleep=on_retry
)
async def get_agent_response(user_input, config):
    tool_calls = []
    final_response = ""
    total_input_tokens = 0
    total_output_tokens = 0
    
    async for event in graph.astream_events(
        {"messages": [("user", user_input)]}, 
        config, 
        version="v2"
    ):
        if event["event"] == "on_tool_start":
            tool_calls.append(event["name"])
        elif event["event"] == "on_chat_model_end":
            usage = event["data"]["output"].usage_metadata
            if usage:
                total_input_tokens += usage.get("input_tokens", 0)
                total_output_tokens += usage.get("output_tokens", 0)
            
            content = event["data"]["output"].content
            if isinstance(content, str):
                final_response += content
            elif isinstance(content, list):
                for part in content:
                    if isinstance(part, str):
                        final_response += part
                    elif isinstance(part, dict) and "text" in part:
                        final_response += part["text"]
    
    state = await graph.aget_state(config)
    actual_intent = state.values.get("intent")
    
    return {
        "intent": actual_intent,
        "tool_calls": tool_calls,
        "response": final_response,
        "input_tokens": total_input_tokens,
        "output_tokens": total_output_tokens
    }

async def run_eval():
    golden_set_path = Path("evaluation/golden_set.jsonl")
    cache = load_cache()
    results = []
    
    if not golden_set_path.exists():
        print(f"Error: {golden_set_path} not found")
        return

    with open(golden_set_path, "r") as f:
        lines = f.readlines()
        
    for line in lines:
        if not line.strip(): continue
        case = json.loads(line)
        user_input = case["input"]
        print(f"Testing: {user_input[:50]}...")
        
        if user_input in cache:
            print("  (Using cached response)")
            data = cache[user_input]
            latency = 0
        else:
            start_time = time.time()
            config = {"configurable": {"thread_id": f"eval_{int(start_time)}"}}
            try:
                data = await get_agent_response(user_input, config)
                latency = time.time() - start_time
                cache[user_input] = data
                save_cache(cache)
                # Success - wait a bit to avoid immediate rate limit on next call
                await asyncio.sleep(2)
            except Exception as e:
                print(f"  Final Error after retries: {e}")
                results.append({
                    "input": user_input, 
                    "error": str(e), 
                    "success": False,
                    "intent_match": False,
                    "tool_match": False,
                    "latency": time.time() - start_time if 'start_time' in locals() else 0
                })
                continue

        intent_match = data["intent"] == case["expected_intent"]
        tool_match = (len(data["tool_calls"]) > 0) == case["requires_tools"]
        
        results.append({
            "input": user_input,
            "latency": latency,
            "input_tokens": data.get("input_tokens", 0),
            "output_tokens": data.get("output_tokens", 0),
            "tool_calls": data["tool_calls"],
            "intent_match": intent_match,
            "tool_match": tool_match,
            "success": intent_match and tool_match,
            "response": data["response"][:100] + "..."
        })

    # Print Scorecard
    print("\n" + "="*85)
    print(f"{'ASTROAGENT EVALUATION SCORECARD':^85}")
    print("="*85)
    
    total = len(results)
    successful = sum(1 for r in results if r.get("success"))
    avg_latency = sum(r.get("latency", 0) for r in results if r.get("latency", 0) > 0) / (sum(1 for r in results if r.get("latency", 0) > 0) or 1)
    
    print(f"Total Cases: {total}")
    print(f"Overall Success Rate: {successful/total:.2%}")
    print(f"Average Latency (non-cached): {avg_latency:.2f}s")
    print("-" * 85)
    print(f"{'Input':<45} | {'Intent':<7} | {'Tool':<5} | {'Lat':<8}")
    for r in results:
        intent_mark = "✅" if r.get("intent_match") else "❌"
        tool_mark = "✅" if r.get("tool_match") else "❌"
        lat_val = r.get("latency", 0)
        lat = f"{lat_val:.1f}s" if lat_val > 0 else "cached"
        print(f"{r['input'][:45]:<45} | {intent_mark:<7} | {tool_mark:<5} | {lat:<8}")
    print("="*85)

if __name__ == "__main__":
    asyncio.run(run_eval())
