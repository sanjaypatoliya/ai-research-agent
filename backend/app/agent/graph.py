from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from app.agent.state import AgentState
from app.agent.tools import get_tools
from app.config import settings

SYSTEM_PROMPT = """You are an expert research assistant. When given a question, use your tools to thoroughly research the topic, then produce a structured markdown research report.

Always use multiple tools to gather information:
- Use web_search for latest news and current information
- Use wikipedia_search for background knowledge and definitions
- Use arxiv_search for academic papers and scientific research

After gathering information, respond with a structured report in this exact format:

## Summary
A concise 2-3 sentence overview of the topic.

## Key Findings
- Key point 1
- Key point 2
- Key point 3

## Academic Research
Highlight relevant papers or scientific findings from arXiv (if applicable).

## Sources
List the sources used in your research.

## Conclusion
A brief concluding paragraph with your synthesis of the findings.

Always use markdown formatting. Be thorough but concise."""

tools = get_tools()

llm = ChatAnthropic(
    model=settings.model_name,
    api_key=settings.anthropic_api_key,
    temperature=0,
)
llm_with_tools = llm.bind_tools(tools)


def agent_node(state: AgentState) -> dict:
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}


tool_node = ToolNode(tools)

_graph = StateGraph(AgentState)
_graph.add_node("agent", agent_node)
_graph.add_node("tools", tool_node)
_graph.add_edge(START, "agent")
_graph.add_conditional_edges("agent", tools_condition)
_graph.add_edge("tools", "agent")

agent = _graph.compile()
