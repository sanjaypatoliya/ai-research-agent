import json
import logging
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.errors import GraphRecursionError
from app.models.chat import ChatRequest
from app.agent.graph import agent
from app.services import dynamodb_service

router = APIRouter(prefix="/api/v1/chat", tags=["chat"])

# Graph steps per request: about 12 rounds of tool calls.
RECURSION_LIMIT = 25

logger = logging.getLogger(__name__)


def _build_history(conversation_id: str, current_message: str) -> list:
    try:
        detail = dynamodb_service.get_conversation(conversation_id)
        if not detail:
            return [HumanMessage(content=current_message)]
        history = []
        for msg in detail.messages[:-1]:  # exclude the user message we just saved
            if msg.role == "user":
                history.append(HumanMessage(content=msg.content))
            else:
                history.append(AIMessage(content=msg.content))
        history.append(HumanMessage(content=current_message))
        return history
    except Exception:
        return [HumanMessage(content=current_message)]


async def _event_stream(message: str, conversation_id: str):
    full_response = []
    messages = _build_history(conversation_id, message)
    try:
        async for event in agent.astream_events(
            {"messages": messages},
            config={"recursion_limit": RECURSION_LIMIT},
            version="v2",
        ):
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
                                full_response.append(block["text"])
                                yield _sse({"type": "token", "content": block["text"]})
                    elif isinstance(content, str):
                        full_response.append(content)
                        yield _sse({"type": "token", "content": content})

    except GraphRecursionError:
        yield _sse({"type": "error", "message": "Research took too many steps. Try a narrower question."})
    except Exception as e:
        logger.exception("Agent run failed (conversation_id=%s): %r", conversation_id, e)
        yield _sse({"type": "error", "message": "Something went wrong. Please try again."})
    finally:
        if full_response:
            assistant_text = "".join(full_response)
            try:
                dynamodb_service.save_message(conversation_id, "assistant", assistant_text)
            except Exception:
                pass

    yield _sse({"type": "done"})


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data)}\n\n"


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    if request.conversation_id:
        conversation_id = request.conversation_id
    else:
        conversation_id = dynamodb_service.create_conversation(request.message)

    try:
        dynamodb_service.save_message(conversation_id, "user", request.message)
    except Exception:
        pass

    async def stream_with_id():
        yield _sse({"type": "conversation_id", "conversation_id": conversation_id})
        async for chunk in _event_stream(request.message, conversation_id):
            yield chunk

    return StreamingResponse(
        stream_with_id(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
