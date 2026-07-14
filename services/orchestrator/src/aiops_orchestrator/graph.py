"""LangGraph agent runtime — state machine with Advisory/Supervised/Autonomous modes."""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, StateGraph

from aiops_orchestrator.agents import AGENT_REGISTRY
from aiops_orchestrator.confidence_v2 import ConfidenceScorerV2
from aiops_orchestrator.modes import AgentMode, TaskStatus
from aiops_orchestrator.state import AgentState

_scorer = ConfidenceScorerV2()


def _get_agent_handler(agent_type: str):
    agent_cls = AGENT_REGISTRY.get(agent_type)
    if agent_cls is None:
        return None
    return agent_cls()


def _plan(state: AgentState) -> AgentState:
    """Generate an execution plan using the specialized agent handler."""
    task_input = state.get("input", {})
    agent_type = state.get("agent_type", "cicd")
    environment = task_input.get("environment", "staging")

    handler = _get_agent_handler(agent_type)
    if handler:
        plan = handler.plan(task_input, environment)
        model_confidence = handler.model_confidence(task_input)
        complexity = handler.complexity(task_input)
    else:
        plan = {
            "steps": [
                {"action": "analyze", "target": task_input.get("target", "unknown")},
                {"action": "propose", "description": task_input.get("description", "")},
            ],
            "summary": f"Plan for {agent_type} task",
        }
        model_confidence = task_input.get("confidence_hint", 0.75)
        complexity = 0.4

    agent_success_rate = task_input.get("agent_success_rate")
    connector_health_score = task_input.get("connector_health_score", 1.0)
    classification = task_input.get("data_classification", "INTERNAL")
    classification_penalty = {
        "PUBLIC": 0.0,
        "INTERNAL": 0.0,
        "CONFIDENTIAL": 0.05,
        "RESTRICTED": 0.15,
    }.get(classification, 0.0)

    breakdown = _scorer.score_with_breakdown(
        model_confidence=model_confidence,
        environment=environment,
        complexity=complexity,
        agent_success_rate=agent_success_rate,
        connector_health_score=connector_health_score,
        data_classification_penalty=classification_penalty,
    )
    confidence_score = breakdown["score"]

    return {
        **state,
        "status": TaskStatus.PLANNING,
        "plan": plan,
        "confidence_score": confidence_score,
        "confidence_level": breakdown["level"],
        "confidence_breakdown": breakdown,
    }


def _route_by_mode(state: AgentState) -> str:
    mode = state.get("mode", AgentMode.ADVISORY)
    confidence = state.get("confidence_score", 0.0)

    if mode == AgentMode.ADVISORY:
        return "recommend"
    if mode == AgentMode.SUPERVISED:
        return "await_approval"
    if _scorer.should_reject(confidence, mode):
        return "reject"
    if _scorer.should_auto_execute(confidence, mode):
        return "execute"
    if _scorer.requires_approval(confidence, mode):
        return "await_approval"
    return "reject"


def _recommend(state: AgentState) -> AgentState:
    """Advisory mode: post recommendation only, no execution."""
    plan = state.get("plan", {})
    confidence = state.get("confidence_score", 0.0)
    recommendation = {
        "type": "recommendation",
        "title": plan.get("summary", "Agent recommendation"),
        "steps": plan.get("steps", []),
        "confidence_score": confidence,
        "confidence_level": state.get("confidence_level"),
        "triage": plan.get("triage"),
        "message": "Review this recommendation in the dashboard. No actions were executed.",
    }
    return {
        **state,
        "status": TaskStatus.RECOMMENDING,
        "recommendation": recommendation,
        "requires_approval": False,
    }


def _await_approval(state: AgentState) -> AgentState:
    plan = state.get("plan", {})
    confidence = state.get("confidence_score", 0.0)
    return {
        **state,
        "status": TaskStatus.AWAITING_APPROVAL,
        "requires_approval": True,
        "recommendation": {
            "type": "approval_request",
            "title": plan.get("summary", "Action requires approval"),
            "steps": plan.get("steps", []),
            "confidence_score": confidence,
            "confidence_level": state.get("confidence_level"),
            "risk_level": _risk_level(confidence),
        },
    }


def _risk_level(confidence: float) -> str:
    if confidence >= 0.85:
        return "low"
    if confidence >= 0.60:
        return "medium"
    return "high"


async def _execute(state: AgentState) -> AgentState:
    """Execute the planned action (Supervised after approval or Autonomous)."""
    from aiops_orchestrator.connector_steps import execute_plan_steps

    plan = state.get("plan", {})
    agent_type = state.get("agent_type", "")
    task_input = state.get("input", {})
    connector_bindings = task_input.get("connector_bindings")

    exec_result = await execute_plan_steps(
        plan,
        connector_bindings=connector_bindings,
    )

    return {
        **state,
        "status": TaskStatus.EXECUTING,
        "result": {
            **exec_result,
            "agent_type": agent_type,
            "plan_summary": plan.get("summary"),
        },
    }


def _reject(state: AgentState) -> AgentState:
    confidence = state.get("confidence_score", 0.0)
    return {
        **state,
        "status": TaskStatus.REJECTED,
        "error": f"Confidence score {confidence:.2f} below threshold; action rejected",
        "requires_approval": False,
    }


def _complete(state: AgentState) -> AgentState:
    status = state.get("status")
    if status == TaskStatus.RECOMMENDING:
        final_status = TaskStatus.COMPLETED
    elif status == TaskStatus.EXECUTING:
        final_status = TaskStatus.COMPLETED
    elif status == TaskStatus.AWAITING_APPROVAL:
        final_status = TaskStatus.AWAITING_APPROVAL
    elif status == TaskStatus.REJECTED:
        final_status = TaskStatus.REJECTED
    else:
        final_status = TaskStatus.COMPLETED
    return {**state, "status": final_status}


def build_agent_graph() -> StateGraph:
    """Build the LangGraph state machine for agent task execution."""
    graph = StateGraph(AgentState)

    graph.add_node("plan", _plan)
    graph.add_node("recommend", _recommend)
    graph.add_node("await_approval", _await_approval)
    graph.add_node("execute", _execute)
    graph.add_node("reject", _reject)
    graph.add_node("complete", _complete)

    graph.set_entry_point("plan")
    graph.add_conditional_edges(
        "plan",
        _route_by_mode,
        {
            "recommend": "recommend",
            "await_approval": "await_approval",
            "execute": "execute",
            "reject": "reject",
        },
    )
    graph.add_edge("recommend", "complete")
    graph.add_edge("await_approval", "complete")
    graph.add_edge("execute", "complete")
    graph.add_edge("reject", "complete")
    graph.add_edge("complete", END)

    return graph


def compile_agent_runtime():
    return build_agent_graph().compile()
