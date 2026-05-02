import pytest
from unittest.mock import MagicMock, patch
from app.agent.tools import wikipedia_search, get_tools


def make_wiki_page(exists=True, title="LangGraph", summary="LangGraph is a framework."):
    page = MagicMock()
    page.exists.return_value = exists
    page.title = title
    page.summary = summary
    return page


def test_wikipedia_search_returns_title_and_summary():
    with patch("app.agent.tools._wiki") as mock_wiki:
        mock_wiki.page.return_value = make_wiki_page(
            exists=True, title="LangGraph", summary="LangGraph is a framework for building agents."
        )
        result = wikipedia_search.invoke({"query": "LangGraph"})
    assert "LangGraph" in result
    assert "LangGraph is a framework for building agents." in result


def test_wikipedia_search_not_found_returns_message():
    with patch("app.agent.tools._wiki") as mock_wiki:
        mock_wiki.page.return_value = make_wiki_page(exists=False)
        result = wikipedia_search.invoke({"query": "xyznonexistenttopic"})
    assert "No Wikipedia article found" in result
    assert "xyznonexistenttopic" in result


def test_wikipedia_search_truncates_summary_at_4000_chars():
    long_summary = "x" * 5000
    with patch("app.agent.tools._wiki") as mock_wiki:
        mock_wiki.page.return_value = make_wiki_page(exists=True, title="Topic", summary=long_summary)
        result = wikipedia_search.invoke({"query": "topic"})
    # summary is sliced to [:4000], so result should not contain more than 4000 x chars
    assert result.count("x") <= 4000


def test_wikipedia_search_calls_wiki_with_query():
    with patch("app.agent.tools._wiki") as mock_wiki:
        mock_wiki.page.return_value = make_wiki_page(exists=True)
        wikipedia_search.invoke({"query": "Python programming"})
    mock_wiki.page.assert_called_once_with("Python programming")


def test_get_tools_returns_two_tools():
    tools = get_tools()
    assert len(tools) == 2


def test_get_tools_includes_web_search():
    tools = get_tools()
    names = [t.name for t in tools]
    assert "web_search" in names


def test_get_tools_includes_wikipedia_search():
    tools = get_tools()
    names = [t.name for t in tools]
    assert "wikipedia_search" in names
