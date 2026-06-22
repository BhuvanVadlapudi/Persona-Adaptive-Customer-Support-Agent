import os
import shutil

from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

from config import (
    DATA_DIR,
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)

from kb_loader import load_documents


def split_documents(documents):
    """
    Splits large documents into smaller chunks.

    Why?
    If we store a full long document as one piece, retrieval becomes weak.
    Small chunks help the system find exact relevant information.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = text_splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index

    return chunks


def main():
    load_dotenv()

    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found. Please check your .env file.")

    print("📂 Loading documents from /data...")
    documents = load_documents(DATA_DIR)
    print(f"✅ Loaded {len(documents)} document sections/pages")

    print("✂️ Splitting documents into chunks...")
    chunks = split_documents(documents)
    print(f"✅ Created {len(chunks)} chunks")

    print("🧠 Creating Gemini embeddings...")
    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    if CHROMA_DIR.exists():
        print("♻️ Existing ChromaDB found. Rebuilding it...")
        shutil.rmtree(CHROMA_DIR)

    print("💾 Saving chunks into ChromaDB...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )

    if hasattr(vectorstore, "persist"):
        vectorstore.persist()

    print("\n✅ Phase 3 ingestion complete!")
    print(f"📁 Vector database saved at: {CHROMA_DIR}")
    print("Next run: python src/search_kb.py")


if __name__ == "__main__":
    main()