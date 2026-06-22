from pathlib import Path
from typing import List

from pypdf import PdfReader
from langchain_core.documents import Document


SUPPORTED_EXTENSIONS = {".md", ".txt", ".pdf"}


def get_section_name(text: str, fallback: str) -> str:
    """
    Finds the first heading in a Markdown or text file.
    If no heading is found, it uses the file name.
    """
    for line in text.splitlines():
        clean_line = line.strip()

        if clean_line.startswith("#"):
            return clean_line.replace("#", "").strip()

    return fallback


def load_text_file(file_path: Path) -> List[Document]:
    """
    Loads .md and .txt files.
    """
    text = file_path.read_text(encoding="utf-8")

    if not text.strip():
        return []

    section = get_section_name(text, file_path.stem)

    return [
        Document(
            page_content=text,
            metadata={
                "source": file_path.name,
                "section": section,
                "file_type": file_path.suffix.lower(),
            },
        )
    ]


def load_pdf_file(file_path: Path) -> List[Document]:
    """
    Loads PDF files page by page.
    Each page becomes one LangChain Document.
    """
    reader = PdfReader(str(file_path))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if not text.strip():
            continue

        documents.append(
            Document(
                page_content=text,
                metadata={
                    "source": file_path.name,
                    "page": page_number,
                    "section": f"Page {page_number}",
                    "file_type": ".pdf",
                },
            )
        )

    return documents


def load_documents(data_dir: Path) -> List[Document]:
    """
    Loads all supported knowledge base files from the /data folder.
    """
    if not data_dir.exists():
        raise FileNotFoundError(f"Data folder not found: {data_dir}")

    all_documents = []

    for file_path in sorted(data_dir.iterdir()):
        if not file_path.is_file():
            continue

        # Skip README because it is not a customer support article
        if file_path.name.lower() == "readme.md":
            continue

        extension = file_path.suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:
            continue

        if extension in {".md", ".txt"}:
            documents = load_text_file(file_path)
        elif extension == ".pdf":
            documents = load_pdf_file(file_path)
        else:
            documents = []

        all_documents.extend(documents)

    if not all_documents:
        raise ValueError("No valid knowledge base documents found in the data folder.")

    return all_documents