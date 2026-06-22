from typing import Dict, List, Tuple

from langchain_core.documents import Document

from config import (
    LOW_CONFIDENCE_DISTANCE,
    MAX_DISSATISFACTION_MESSAGES,
    SENSITIVE_KEYWORDS,
)


def is_sensitive_issue(user_message: str) -> bool:
    text = user_message.lower()
    return any(keyword in text for keyword in SENSITIVE_KEYWORDS)


def is_dissatisfied(user_message: str) -> bool:
    text = user_message.lower()

    dissatisfaction_keywords = [
        "still not working",
        "not solved",
        "doesn't help",
        "does not help",
        "useless",
        "same problem",
        "again",
        "nothing works",
        "i already tried",
        "i tried everything",
    ]

    return any(keyword in text for keyword in dissatisfaction_keywords)


def should_escalate(
    user_message: str,
    retrieval_results: List[Tuple[Document, float]],
    dissatisfied_count: int,
) -> Dict:
    """
    Decides whether to escalate the conversation to a human agent.
    """
    reasons = []

    if not retrieval_results:
        reasons.append("No relevant information found in the knowledge base.")

    if retrieval_results:
        best_distance = retrieval_results[0][1]

        if best_distance > LOW_CONFIDENCE_DISTANCE:
            reasons.append(
                f"Retrieval confidence is low. Best distance: {best_distance:.4f}"
            )

    if dissatisfied_count >= MAX_DISSATISFACTION_MESSAGES:
        reasons.append("User remained dissatisfied after multiple interactions.")

    if is_sensitive_issue(user_message):
        reasons.append("Billing, legal, or account-sensitive issue detected.")

    return {
        "escalate": len(reasons) > 0,
        "reasons": reasons,
    }


def build_handoff_summary(
    persona: str,
    user_message: str,
    conversation_history: List[Dict],
    retrieval_results: List[Tuple[Document, float]],
    escalation_reasons: List[str],
) -> Dict:
    """
    Creates a structured human handoff summary.

    Important:
    If retrieval confidence is low, irrelevant retrieved documents are not treated
    as trusted documents used.
    """
    documents_used = []

    for document, score in retrieval_results:
        if score <= LOW_CONFIDENCE_DISTANCE:
            source = document.metadata.get("source", "Unknown source")

            if source not in documents_used:
                documents_used.append(source)

    if not documents_used:
        documents_used = ["No reliable knowledge base document used"]

    attempted_steps = []

    for item in conversation_history:
        if item.get("role") == "assistant":
            content = item.get("content", "")

            if content.startswith("Hello! Please tell me"):
                continue

            if "escalated to a human support representative" in content:
                continue

            attempted_steps.append(content[:180])

    if not attempted_steps:
        attempted_steps = ["No troubleshooting steps attempted yet"]

    return {
        "persona": persona,
        "issue": user_message,
        "conversation_history": conversation_history,
        "documents_used": documents_used,
        "attempted_steps": attempted_steps,
        "escalation_reasons": escalation_reasons,
        "recommendation": (
            "Route this conversation to a human support representative. "
            "Review the escalation reason, verify account-specific details if needed, "
            "and continue from the latest customer message."
        ),
    }