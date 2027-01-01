import arxiv
import wikipediaapi
from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from app.config import settings

_wiki = wikipediaapi.Wikipedia("ResearchAgent/1.0 (sbpatoliya@gmail.com)", "en")
_arxiv = arxiv.Client(num_retries=3, delay_seconds=3)


@tool
def wikipedia_search(query: str) -> str:
    """Search Wikipedia for background knowledge and definitions on a topic."""
    try:
        # page attributes are fetched lazily, so any of these can make a network call
        page = _wiki.page(query)
        if not page.exists():
            return f"No Wikipedia article found for '{query}'."
        summary = page.summary[:4000]
        return f"Wikipedia — {page.title}\n\n{summary}"
    except Exception:
        return "Wikipedia search temporarily unavailable. Continue with the other search tools."


@tool
def arxiv_search(query: str) -> str:
    """Search arXiv for academic and research papers on a topic. Use this for scientific, technical, or AI-related questions."""
    try:
        search = arxiv.Search(query=query, max_results=3, sort_by=arxiv.SortCriterion.Relevance)
        results = list(_arxiv.results(search))
    except Exception as e:
        return f"arXiv search temporarily unavailable (rate limit). Using web search results instead."
    if not results:
        return f"No arXiv papers found for '{query}'."
    lines = []
    for paper in results:
        authors = ", ".join(str(a) for a in paper.authors[:3])
        lines.append(f"**{paper.title}**")
        lines.append(f"Authors: {authors}")
        lines.append(f"Published: {paper.published.strftime('%Y-%m-%d')}")
        lines.append(f"Summary: {paper.summary[:600]}")
        lines.append(f"URL: {paper.entry_id}")
        lines.append("")
    return "\n".join(lines)


def get_tools():
    tavily_tool = TavilySearch(
        max_results=3,
        tavily_api_key=settings.tavily_api_key,
        name="web_search",
        description="Search the web for latest news and information on any topic.",
    )
    return [tavily_tool, wikipedia_search, arxiv_search]
