from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition
from app.agent.state import AgentState
from app.agent.tools import get_tools
from app.config import settings

tools = get_tools()

llm = ChatAnthropic(
    model=settings.model_name,
    api_key=settings.anthropic_api_key,
    temperature=0,
)
llm_with_tools = llm.bind_tools(tools)


def agent_node(state: AgentState) -> dict:
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}


tool_node = ToolNode(tools)

_graph = StateGraph(AgentState)
_graph.add_node("agent", agent_node)
_graph.add_node("tools", tool_node)
_graph.add_edge(START, "agent")
_graph.add_conditional_edges("agent", tools_condition)
_graph.add_edge("tools", "agent")

agent = _graph.compile()
