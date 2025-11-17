# file: tools/structured_analyzer_tool.py

import os

from langchain.tools import tool
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_openai import ChatOpenAI

# Import our custom Pydantic schema
from schemas.function_analysis import FunctionAnalysis

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"


# Define the input schema for the tool
class AnalyzerToolInput(BaseModel):
    code_snippet: str = Field(
        description="The Python code snippet of the function to be analyzed."
    )


@tool("structured-code-analyzer", args_schema=AnalyzerToolInput)
def structured_code_analyzer(code_snippet: str) -> FunctionAnalysis:
    """
    Analyzes a Python function's code snippet and returns a structured analysis.
    Use this tool when you need to understand the name, arguments, return type,
    and description of a specific function.
    """
    # 1. Define the LLM for this specific tool.
    # We choose a model that is both cost-effective and explicitly optimized
    # for tool use and structured output, making it perfect for this task.
    llm = ChatOpenAI(
        model="mistralai/mistral-small-3.2-24b-instruct",
        temperature=0,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base=OPENROUTER_API_URL,
    )

    # 2. Bind the LLM to our Pydantic schema as a "tool"
    # This is the core of structured output enforcement.
    structured_llm = llm.with_structured_output(FunctionAnalysis)

    # 3. Invoke the structured LLM with the code
    # The LLM will "fill out" the FunctionAnalysis object.
    analysis_result = structured_llm.invoke(
        f"Analyze this function: ```python\n{code_snippet}\n```"
    )

    return analysis_result
