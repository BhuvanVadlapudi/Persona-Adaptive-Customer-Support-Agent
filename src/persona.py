from typing import Literal

Persona = Literal["Technical Expert", "Frustrated User", "Business Executive"]


def is_greeting_or_smalltalk(user_message: str) -> bool:
    """
    Detects greetings or very short small-talk messages.
    These should not trigger RAG retrieval.
    """
    text = user_message.lower().strip()

    greetings = {
        "hi",
        "hello",
        "hey",
        "hii",
        "hai",
        "good morning",
        "good afternoon",
        "good evening",
        "thanks",
        "thank you",
        "ok",
        "okay",
    }

    return text in greetings or len(text.split()) <= 1


def detect_persona(user_message: str) -> Persona:
    """
    Rule-based persona detection.

    Technical Expert:
    Uses technical terms, APIs, logs, status codes, configs.

    Frustrated User:
    Uses emotional language, urgency, repeated complaints.

    Business Executive:
    Focuses on impact, ETA, operations, SLA, and business risk.
    """
    text = user_message.lower()

    technical_keywords = [
        "api",
        "logs",
        "log",
        "stack trace",
        "status code",
        "401",
        "403",
        "500",
        "token",
        "authentication",
        "webhook",
        "endpoint",
        "payload",
        "config",
        "configuration",
        "saml",
        "sso",
        "json",
        "request",
        "response",
        "headers",
        "oauth",
        "bearer",
    ]

    frustrated_keywords = [
        "nothing works",
        "tried everything",
        "frustrated",
        "angry",
        "annoyed",
        "urgent",
        "immediately",
        "asap",
        "again and again",
        "not working",
        "waste",
        "terrible",
        "fed up",
        "stuck",
        "still not working",
        "doesn't help",
        "does not help",
    ]

    executive_keywords = [
        "business impact",
        "operations",
        "customers affected",
        "revenue",
        "downtime",
        "sla",
        "eta",
        "timeline",
        "priority",
        "executive",
        "management",
        "risk",
        "impact",
        "resolved",
        "resolution time",
        "expected resolution",
    ]

    technical_score = sum(1 for word in technical_keywords if word in text)
    frustrated_score = sum(1 for word in frustrated_keywords if word in text)
    executive_score = sum(1 for word in executive_keywords if word in text)

    scores = {
        "Technical Expert": technical_score,
        "Frustrated User": frustrated_score,
        "Business Executive": executive_score,
    }

    best_persona = max(scores, key=scores.get)

    if scores[best_persona] == 0:
        return "Frustrated User"

    return best_persona