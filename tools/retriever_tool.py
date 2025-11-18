# file: tools/retriever_tool.py (MODIFIED)

import os
from pathlib import Path

from langchain.tools import tool
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel, Field

# --- SECURITY SANDBOXING ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ALLOWED_DIRECTORY = PROJECT_ROOT / "source_code"
VECTORSTORE_PATH = PROJECT_ROOT / "vectorstore" / "db_faiss"
# ---------------------------


class RetrieverInput(BaseModel):
    query: str = Field(description="The query to search for in the codebase.")


@tool("codebase-retriever", args_schema=RetrieverInput)
def codebase_retriever(query: str) -> str:
    """Searches the codebase to find relevant code snippets based on the query. This tool is sandboxed and can ONLY access the 'source_code' directory."""
    try:
        print("\n--- Lazily loading vectorstore... ---")
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        db = FAISS.load_local(
            str(VECTORSTORE_PATH), embeddings, allow_dangerous_deserialization=True
        )
        retriever = db.as_retriever()
        print("--- Vectorstore loaded successfully. ---")

        retrieved_docs = retriever.invoke(query)

        formatted_docs = []
        for i, doc in enumerate(retrieved_docs):
            source_path_str = doc.metadata.get("source", "Unknown")

            # --- SANDBOX VALIDATION ---
            try:
                resolved_path = Path(source_path_str).resolve()
                if not resolved_path.is_relative_to(ALLOWED_DIRECTORY):
                    print(
                        f"⚠️ SECURITY WARNING: Attempted to access restricted path: {source_path_str}"
                    )
                    formatted_docs.append(
                        f"--- ACCESS DENIED: Cannot display content from restricted path: {source_path_str} ---"
                    )
                    continue
            except Exception:
                print(
                    f"⚠️ SECURITY WARNING: Invalid source path encountered: {source_path_str}"
                )
                formatted_docs.append(f"--- ACCESS DENIED: Invalid source path ---")
                continue
            # --------------------------

            formatted_docs.append(
                f"--- Code Snippet {i + 1} (Source: {source_path_str}) ---\n{doc.page_content}"
            )

        if not formatted_docs:
            return "No relevant and accessible code snippets found in the 'source_code' directory."

        return "\n\n".join(formatted_docs)

    except Exception as e:
        print(f"--- Error during vectorstore load or retrieval: {e} ---")
        return "Error: Could not access the codebase vectorstore. Please run the indexing script."
