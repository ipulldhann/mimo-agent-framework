"""Built-in tools for the agent framework."""

from .calculator import CalculatorTool
from .web_search import WebSearchTool
from .code_runner import CodeRunnerTool
from .datetime_tool import DateTimeTool

__all__ = ["CalculatorTool", "WebSearchTool", "CodeRunnerTool", "DateTimeTool"]


def get_all_builtin_tools():
    """Get instances of all built-in tools."""
    return [CalculatorTool(), WebSearchTool(), CodeRunnerTool(), DateTimeTool()]
