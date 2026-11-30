"""agent.graph sub-module — LangGraph machine construction (shim)."""

from __future__ import annotations

from ziso.kernel.contracts import Module, Tier


class GraphSubmodule(Module):
    id = "agent.graph"
    tier = Tier.CORE

    def register(self, ctx) -> None:
        ctx.register_service(
            "graph_builder",
            lambda: __import__("ziso.modules.agent.lib.agent_graph", fromlist=["ZisoAgentGraph"]).ZisoAgentGraph,
        )

    def start(self, ctx) -> None:
        pass

    def stop(self, ctx) -> None:
        pass
