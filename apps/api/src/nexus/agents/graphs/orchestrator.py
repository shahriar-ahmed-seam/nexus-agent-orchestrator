"""Default orchestrator graph: planner → researcher → coder → critic."""

from __future__ import annotations

from langgraph.graph import END, StateGraph

from ..nodes.coder import coder_node
from ..nodes.critic import critic_node
from ..nodes.planner import planner_node
from ..nodes.researcher import researcher_node
from ..state import OrchestratorState


def build_orchestrator_graph(checkpointer: object | None = None):
    """Build the default orchestrator graph.

    `checkpointer` is optional (we run without one in tests / offline mode).
    """
    g: StateGraph = StateGraph(OrchestratorState)
    g.add_node("planner", planner_node)
    g.add_node("researcher", researcher_node)
    g.add_node("coder", coder_node)
    g.add_node("critic", critic_node)

    g.set_entry_point("planner")
    g.add_edge("planner", "researcher")
    g.add_edge("researcher", "coder")
    g.add_edge("coder", "critic")
    g.add_edge("critic", END)

    return g.compile(checkpointer=checkpointer) if checkpointer else g.compile()
