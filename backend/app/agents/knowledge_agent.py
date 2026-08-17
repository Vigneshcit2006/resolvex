"""Knowledge Agent — answers questions using retrieved policy evidence only.

Never invents policy. If no matching policy is found, it says so explicitly
rather than fabricating an answer.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.services.tool_client import ToolClient

AGENT_NAME = "knowledge_agent"


@dataclass
class KnowledgeAnswer:
    answer: str
    source: str
    confidence: float
    policy_title: str | None


class KnowledgeAgent:
    def __init__(self, tools: ToolClient, request_id: str):
        self.tools = tools
        self.request_id = request_id

    def _log(self, message: str, status: str = "info"):
        self.tools.log_event(self.request_id, AGENT_NAME, "retrieval", message, status)

    def answer(self, query: str) -> KnowledgeAnswer:
        self._log(f"Searching policy knowledge base for: \"{query}\"")
        result = self.tools.search_policy(query)
        matches = result.get("matches", [])
        if not matches:
            self._log("No matching policy found.", "warning")
            return KnowledgeAnswer(
                answer="I could not find an enterprise policy that addresses this. Escalating to a human for a definitive answer.",
                source="none", confidence=0.0, policy_title=None,
            )
        top = matches[0]
        confidence = min(1.0, 0.5 + 0.15 * top["score"])
        self._log(f"Found policy \"{top['title']}\" (confidence {confidence:.0%}).", "success")
        return KnowledgeAnswer(
            answer=top["content"], source=f"policy#{top['id']}", confidence=confidence, policy_title=top["title"],
        )
