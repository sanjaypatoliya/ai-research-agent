import wikipediaapi
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from app.config import settings

_wiki = wikipediaapi.Wikipedia("ResearchAgent/1.0 (sbpatoliya@gmail.com)", "en")


@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia for background knowledge and definitions on a topic."""
    page = _wiki.page(query)
    if not page.exists():
        return f"No Wikipedia article found for '{query}'."
    summary = page.summary[:4000]
    return f"Wikipedia — {page.title}\n\n{summary}"


def get_tools():
    tavily_tool = TavilySearch(
        max_results=3,
        tavily_api_key=settings.tavily_api_key,
        name="web_search",
        description="Search the web for latest news and information on any topic.",
    )
    return [tavily_tool, wikipedia_search]
