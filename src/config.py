from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "support_knowledge_base"

# For langchain-google-genai==2.1.4
EMBEDDING_MODEL = "models/gemini-embedding-001"

# Gemini chat model
GEMINI_CHAT_MODEL = "gemini-2.5-flash"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120
TOP_K = 4

# Lower distance = better match.
# If best result distance is above this, we escalate.
LOW_CONFIDENCE_DISTANCE = 0.70

MAX_DISSATISFACTION_MESSAGES = 2

SENSITIVE_KEYWORDS = [
    "billing",
    "charged twice",
    "double charged",
    "refund",
    "invoice dispute",
    "payment failed",
    "legal",
    "lawsuit",
    "lawyer",
    "compliance",
    "account owner",
    "identity verification",
    "delete account",
    "data deletion",
]