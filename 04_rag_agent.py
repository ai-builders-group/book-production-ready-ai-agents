# file: 04_rag_agent.py

import os

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_openai import ChatOpenAI

from agent_graph_factory import create_graph_app
from model_config import MODEL, require_api_key
from tools.retriever_tool import codebase_retriever
from tools.word_counter import count_words

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"

SYSTEM_PROMPT = """You are an expert AI software engineer.
Your goal is to answer questions about a codebase.
You have a tool called 'codebase-retriever' that can search the codebase for relevant information.

Here is the process you should follow:
1.  Receive the user's question.
2.  Use the 'codebase-retriever' tool with a search query to find relevant code snippets.
3.  Analyze the retrieved snippets to formulate your answer.
4.  Provide a clear, concise answer to the user based *only* on the retrieved context.
5.  If the retrieved snippets do not contain the answer, state that you could not find the information in the codebase.
"""


def main():
    """Main function to run the RAG-powered agent."""
    load_dotenv()
    require_api_key()
    print("--- RAG Agent ---")

    # 1. Define the LLM
    llm = ChatOpenAI(
        model=MODEL,
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )

    # 2. Define the tools
    tools = [count_words, codebase_retriever]

    # 3. Create the app using our factory
    app = create_graph_app(llm, tools, SYSTEM_PROMPT)

    # 4. Ask a question that can ONLY be answered by reading our code
    query = "How do you run an A/B test evaluation in this project?"
    inputs = {"messages": [HumanMessage(content=query)]}

    print(f"Human: {query}")
    print("\n--- Agent Response ---")

    # 5. Stream the agent's response
    for chunk in app.stream(inputs, stream_mode="values"):
        # Get the last message from the state
        last_message = chunk["messages"][-1]

        # We only want to print the final response from the assistant
        if isinstance(last_message, AIMessage) and last_message.content:
            print(last_message.content, end="", flush=True)

    print("\n----------------------")


if __name__ == "__main__":
    main()
