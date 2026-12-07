"""State that flows through the HealthLens agent graph."""

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]  # the conversation
    citation_retries: int  # times the citation check sent the answer back
    unverified_pages: list[int]  # pages cited in the answer that were never retrieved
