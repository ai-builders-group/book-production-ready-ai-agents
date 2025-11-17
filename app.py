# file: app.py

import os

import chainlit as cl
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

from agent_graph_factory import create_graph_app
from tools.retriever_tool import codebase_retriever
from tools.structured_analyzer_tool import structured_code_analyzer

# Load environment variables
load_dotenv()
OPENROUTER_API_URL = "https://openrouter.ai/api/v1"
SYSTEM_PROMPT = "You are an expert AI software engineer. You are to be helpful and answer questions to the best of your ability using the provided tools."


@cl.on_chat_start
async def start():
    """
    Initializes and sets up the agent for the user's session.
    """
    # 1. Select a premier tool-calling model for orchestration
    # For a complex, multi-tool agent, a top-tier model like Claude 3.5 Sonnet
    # is crucial for reliable performance.
    llm = ChatOpenAI(
        model="anthropic/claude-3.5-sonnet",
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )
    llm_with_prompt = llm.bind(system=SYSTEM_PROMPT)
    tools = [codebase_retriever, structured_code_analyzer]

    # 2. Create the agent app using our factory
    app = create_graph_app(llm_with_prompt, tools=tools)

    # 3. Store the initialized agent in the user's session
    cl.user_session.set("agent", app)

    await cl.Message(
        content="Hello! I am your AI Codebase Analyst. How can I help you?"
    ).send()


@cl.on_message
async def main(message: cl.Message):
    """
    Processes the user's message with the agent and streams the final answer.
    """
    app = cl.user_session.get("agent")
    inputs = {"messages": [HumanMessage(content=message.content)]}

    # Create an empty message that we will progressively update
    msg = cl.Message(content="")
    await msg.send()

    final_answer = ""
    # Use 'astream' to get all intermediate chunks from the agent's execution
    async for chunk in app.astream(inputs):
        # We are only interested in the final output from the "agent" node.
        if agent_chunk := chunk.get("agent"):
            # The agent's output is in the 'messages' key, which is a list.
            if messages := agent_chunk.get("messages", []):
                # Check if the last message is an AIMessage with content.
                if isinstance(messages[-1], AIMessage) and messages[-1].content:
                    final_answer = messages[-1].content

    # Update the UI with the final, complete answer
    msg.content = final_answer
    await msg.update()
