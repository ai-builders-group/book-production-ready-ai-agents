# file: 05_structured_output_agent.py

import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from agent_graph_factory import create_graph_app
from model_config import MODEL, require_api_key
from tools.retriever_tool import codebase_retriever
from tools.structured_analyzer_tool import structured_code_analyzer

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"

SYSTEM_PROMPT = """You are an expert AI software engineer.
You have access to two tools:
1. `codebase-retriever`: Use this for general questions about the codebase structure or to find relevant code.
2. `structured-code-analyzer`: Use this when a user asks for a detailed analysis of a *specific function*. This tool returns structured data.

Follow these steps:
1. Receive the user's question.
2. Decide which tool is most appropriate.
3. Call the chosen tool.
4. If using `structured-code-analyzer`, the result will be a structured object. Present it clearly to the user.
5. If using `codebase-retriever`, analyze the retrieved snippets to formulate your answer.
"""


def main():
    """Main function to run the agent with structured output capabilities."""
    load_dotenv()
    require_api_key()
    print("--- Multi-Tool Agent with Structured Output ---")

    llm = ChatOpenAI(
        model=MODEL,
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )

    tools = [codebase_retriever, structured_code_analyzer]
    app = create_graph_app(llm, tools, SYSTEM_PROMPT)

    query = "Please provide a structured analysis of the 'create_graph_app' function in the `agent_graph_factory.py` file."
    inputs = {"messages": [HumanMessage(content=query)]}

    print(f"Human: {query}")
    print("\n--- Agent Response ---")

    final_response = app.invoke(inputs)
    final_answer = final_response["messages"][-1].content

    print(final_answer)
    print("----------------------")


if __name__ == "__main__":
    main()
