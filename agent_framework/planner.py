"""Multi-step task planner for the agent."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

from .llm import MiMoLLM
from .memory import ConversationMemory

logger = logging.getLogger(__name__)


@dataclass
class PlanStep:
    """A single step in an execution plan."""
    step_number: int
    description: str
    tool_name: Optional[str] = None
    completed: bool = False
    result: Optional[str] = None


@dataclass
class ExecutionPlan:
    """A multi-step execution plan."""
    task: str
    steps: list[PlanStep] = field(default_factory=list)
    current_step: int = 0

    @property
    def is_complete(self) -> bool:
        return all(s.completed for s in self.steps)

    @property
    def current(self) -> Optional[PlanStep]:
        for step in self.steps:
            if not step.completed:
                return step
        return None

    def advance(self) -> Optional[PlanStep]:
        """Mark current step as complete and return next."""
        for step in self.steps:
            if not step.completed:
                step.completed = True
                break
        return self.current

    def summary(self) -> str:
        """Get a formatted plan summary."""
        lines = [f"Plan for: {self.task}", ""]
        for step in self.steps:
            status = "✅" if step.completed else "⬜"
            tool = f" [{step.tool_name}]" if step.tool_name else ""
            lines.append(f"  {status} Step {step.step_number}: {step.description}{tool}")
        return "\n".join(lines)


class Planner:
    """Plans and manages multi-step task execution."""

    def __init__(self, llm: MiMoLLM, memory: ConversationMemory):
        self.llm = llm
        self.memory = memory

    def create_plan(self, task: str, available_tools: list[str]) -> ExecutionPlan:
        """Create an execution plan for a task."""
        context = self.memory.get_context_summary()
        steps_raw = self.llm.plan(task, available_tools, context)

        plan = ExecutionPlan(task=task)
        for i, step_text in enumerate(steps_raw, 1):
            # Try to extract tool name from step text
            tool_name = None
            for tool in available_tools:
                if tool.lower() in step_text.lower():
                    tool_name = tool
                    break

            plan.steps.append(PlanStep(
                step_number=i,
                description=step_text,
                tool_name=tool_name,
            ))

        logger.info("Created plan with %d steps", len(plan.steps))
        return plan

    def replan(self, original_task: str, completed_steps: list[PlanStep],
               available_tools: list[str], error: str) -> ExecutionPlan:
        """Create a revised plan after a failure."""
        context_parts = [f"Original task: {original_task}", f"Error encountered: {error}", ""]

        context_parts.append("Completed steps:")
        for step in completed_steps:
            if step.completed:
                context_parts.append(f"  - Step {step.step_number}: {step.description} (done)")

        context_parts.append("\nRemaining steps need revision due to the error.")
        context = "\n".join(context_parts)

        steps_raw = self.llm.plan(
            f"Revise plan for: {original_task}",
            available_tools,
            context,
        )

        plan = ExecutionPlan(task=original_task)
        for i, step_text in enumerate(steps_raw, 1):
            tool_name = None
            for tool in available_tools:
                if tool.lower() in step_text.lower():
                    tool_name = tool
                    break
            plan.steps.append(PlanStep(
                step_number=i,
                description=step_text,
                tool_name=tool_name,
            ))

        return plan
