# file: 06_resilient_agent.py

import os
import shutil

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

from agent_graph_factory import create_graph_app
from model_config import MODEL, require_api_key
from tools.retriever_tool import codebase_retriever
from tools.structured_analyzer_tool import (
    _analyze_with_retry_and_cache,
    structured_code_analyzer,
)

load_dotenv()
require_api_key()
OPENROUTER_API_URL = "https://openrouter.ai/api/v1"
VECTORSTORE_PATH = "./vectorstore/db_faiss"
VECTORSTORE_BACKUP_PATH = "./vectorstore/db_faiss_backup"

SYSTEM_PROMPT = "You are an expert AI software engineer. You are to be helpful and answer questions to the best of your ability."


def main():
    """Main function to demonstrate the resilient agent's features."""
    print("--- Resilient Agent Demonstration ---")

    # --- 1. DEMONSTRATE GRACEFUL FAILURE ---
    print("\n--- SCENARIO 1: GRACEFUL FAILURE (VECTORSTORE NOT FOUND) ---")

    if os.path.exists(VECTORSTORE_PATH):
        # A backup left by an earlier crash would swallow the new one.
        shutil.rmtree(VECTORSTORE_BACKUP_PATH, ignore_errors=True)
        shutil.move(VECTORSTORE_PATH, VECTORSTORE_BACKUP_PATH)
        print(
            f"Temporarily moved vectorstore to '{VECTORSTORE_BACKUP_PATH}' to simulate failure."
        )

    tools = [codebase_retriever, structured_code_analyzer]
    llm = ChatOpenAI(
        model=MODEL,
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )
    app = create_graph_app(llm, tools, SYSTEM_PROMPT)

    # A query that FORCES the use of the retriever
    query1 = "Find the SYSTEM_PROMPT in our project."
    inputs1 = {"messages": [HumanMessage(content=query1)]}
    print(f"\nHuman: {query1}")
    try:
        response1 = app.invoke(inputs1)
        print(f"Agent: {response1['messages'][-1].content}")
    finally:
        if os.path.exists(VECTORSTORE_BACKUP_PATH):
            shutil.move(VECTORSTORE_BACKUP_PATH, VECTORSTORE_PATH)
            print(f"\nRestored vectorstore from backup.")

    # --- 2. DEMONSTRATE CACHING ---
    print("\n\n--- SCENARIO 2: CACHING AND RETRIES (DIRECT FUNCTION CALL) ---")

    sample_function_code = """
def my_sample_function(a: int, b: int) -> int:
    \"\"\"This is a sample function that adds two numbers.\"\"\"
    return a + b
"""

    print(f"\nFirst direct call to the internal, decorated function...")
    response2a = _analyze_with_retry_and_cache(sample_function_code)
    print(f"Result (First Call):\n{response2a}")

    print(f"\nSecond direct call... (Should be cached)")
    response2b = _analyze_with_retry_and_cache(sample_function_code)
    print(f"Result (Second Call):\n{response2b}")


if __name__ == "__main__":
    main()
