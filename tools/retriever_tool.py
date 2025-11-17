# file: tools/retriever_tool.py (MODIFIED)

from langchain.tools import tool
from langchain_community.vectorstores import FAISS
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_huggingface import HuggingFaceEmbeddings

VECTORSTORE_PATH = "./vectorstore/db_faiss"


class RetrieverInput(BaseModel):
    query: str = Field(description="The query to search for in the codebase.")


@tool("codebase-retriever", args_schema=RetrieverInput)
def codebase_retriever(query: str) -> str:
    """
    Searches the codebase to find relevant code snippets based on the query.
    This tool will load the vectorstore on-demand and fail gracefully if not found.
    """
    try:
        # LAZY LOADING: The I/O operation happens here, inside the tool call.
        print("\n--- Lazily loading vectorstore... ---")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        db = FAISS.load_local(
            VECTORSTORE_PATH, embeddings, allow_dangerous_deserialization=True
        )
        retriever = db.as_retriever()
        print("--- Vectorstore loaded successfully. ---")

        retrieved_docs = retriever.invoke(query)

        formatted_docs = []
        for i, doc in enumerate(retrieved_docs):
            formatted_docs.append(
                f"--- Code Snippet {i + 1} (Source: {doc.metadata.get('source', 'Unknown')}) ---\n{doc.page_content}"
            )

        return "\n\n".join(formatted_docs)

    except Exception as e:
        # GRACEFUL FAILURE: If any part of loading or retrieving fails.
        print(f"--- Error during vectorstore load or retrieval: {e} ---")
        return "Error: Could not access the codebase vectorstore. It may not have been created yet. Please run the indexing script."
