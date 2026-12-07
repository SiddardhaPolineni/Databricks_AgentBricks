"""Start the HealthLens agent.

    uv run python main.py                  interactive chat
    uv run python main.py "your question"  one question
"""

import sys
import uuid

from langchain_core.messages import HumanMessage

from agent.graph import build_graph, text_of


def ask(graph, question: str, thread_id: str) -> str:
    """Send one question. The thread_id keeps the conversation memory."""
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 40}
    result = graph.invoke({"messages": [HumanMessage(content=question)]}, config)

    messages = result["messages"]
    start = max(i for i, m in enumerate(messages) if m.type == "human" and m.content == question)
    for message in messages[start:]:
        for call in getattr(message, "tool_calls", None) or []:
            print(f"  [tool] {call['name']}")
    return text_of(messages[-1]).strip()


def main() -> None:
    # Models emit characters (for example non-breaking hyphens) the Windows console cannot encode.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    graph = build_graph()
    thread_id = str(uuid.uuid4())

    if len(sys.argv) > 1:
        print("\n" + ask(graph, " ".join(sys.argv[1:]), thread_id))
        return

    print("HealthLens agent. Type 'exit' to quit.")
    while True:
        question = input("\nyou> ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        print("\n" + ask(graph, question, thread_id))


if __name__ == "__main__":
    main()
