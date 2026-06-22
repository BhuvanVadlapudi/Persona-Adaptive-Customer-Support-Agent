import os
from typing import List, Tuple

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_core.documents import Document

from config import GEMINI_CHAT_MODEL


def format_retrieved_context(retrieval_results: List[Tuple[Document, float]]) -> str:
    """
    Converts retrieved chunks into a clean context block for the LLM.
    """
    context_blocks = []

    for index, (document, score) in enumerate(retrieval_results, start=1):
        metadata = document.metadata

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")
        section = metadata.get("section", "Unknown section")

        location = f"Page {page}" if page else f"Section: {section}"

        context_blocks.append(
            f"""
[Source {index}]
Document File Name: {source}
Location: {location}
Distance: {score:.4f}
Content:
{document.page_content}
"""
        )

    return "\n".join(context_blocks)


def get_unique_source_names(retrieval_results: List[Tuple[Document, float]]) -> str:
    """
    Returns comma-separated unique source document names.
    """
    source_names = []

    for document, _ in retrieval_results:
        source = document.metadata.get("source", "Unknown source")

        if source not in source_names:
            source_names.append(source)

    return ", ".join(source_names)


def get_style_instruction(persona: str) -> str:
    """
    Returns response style based on detected persona.
    """
    if persona == "Technical Expert":
        return """
Use a technical tone.
Give clear troubleshooting steps.
Mention root cause only if supported by the retrieved context.
Use technical terms only when present in the retrieved context.
"""

    if persona == "Business Executive":
        return """
Use a concise business-focused tone.
Focus on impact, priority, and resolution guidance.
Avoid unnecessary technical jargon.
Keep the answer decision-friendly.
"""

    return """
Use an empathetic tone.
Use simple language.
Acknowledge the user's frustration.
Give clear action steps.
Avoid overwhelming the user.
"""


def ensure_complete_answer(answer: str) -> str:
    """
    Prevents showing responses that end mid-sentence.
    """
    answer = answer.strip()

    if not answer:
        return (
            "The available documentation was retrieved, but the model did not return "
            "a complete answer. Please retry or escalate to human support."
        )

    if not answer.endswith((".", "!", "?", ")", "]")):
        answer += (
            "\n\nNote: The generated response appeared incomplete. "
            "Please retry or escalate this conversation to a human support representative."
        )

    return answer


def generate_grounded_response(
    user_message: str,
    persona: str,
    retrieval_results: List[Tuple[Document, float]],
) -> str:
    """
    Generates the final answer using only retrieved knowledge base content.
    """
    load_dotenv()

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found. Please check your .env file.")

    client = genai.Client(api_key=api_key)

    context = format_retrieved_context(retrieval_results)
    style_instruction = get_style_instruction(persona)
    source_names = get_unique_source_names(retrieval_results)

    prompt = f"""
You are a persona-aware customer support agent for CloudDesk Pro.

Use ONLY the retrieved knowledge base context.
Do not use outside knowledge.
Do not invent product features, policies, prices, timelines, or technical details.

Detected Persona:
{persona}

Persona Style:
{style_instruction}

Retrieved Knowledge Base Context:
{context}

Customer Question:
{user_message}

Write a DIRECT support answer for the latest customer question.

Important response rules:
- Do NOT repeat the customer's question.
- Do NOT summarize conversation history.
- Do NOT say "the user asked" or "the customer said".
- Do NOT include internal reasoning.
- Start directly with the useful answer.
- If the persona is Frustrated User, use only one short empathy sentence, then give steps.
- Maximum 150 words.
- Use only information from retrieved context.
- End with "Sources Used:" and list actual document file names only.
- Do not write [Source 1], [Source 2], or source numbers.
- Use these source file names exactly if used: {source_names}

Format:

Answer:
...

Steps:
1. ...
2. ...
3. ...

Escalation:
...

Sources Used:
document_name.md, document_name.pdf
"""

    response = client.models.generate_content(
        model=GEMINI_CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,
            max_output_tokens=1200,
            thinking_config=types.ThinkingConfig(
                thinking_budget=0
            ),
        ),
    )

    answer = response.text or ""

    return ensure_complete_answer(answer)


def format_sources(retrieval_results: List[Tuple[Document, float]]) -> List[dict]:
    """
    Formats retrieved sources for UI or CLI display.
    """
    sources = []

    for document, score in retrieval_results:
        metadata = document.metadata

        source = metadata.get("source", "Unknown source")
        page = metadata.get("page")
        section = metadata.get("section", "Unknown section")

        location = f"Page {page}" if page else f"Section: {section}"

        sources.append(
            {
                "source": source,
                "location": location,
                "distance": round(score, 4),
            }
        )

    return sources