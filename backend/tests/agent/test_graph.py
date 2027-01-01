from unittest.mock import patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.errors import GraphRecursionError

from app.agent.graph import agent
from app.routers.chat import RECURSION_LIMIT

QUESTION = {"messages": [HumanMessage(content="What is LangGraph?")]}


def wiki_call(call_id="call-1"):
    return AIMessage(
        content="",
        tool_calls=[{"name": "wikipedia_search", "args": {"query": "LangGraph"}, "id": call_id}],
    )


@pytest.fixture
def mock_llm():
    with patch("app.agent.graph.llm_with_tools") as llm:
        yield llm


@pytest.fixture
def mock_wiki():
    with patch("app.agent.tools._wiki") as wiki:
        page = wiki.page.return_value
        page.exists.return_value = True
        page.title = "LangGraph"
        page.summary = "LangGraph is a framework."
        yield wiki


def test_tool_call_result_goes_back_to_agent(mock_llm, mock_wiki):
    mock_llm.invoke.side_effect = [wiki_call(), AIMessage(content="Report")]

    result = agent.invoke(QUESTION)

    assert mock_llm.invoke.call_count == 2
    second_input = mock_llm.invoke.call_args_list[1].args[0]
    assert isinstance(second_input[0], SystemMessage)
    assert isinstance(second_input[-1], ToolMessage)
    assert "LangGraph is a framework." in second_input[-1].content
    assert result["messages"][-1].content == "Report"


def test_reply_without_tool_call_ends_run(mock_llm, mock_wiki):
    mock_llm.invoke.return_value = AIMessage(content="Direct answer")

    result = agent.invoke(QUESTION)

    assert mock_llm.invoke.call_count == 1
    mock_wiki.page.assert_not_called()
    assert result["messages"][-1].content == "Direct answer"


def test_endless_tool_calls_stop_at_recursion_limit(mock_llm, mock_wiki):
    mock_llm.invoke.side_effect = lambda messages: wiki_call(f"call-{len(messages)}")

    with pytest.raises(GraphRecursionError):
        agent.invoke(QUESTION, config={"recursion_limit": RECURSION_LIMIT})

    # steps alternate agent -> tools, so the model gets every other step
    assert mock_llm.invoke.call_count == (RECURSION_LIMIT + 1) // 2


def test_wikipedia_failure_does_not_stop_run(mock_llm, mock_wiki):
    mock_wiki.page.side_effect = TimeoutError("timed out")
    mock_llm.invoke.side_effect = [wiki_call(), AIMessage(content="Report")]

    result = agent.invoke(QUESTION)

    tool_message = mock_llm.invoke.call_args_list[1].args[0][-1]
    assert "temporarily unavailable" in tool_message.content
    assert result["messages"][-1].content == "Report"
