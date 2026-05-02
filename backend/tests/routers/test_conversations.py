import pytest
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.models.conversation import ConversationSummary, ConversationDetail, ConversationMessage

SAMPLE_CONVERSATIONS = [
    ConversationSummary(
        conversation_id="conv-1",
        title="What is LangGraph?",
        created_at="2024-01-15T10:00:00+00:00",
        updated_at="2024-01-15T10:05:00+00:00",
    ),
    ConversationSummary(
        conversation_id="conv-2",
        title="Explain arXiv papers",
        created_at="2024-01-14T09:00:00+00:00",
        updated_at="2024-01-14T09:10:00+00:00",
    ),
]

SAMPLE_DETAIL = ConversationDetail(
    conversation_id="conv-1",
    title="What is LangGraph?",
    created_at="2024-01-15T10:00:00+00:00",
    updated_at="2024-01-15T10:05:00+00:00",
    messages=[
        ConversationMessage(role="user", content="What is LangGraph?", created_at="2024-01-15T10:00:00+00:00"),
        ConversationMessage(role="assistant", content="LangGraph is a framework...", created_at="2024-01-15T10:00:05+00:00"),
    ],
)


@pytest.mark.asyncio
async def test_list_conversations_returns_200():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.list_conversations.return_value = SAMPLE_CONVERSATIONS
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_list_conversations_returns_list():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.list_conversations.return_value = SAMPLE_CONVERSATIONS
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations")
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 2


@pytest.mark.asyncio
async def test_list_conversations_contains_correct_fields():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.list_conversations.return_value = SAMPLE_CONVERSATIONS
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations")
    first = response.json()[0]
    assert first["conversation_id"] == "conv-1"
    assert first["title"] == "What is LangGraph?"


@pytest.mark.asyncio
async def test_list_conversations_empty():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.list_conversations.return_value = []
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_get_conversation_returns_200_when_found():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.get_conversation.return_value = SAMPLE_DETAIL
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations/conv-1")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_conversation_returns_messages():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.get_conversation.return_value = SAMPLE_DETAIL
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations/conv-1")
    data = response.json()
    assert len(data["messages"]) == 2
    assert data["messages"][0]["role"] == "user"
    assert data["messages"][1]["role"] == "assistant"


@pytest.mark.asyncio
async def test_get_conversation_returns_404_when_not_found():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.get_conversation.return_value = None
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.get("/api/v1/conversations/nonexistent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_conversation_returns_204_when_found():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.delete_conversation.return_value = True
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.delete("/api/v1/conversations/conv-1")
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_conversation_returns_404_when_not_found():
    with patch("app.routers.conversations.dynamodb_service") as mock_db:
        mock_db.delete_conversation.return_value = False
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.delete("/api/v1/conversations/nonexistent")
    assert response.status_code == 404
