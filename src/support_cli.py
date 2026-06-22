import json
import warnings

from langchain_core._api.deprecation import LangChainDeprecationWarning

from persona import detect_persona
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


warnings.filterwarnings("ignore", category=LangChainDeprecationWarning)


def print_sources(sources):
    print("\n📚 Retrieved Sources:")

    if not sources:
        print("No sources found.")
        return

    for index, source in enumerate(sources, start=1):
        print(
            f"{index}. {source['source']} | {source['location']} | Distance: {source['distance']}"
        )


def main():
    print("\n🤖 Persona-Adaptive Customer Support Agent")
    print("Type your support question below.")
    print("Type 'exit' to stop.\n")

    conversation_history = []
    dissatisfied_count = 0

    while True:
        user_message = input("Customer: ").strip()

        if user_message.lower() in {"exit", "quit"}:
            print("Agent: Goodbye!")
            break

        if not user_message:
            continue

        conversation_history.append(
            {
                "role": "user",
                "content": user_message,
            }
        )

        if is_dissatisfied(user_message):
            dissatisfied_count += 1

        persona = detect_persona(user_message)

        retrieval_results = search_knowledge_base(user_message)
        sources = format_sources(retrieval_results)

        escalation_result = should_escalate(
            user_message=user_message,
            retrieval_results=retrieval_results,
            dissatisfied_count=dissatisfied_count,
        )

        print("\n" + "=" * 80)
        print(f"🧑 Detected Persona: {persona}")
        print_sources(sources)

        if escalation_result["escalate"]:
            print("\n🚨 Escalation Status: ESCALATED")
            print("Reasons:")

            for reason in escalation_result["reasons"]:
                print(f"- {reason}")

            handoff_summary = build_handoff_summary(
                persona=persona,
                user_message=user_message,
                conversation_history=conversation_history,
                retrieval_results=retrieval_results,
                escalation_reasons=escalation_result["reasons"],
            )

            print("\n🧾 Human Handoff Summary:")
            print(json.dumps(handoff_summary, indent=2, ensure_ascii=False))

            conversation_history.append(
                {
                    "role": "assistant",
                    "content": "Conversation escalated to human support.",
                }
            )

        else:
            print("\n✅ Escalation Status: Not escalated")

            response = generate_grounded_response(
                user_message=user_message,
                persona=persona,
                retrieval_results=retrieval_results,
            )

            print("\nAgent Response:")
            print(response)

            conversation_history.append(
                {
                    "role": "assistant",
                    "content": response,
                }
            )

        print("=" * 80 + "\n")


if __name__ == "__main__":
    main()