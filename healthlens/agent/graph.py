"""HealthLens agent graph.

    START -> agent --(tool calls)--> tools -> agent
                   \\--(final answer)--> check_citations --(bad page)--> agent
                                                         \\--(ok)--> END

- agent:           the model picks tools (in parallel or in sequence) and writes the answer.
- tools:           runs the tool calls. A failing tool returns its error to the model.
- check_citations: every guideline page cited in the answer must have been returned by
                   search_clinical_guidelines. If not, the agent gets one chance to fix it.

Settings come from .env (CHAT_MODEL and the ones listed in agent/tools.py).
Start the agent with main.py.
"""

import os
import re
from functools import lru_cache

from databricks_langchain import ChatDatabricks
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from agent.tools import get_tools
from models.agent_state import AgentState
from prompts.system_prompt import SYSTEM_PROMPT

load_dotenv()

MAX_TOOL_CALLS = 8  # per question. Stops the model looping on near-identical searches
MAX_CITATION_RETRIES = 1

CORRECTION = (
    "Your last answer cited guideline pages that search_clinical_guidelines did not return: {pages}. "
    "Call search_clinical_guidelines for the content you need, then answer again, "
    "citing only pages the tool returned. Do not mention this correction."
)
UNVERIFIED_NOTE = "\n\n_Note: some page citations above could not be verified against the retrieved text._"


# ---- helpers ---------------------------------------------------------------


@lru_cache(maxsize=1)
def get_llm() -> ChatDatabricks:
    return ChatDatabricks(model=os.environ["CHAT_MODEL"], use_ai_gateway=True, temperature=0, max_retries=3)


def text_of(message) -> str:
    """Message text. Some models return a list of content blocks."""
    content = message.content
    if isinstance(content, list):
        content = "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return str(content)


def unverified_pages(answer: str, messages) -> list[int]:
    """Pages cited in the answer ("p.30", "pp. 30-31") that no guideline search returned."""
    cited = {
        int(n)
        for m in re.finditer(r"\bpp?\.\s*([\d\s,\-\u2013]+)", answer)
        for n in re.findall(r"\d+", m.group(1))
    }
    retrieved = {
        int(n)
        for m in messages
        if m.type == "tool" and m.name == "search_clinical_guidelines"
        for n in re.findall(r"\[[^\],]+,\s*p\.(\d+)\]", str(m.content))
    }
    return sorted(cited - retrieved)


# ---- nodes -----------------------------------------------------------------


def agent_node(state: AgentState) -> dict:
    """Ask the model what to do next: call tools, or answer."""
    messages = state["messages"]
    last_human = max(i for i, m in enumerate(messages) if m.type == "human")
    calls_so_far = sum(m.type == "tool" for m in messages[last_human:])
    # Once the budget is spent the model has no tools left and must answer.
    model = get_llm().bind_tools(get_tools()) if calls_so_far < MAX_TOOL_CALLS else get_llm()
    return {"messages": [model.invoke([SystemMessage(content=SYSTEM_PROMPT), *messages])]}


def check_citations_node(state: AgentState) -> dict:
    """Clean the answer, and send it back once if it cites a page that was never retrieved."""
    messages = state["messages"]
    answer = re.sub(r"\s*\u3010[^\u3011]*\u3011", "", text_of(messages[-1])).strip()  # gpt-oss markers
    bad = unverified_pages(answer, messages)
    retries = state.get("citation_retries", 0)

    if bad and retries < MAX_CITATION_RETRIES:
        fix = HumanMessage(content=CORRECTION.format(pages=", ".join(map(str, bad))))
        return {"messages": [fix], "citation_retries": retries + 1}

    if bad:
        answer += UNVERIFIED_NOTE
    # Same id replaces the model's message with the cleaned answer. The retry count resets.
    return {
        "messages": [AIMessage(content=answer, id=messages[-1].id)],
        "unverified_pages": bad,
        "citation_retries": 0,
    }


# ---- routing ---------------------------------------------------------------


def route_after_agent(state: AgentState) -> str:
    return "tools" if state["messages"][-1].tool_calls else "check_citations"


def route_after_check(state: AgentState) -> str:
    """A correction message means the answer goes back to the agent."""
    return "agent" if state["messages"][-1].type == "human" else END


# ---- graph -----------------------------------------------------------------


def build_graph(checkpointer=None):
    """Compile the agent. The checkpointer keeps the conversation per thread_id."""
    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(get_tools(), handle_tool_errors=True))
    graph.add_node("check_citations", check_citations_node)

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route_after_agent, ["tools", "check_citations"])
    graph.add_edge("tools", "agent")
    graph.add_conditional_edges("check_citations", route_after_check, ["agent", END])
    return graph.compile(checkpointer=checkpointer or MemorySaver())
