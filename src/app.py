import os
import warnings

import streamlit as st
from langchain_core._api.deprecation import LangChainDeprecationWarning

from persona import detect_persona, is_greeting_or_smalltalk
from search_kb import search_knowledge_base
from escalation import (
    is_dissatisfied,
    should_escalate,
    build_handoff_summary,
)
from response_generator import (
    generate_grounded_response,
    format_sources,
)
from config import CHROMA_DIR, LOW_CONFIDENCE_DISTANCE


warnings.filterwarnings("ignore", category=LangChainDeprecationWarning)


def filter_sources_by_confidence(retrieval_results, sources):
    """
    Hides retrieved sources when retrieval confidence is low.
    This prevents random unrelated documents from appearing for unrelated questions.
    """
    if not retrieval_results:
        return []

    best_distance = retrieval_results[0][1]

    if best_distance > LOW_CONFIDENCE_DISTANCE:
        return []

    return sources


def display_sources(sources):
    """
    Displays retrieved sources in a clean UI format.
    """
    if not sources:
        st.write("No reliable sources found.")
        return

    for source in sources:
        st.write(
            f"**{source['source']}** — {source['location']} "
            f"| Distance: `{source['distance']}`"
        )


def display_handoff_summary(summary):
    """
    Displays human handoff summary in readable format instead of JSON.
    """
    st.markdown("### 🧾 Human Handoff Summary")

    st.markdown(f"**Detected Persona:** {summary['persona']}")
    st.markdown(f"**Current Issue:** {summary['issue']}")

    st.markdown("**Escalation Reasons:**")
    for reason in summary["escalation_reasons"]:
        st.markdown(f"- {reason}")

    st.markdown("**Reliable Documents Used:**")
    for document in summary["documents_used"]:
        st.markdown(f"- {document}")

    st.markdown("**Actions Already Attempted:**")
    for step in summary["attempted_steps"]:
        st.markdown(f"- {step}")

    st.markdown("**Recommended Next Steps:**")
    st.markdown(summary["recommendation"])

def load_api_key_from_streamlit_secrets():
    """
    Loads GOOGLE_API_KEY from Streamlit Cloud secrets and exposes it
    as an environment variable for LangChain and Gemini SDK.
    """
    try:
        api_key = st.secrets.get("GOOGLE_API_KEY")
    except Exception:
        api_key = None

    if api_key:
        api_key = str(api_key).strip()
        os.environ["GOOGLE_API_KEY"] = api_key
        os.environ["GEMINI_API_KEY"] = api_key

st.set_page_config(
    page_title="Persona-Adaptive Customer Support Agent",
    page_icon="🤖",
    layout="wide",
)

load_api_key_from_streamlit_secrets()

st.title("🤖 Persona-Adaptive Customer Support Agent")
st.caption("LLM + RAG + Persona Detection + Human Escalation")


if not CHROMA_DIR.exists():
    st.warning("ChromaDB not found. Building knowledge base index now...")

    with st.spinner("Ingesting knowledge base documents. This may take a moment..."):
        try:
            from ingest_kb import main as ingest_knowledge_base
            ingest_knowledge_base()
            st.success("Knowledge base index created successfully.")
            st.rerun()
        except Exception as error:
            st.error("Failed to build ChromaDB.")
            st.exception(error)
            st.stop()
    


if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

if "dissatisfied_count" not in st.session_state:
    st.session_state.dissatisfied_count = 0


with st.sidebar:
    st.header("📌 Project Flow")
    st.write(
        """
        User Query  
        → Greeting Check  
        → Persona Detection  
        → Knowledge Base Retrieval  
        → Grounded Response Generation  
        → Escalation Check  
        → Human Handoff Summary
        """
    )


    st.header("⚙️ Controls")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.session_state.dissatisfied_count = 0
        st.rerun()


# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            if "persona" in message:
                st.info(f"Detected Persona: {message['persona']}")

            if "escalation_status" in message:
                if message["escalation_status"] == "ESCALATED":
                    st.error("Escalation Status: ESCALATED")
                else:
                    st.success("Escalation Status: Not escalated")

            if "sources" in message:
                with st.expander("📚 Retrieved Sources", expanded=False):
                    display_sources(message["sources"])

            if "handoff_summary" in message:
                with st.expander("🧾 Human Handoff Summary", expanded=False):
                    display_handoff_summary(message["handoff_summary"])


user_message = st.chat_input("Ask a support question...")

if user_message:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    st.session_state.conversation_history.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    # Greeting or small talk should not trigger RAG.
    if is_greeting_or_smalltalk(user_message):
        assistant_content = (
            "Hello! Please tell me the support issue you need help with, "
            "such as password reset, billing, API errors, dashboard latency, SSO, or refunds."
        )

        with st.chat_message("assistant"):
            st.markdown(assistant_content)

        st.session_state.conversation_history.append(
            {
                "role": "assistant",
                "content": assistant_content,
            }
        )

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": assistant_content,
            }
        )

        st.stop()

    if is_dissatisfied(user_message):
        st.session_state.dissatisfied_count += 1

    persona = detect_persona(user_message)

    with st.spinner("Retrieving relevant knowledge base articles..."):
        retrieval_results = search_knowledge_base(user_message)

    sources = format_sources(retrieval_results)
    sources = filter_sources_by_confidence(retrieval_results, sources)

    escalation_result = should_escalate(
        user_message=user_message,
        retrieval_results=retrieval_results,
        dissatisfied_count=st.session_state.dissatisfied_count,
    )

    with st.chat_message("assistant"):
        if escalation_result["escalate"]:
            assistant_content = (
                "I could not answer this confidently from the available CloudDesk Pro "
                "knowledge base. This has been escalated to a human support representative."
            )

            st.markdown(assistant_content)
            st.error("Escalation Status: ESCALATED")

            st.markdown("**Escalation Reasons:**")
            for reason in escalation_result["reasons"]:
                st.markdown(f"- {reason}")

            handoff_summary = build_handoff_summary(
                persona=persona,
                user_message=user_message,
                conversation_history=st.session_state.conversation_history,
                retrieval_results=retrieval_results,
                escalation_reasons=escalation_result["reasons"],
            )

            with st.expander("🧾 Human Handoff Summary", expanded=False):
                display_handoff_summary(handoff_summary)

            with st.expander("📚 Retrieved Sources", expanded=False):
                display_sources(sources)

            st.info(f"Detected Persona: {persona}")

            st.session_state.conversation_history.append(
                {
                    "role": "assistant",
                    "content": assistant_content,
                }
            )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": assistant_content,
                    "persona": persona,
                    "sources": sources,
                    "escalation_status": "ESCALATED",
                    "handoff_summary": handoff_summary,
                }
            )

        else:
            with st.spinner("Generating grounded response..."):
                response = generate_grounded_response(
                    user_message=user_message,
                    persona=persona,
                    retrieval_results=retrieval_results,
                )

            # Direct answer appears first.
            st.markdown(response)

            # Supporting details appear after the answer.
            st.info(f"Detected Persona: {persona}")
            st.success("Escalation Status: Not escalated")

            with st.expander("📚 Retrieved Sources", expanded=False):
                display_sources(sources)

            st.session_state.conversation_history.append(
                {
                    "role": "assistant",
                    "content": response,
                }
            )

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": response,
                    "persona": persona,
                    "sources": sources,
                    "escalation_status": "NOT_ESCALATED",
                }
            )
