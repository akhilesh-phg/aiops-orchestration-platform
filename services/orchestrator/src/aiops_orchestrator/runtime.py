"""Agent runtime engine — executes tasks through the LangGraph state machine."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from aiops_orchestrator.graph import compile_agent_runtime
from aiops_orchestrator.modes import AgentMode, TaskStatus
from aiops_orchestrator.state import AgentState

_compiled_graph = None


def get_runtime():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = compile_agent_runtime()
    return _compiled_graph


class AgentRuntimeEngine:
    """Runs agent tasks with Advisory/Supervised/Autonomous mode support."""

    async def run_task(
        self,
        *,
        agent_id: str,
        agent_type: str,
        mode: AgentMode,
        task_input: dict[str, Any],
        task_id: str | None = None,
        approved: bool = False,
    ) -> AgentState:
        task_id = task_id or str(uuid4())
        initial: AgentState = {
            "task_id": task_id,
            "agent_id": agent_id,
            "agent_type": agent_type,
            "mode": mode.value,
            "status": TaskStatus.PENDING,
            "input": task_input,
        }

        runtime = get_runtime()
        result = await runtime.ainvoke(initial)

        # If awaiting approval and caller approved, run execution path
        if (
            result.get("status") == TaskStatus.AWAITING_APPROVAL
            and approved
            and mode != AgentMode.ADVISORY
        ):
            exec_state: AgentState = {**result, "mode": mode.value, "confidence_score": 0.9}
            exec_result = await runtime.ainvoke(
                {**exec_state, "status": TaskStatus.PENDING},
                config={"configurable": {"thread_id": task_id}},
            )
            # Force execution for approved supervised tasks
            from aiops_orchestrator.graph import _complete, _execute

            executed = await _execute({**result, "confidence_score": 0.9})
            return _complete(executed)

        return result

    async def resume_approved_task(self, state: AgentState) -> AgentState:
        """Resume a task that was awaiting approval after human approval."""
        from aiops_orchestrator.graph import _complete, _execute

        executed = await _execute({**state, "confidence_score": 0.9})
        return _complete(executed)
