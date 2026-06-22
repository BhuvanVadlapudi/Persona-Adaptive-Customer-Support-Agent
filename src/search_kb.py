import os

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

from config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    TOP_K,
)


def get_vectorstore():
    """
    Opens the existing ChromaDB vector database.
    """
    load_dotenv()

    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found. Please check your .env file.")

    embeddings = GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )

    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
    )

    try:
        count = vectorstore._collection.count()
        print(f"📦 ChromaDB contains {count} chunks")
    except Exception:
        print("⚠️ Could not count ChromaDB chunks")

    return vectorstore


def search_knowledge_base(query: str, k: int = TOP_K):
    """
    Searches the knowledge base and returns top-k matching chunks.
    """
    vectorstore = get_vectorstore()

    results = vectorstore.similarity_search_with_score(
        query=query,
        k=k,
    )

    return results


def print_results(query: str, results):
    print("\n" + "=" * 80)
    print(f"🔎 Query: {query}")
    print("=" * 80)

    if not results:
        print("❌ No relevant documents found.")
        return

    for index, (document, score) in enumerate(results, start=1):
        metadata = document.metadata

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")
        section = metadata.get("section", "Unknown section")

        if page:
            location = f"Page {page}"
        else:
            location = f"Section: {section}"

        snippet = document.page_content.replace("\n", " ")
        if len(snippet) > 500:
            snippet = snippet[:500] + "..."

        print(f"\nResult {index}")
        print("-" * 80)
        print(f"Source   : {source}")
        print(f"Location : {location}")
        print(f"Distance : {score:.4f}")
        print(f"Snippet  : {snippet}")


def main():
    if not CHROMA_DIR.exists():
        print("❌ ChromaDB not found.")
        print("Run this first: python src/ingest_kb.py")
        return

    print("✅ Knowledge base search is ready.")
    print("Type your question below.")
    print("Type 'exit' to stop.\n")

    while True:
        query = input("Ask a support question: ").strip()

        if query.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not query:
            continue

        results = search_knowledge_base(query)
        print_results(query, results)


if __name__ == "__main__":
    main()