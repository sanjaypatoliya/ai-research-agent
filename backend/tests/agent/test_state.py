import pytest
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.message import add_messages
from app.agent.state import AgentState


def test_add_messages_appends_to_existing():
    existing = [HumanMessage(content="Hello")]
    new_msgs = [AIMessage(content="Hi there")]
    result = add_messages(existing, new_msgs)
    assert len(result) == 2
    assert result[0].content == "Hello"
    assert result[1].content == "Hi there"


def test_add_messages_does_not_replace_history():
    existing = [HumanMessage(content="First"), AIMessage(content="Second")]
    new_msgs = [HumanMessage(content="Third")]
    result = add_messages(existing, new_msgs)
    assert len(result) == 3
    assert result[0].content == "First"
    assert result[2].content == "Third"


def test_add_messages_empty_existing():
    result = add_messages([], [HumanMessage(content="Hello")])
    assert len(result) == 1
    assert result[0].content == "Hello"


def test_add_messages_multiple_new():
    existing = [HumanMessage(content="Q")]
    new_msgs = [AIMessage(content="A1"), HumanMessage(content="A2")]
    result = add_messages(existing, new_msgs)
    assert len(result) == 3


def test_agent_state_has_messages_key():
    state: AgentState = {"messages": [HumanMessage(content="test")]}
    assert "messages" in state
    assert len(state["messages"]) == 1
    assert state["messages"][0].content == "test"
