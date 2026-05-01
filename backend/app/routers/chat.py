import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from app.models.chat import ChatRequest
from app.agent.graph import agent

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])


async def _event_stream(message: str):
    messages = [HumanMessage(content=message)]
    try:
        async for event in agent.astream_events({"messages": messages}, version="v2"):
            kind = event["event"]

            if kind == "on_tool_start":
                yield _sse({
                    "type": "trace",
                    "step": "tool_start",
                    "tool": event["name"],
                    "input": str(event.get("data", {}).get("input", ""))[:300],
                })

            elif kind == "on_tool_end":
                yield _sse({
                    "type": "trace",
                    "step": "tool_end",
                    "tool": event["name"],
                    "output": str(event.get("data", {}).get("output", ""))[:500],
                })

            elif kind == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                if chunk and hasattr(chunk, "content") and chunk.content:
                    content = chunk.content
                    if isinstance(content, list):
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                yield _sse({"type": "token", "content": block["text"]})
                    elif isinstance(content, str):
                        yield _sse({"type": "token", "content": content})

    except Exception as e:
        yield _sse({"type": "error", "message": str(e)})

    yield _sse({"type": "done"})


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    return StreamingResponse(
        _event_stream(request.message),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
