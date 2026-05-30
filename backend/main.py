from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
import json

from app.graph.graph import graph

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    birth_data: dict | None = None
    thread_id: str = "default"

@app.post("/api/chat")
async def chat(request: ChatRequest):
    async def stream_generator():
        config = {"configurable": {"thread_id": request.thread_id}}
        
        inputs = {
            "messages": [("user", request.message)],
        }
        if request.birth_data:
            inputs["birth_data"] = request.birth_data

        try:
            async for event in graph.astream_events(inputs, config, version="v2"):
                # yield f"data: {json.dumps({'type': 'debug', 'event': event['event'], 'name': event.get('name')})}\n\n"
                
                if event["event"] == "on_chat_model_stream":
                    # Only stream tokens from the actual chatbot reply
                    if "chatbot_response" not in event.get("tags", []):
                        continue
                        
                    content = event["data"]["chunk"].content
                    text = ""
                    if isinstance(content, str):
                        text = content
                    elif isinstance(content, list):
                        for part in content:
                            if isinstance(part, str):
                                text += part
                            elif isinstance(part, dict) and "text" in part:
                                text += part["text"]
                    
                    if text:
                        yield f"data: {json.dumps({'type': 'token', 'content': text})}\n\n"
                        
                elif event["event"] == "on_tool_start":
                    yield f"data: {json.dumps({'type': 'tool_start', 'name': event['name']})}\n\n"
                elif event["event"] == "on_tool_end":
                    yield f"data: {json.dumps({'type': 'tool_end', 'name': event['name']})}\n\n"
                
                elif event["event"] == "on_chat_model_end":
                    # If the model doesn't stream (e.g. final response after tool), 
                    # we might get the content here.
                    content = event["data"]["output"].content
                    # But we only want to yield if we didn't already stream it 
                    # (astream_events handles this usually, but let's be safe)
                    # Actually, if it's a tool call, we don't want to yield it as text.
                    pass
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
            
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(stream_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
