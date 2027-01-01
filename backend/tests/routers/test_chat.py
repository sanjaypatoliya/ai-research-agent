import json
import pytest
from unittest.mock import MagicMock, patch
from httpx import AsyncClient, ASGITransport
from langgraph.errors import GraphRecursionError
from app.main import app


async def make_async_gen(events):
    for event in events:
        yield event


async def error_gen(*args, **kwargs):
    raise RuntimeError("Agent exploded")
    yield  # pragma: no cover — makes this an async generator


def make_stream_chunk(text: str):
    chunk = MagicMock()
    chunk.content = text
    return chunk


SAMPLE_EVENTS = [
    {"event": "on_tool_start", "name": "web_search", "data": {"input": "LangGraph"}},
    {"event": "on_tool_end", "name": "web_search", "data": {"output": "LangGraph is..."}},
    {"event": "on_chat_model_stream", "data": {"chunk": make_stream_chunk("LangGraph is a ")}},
    {"event": "on_chat_model_stream", "data": {"chunk": make_stream_chunk("graph framework.")}},
    {"event": "on_other", "data": {}},  # unknown event — should be silently ignored
]

MOCK_CONV_ID = "test-conv-id-123"


def _with_dynamo(test_fn):
    """Decorator to patch all DynamoDB calls for chat tests."""
    async def wrapper(*args, **kwargs):
        with patch("app.routers.chat.dynamodb_service") as mock_db:
            mock_db.create_conversation.return_value = MOCK_CONV_ID
            mock_db.save_message.return_value = None
            await test_fn(*args, **kwargs, mock_db=mock_db)
    return wrapper


@pytest.mark.asyncio
async def test_health_returns_ok():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_chat_stream_returns_200_with_sse_content_type():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(SAMPLE_EVENTS)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "What is LangGraph?"})
    assert response.status_code == 200
    assert "text/event-stream" in response.headers["content-type"]


@pytest.mark.asyncio
async def test_chat_stream_emits_conversation_id_event():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen([])
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    conv_events = [e for e in events if e.get("type") == "conversation_id"]
    assert len(conv_events) == 1
    assert conv_events[0]["conversation_id"] == MOCK_CONV_ID


@pytest.mark.asyncio
async def test_chat_stream_uses_existing_conversation_id():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen([])
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/api/v1/chat/stream",
                json={"message": "test", "conversation_id": "existing-id"},
            )

    mock_db.create_conversation.assert_not_called()
    events = _parse_sse(response.text)
    conv_events = [e for e in events if e.get("type") == "conversation_id"]
    assert conv_events[0]["conversation_id"] == "existing-id"


@pytest.mark.asyncio
async def test_chat_stream_includes_trace_events():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(SAMPLE_EVENTS)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    trace_events = [e for e in events if e["type"] == "trace"]
    assert any(e["step"] == "tool_start" for e in trace_events)
    assert any(e["step"] == "tool_end" for e in trace_events)


@pytest.mark.asyncio
async def test_chat_stream_trace_event_has_tool_name():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(SAMPLE_EVENTS)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    tool_start = next(e for e in events if e["type"] == "trace" and e["step"] == "tool_start")
    assert tool_start["tool"] == "web_search"


@pytest.mark.asyncio
async def test_chat_stream_includes_token_events():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(SAMPLE_EVENTS)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    token_events = [e for e in events if e["type"] == "token"]
    assert len(token_events) == 2
    combined = "".join(e["content"] for e in token_events)
    assert combined == "LangGraph is a graph framework."


@pytest.mark.asyncio
async def test_chat_stream_always_ends_with_done():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(SAMPLE_EVENTS)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    assert events[-1]["type"] == "done"


@pytest.mark.asyncio
async def test_chat_stream_agent_error_yields_error_event():
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = error_gen
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    error_events = [e for e in events if e["type"] == "error"]
    assert len(error_events) == 1
    assert error_events[0]["message"] == "Something went wrong. Please try again."
    assert "Agent exploded" not in response.text


@pytest.mark.asyncio
async def test_chat_stream_recursion_limit_yields_friendly_error():
    async def recursion_gen():
        raise GraphRecursionError("Recursion limit of 25 reached")
        yield  # pragma: no cover

    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = MagicMock(return_value=recursion_gen())
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    assert mock_agent.astream_events.call_args.kwargs["config"] == {"recursion_limit": 25}
    events = _parse_sse(response.text)
    error = next(e for e in events if e["type"] == "error")
    assert error["message"] == "Research took too many steps. Try a narrower question."
    assert events[-1]["type"] == "done"


@pytest.mark.asyncio
async def test_chat_stream_empty_message_rejected():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/chat/stream", json={"message": ""})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_stream_missing_message_rejected():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/chat/stream", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_stream_message_too_long_rejected():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/chat/stream", json={"message": "x" * 2001})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_chat_stream_unknown_events_ignored():
    only_unknown = [{"event": "on_something_else", "data": {}}]
    with patch("app.routers.chat.agent") as mock_agent, \
         patch("app.routers.chat.dynamodb_service") as mock_db:
        mock_agent.astream_events = lambda *a, **kw: make_async_gen(only_unknown)
        mock_db.create_conversation.return_value = MOCK_CONV_ID
        mock_db.save_message.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/v1/chat/stream", json={"message": "test"})

    events = _parse_sse(response.text)
    non_conv_id = [e for e in events if e.get("type") != "conversation_id"]
    assert non_conv_id == [{"type": "done"}]


def _parse_sse(text: str) -> list[dict]:
    events = []
    for line in text.split("\n"):
        if line.startswith("data: "):
            raw = line[6:].strip()
            if raw:
                events.append(json.loads(raw))
    return events
