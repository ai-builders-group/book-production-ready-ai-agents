# file: tools/structured_analyzer_tool.py (MODIFIED)

import os
from functools import lru_cache

from langchain.tools import tool
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_openai import ChatOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from schemas.function_analysis import FunctionAnalysis

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"


class AnalyzerToolInput(BaseModel):
    code_snippet: str = Field(
        description="The Python code snippet of the function to be analyzed."
    )


# This is the public-facing tool function that LangChain will inspect.
# It has a clean signature and is decorated only with @tool.
@tool("structured-code-analyzer", args_schema=AnalyzerToolInput)
def structured_code_analyzer(code_snippet: str) -> FunctionAnalysis:
    """
    Analyzes a Python function's code snippet and returns a structured analysis.
    This tool is cached and will retry up to 3 times on failure.
    Use this tool when you need to understand the name, arguments, return type,
    and description of a specific function.
    """
    # The actual work is delegated to a decorated internal function.
    return _analyze_with_retry_and_cache(code_snippet)


# This is the internal implementation, hidden from LangChain's introspection.
# We apply our resilience and performance decorators here.
@lru_cache(maxsize=32)
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=10))
def _analyze_with_retry_and_cache(code_snippet: str) -> FunctionAnalysis:
    """Internal function to perform the analysis with caching and retries."""
    print("\n--- Calling structured_code_analyzer (Cache miss or new input) ---\n")
    llm = ChatOpenAI(
        model="mistralai/mistral-small-3.2-24b-instruct",
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )
    structured_llm = llm.with_structured_output(FunctionAnalysis)
    analysis_result = structured_llm.invoke(
        f"Analyze this function: ```python\n{code_snippet}\n```"
    )
    return analysis_result
