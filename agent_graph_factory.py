# file: agent_graph_factory.py

from typing import Annotated, List, TypedDict

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_core.runnables import Runnable
from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode


class AgentState(TypedDict):
    """The state of our agent."""

    messages: Annotated[List[BaseMessage], lambda x, y: x + y]


def create_graph_app(
    llm: Runnable, tools: list, system_prompt: str | None = None
) -> Runnable:
    """Factory function to create the LangGraph app."""

    # 1. Bind the tools to the LLM
    llm_with_tools = llm.bind_tools(tools)

    # 2. Define the nodes for the graph
    def call_model(state):
        """The 'agent' node, which calls the LLM."""
        messages = state["messages"]
        if system_prompt:
            messages = [SystemMessage(content=system_prompt), *messages]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(tools, handle_tool_errors=True)

    # 3. Define the conditional edge
    def should_continue(state):
        """
        Determines the next step. If the LLM made a tool call, we go to the
        'action' node. Otherwise, we end the process.
        """
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "continue"
        return "end"

    # 4. Build and compile the graph
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("action", tool_node)
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges(
        "agent", should_continue, {"continue": "action", "end": END}
    )
    workflow.add_edge("action", "agent")

    # LangGraph's own default is 10,007 steps. Stop a looping agent early.
    app = workflow.compile().with_config(recursion_limit=25)
    return app
