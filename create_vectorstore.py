# file: create_vectorstore.py

import shutil
from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

SOURCE_CODE_PATH = "./source_code"
VECTORSTORE_PATH = "./vectorstore/db_faiss"


def ensure_source_code():
    """If source_code/ has no Python files yet, copy this project's own .py files into it."""
    source = Path(SOURCE_CODE_PATH)
    if any(source.rglob("*.py")):
        return
    for pattern in ("*.py", "tools/*.py", "schemas/*.py"):
        for path in Path(".").glob(pattern):
            (source / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, source / path)
    print(f"Created {SOURCE_CODE_PATH} from this project's own code.")


def main():
    """
    Main function to create a FAISS vectorstore from source code documents.
    """
    print("--- Starting Vectorstore Creation ---")

    ensure_source_code()

    # 1. Load: Ingest all .py files from the source_code directory.
    print(f"Loading documents from {SOURCE_CODE_PATH}...")
    loader = DirectoryLoader(
        SOURCE_CODE_PATH,
        glob="**/*.py",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    documents = loader.load()
    print(f"Loaded {len(documents)} document(s).")

    # 2. Split: Break documents into smaller, manageable chunks.
    print("Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    texts = text_splitter.split_documents(documents)
    print(f"Split into {len(texts)} chunks.")

    # 3. Embed: Select the embedding model.
    print("Initializing embedding model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # 4. Store: Create the FAISS vectorstore from the chunks and save it.
    print("Creating and saving FAISS vectorstore...")
    db = FAISS.from_documents(texts, embeddings)
    db.save_local(VECTORSTORE_PATH)

    print("--- Vectorstore Creation Complete ---")
    print(f"Vectorstore saved at: {VECTORSTORE_PATH}")


if __name__ == "__main__":
    main()
