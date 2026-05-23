"""Code runner tool for executing Python snippets."""

from __future__ import annotations

import io
import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from ..tools import Tool, ToolResult


class CodeRunnerTool(Tool):
    name = "code_runner"
    description = "Execute a Python code snippet and return the output. Useful for calculations, data processing, and demonstrations."
    parameters = {
        "code": {
            "type": "string",
            "description": "Python code to execute",
            "required": True,
        },
        "timeout": {
            "type": "integer",
            "description": "Execution timeout in seconds (default: 10)",
        }
    }

    # Restricted builtins for safety
    SAFE_BUILTINS = {
        "print": print, "range": range, "len": len, "int": int,
        "float": float, "str": str, "bool": bool, "list": list,
        "dict": dict, "tuple": tuple, "set": set, "sorted": sorted,
        "reversed": reversed, "enumerate": enumerate, "zip": zip,
        "map": map, "filter": filter, "sum": sum, "min": min,
        "max": max, "abs": abs, "round": round, "type": type,
        "isinstance": isinstance, "hasattr": hasattr, "getattr": getattr,
        "True": True, "False": False, "None": None,
    }

    async def execute(self, code: str = "", timeout: int = 10, **kwargs) -> ToolResult:
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()

        try:
            # Create restricted globals
            exec_globals = {"__builtins__": self.SAFE_BUILTINS}

            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                exec(code, exec_globals)

            stdout_val = stdout_capture.getvalue()
            stderr_val = stderr_capture.getvalue()

            output_parts = []
            if stdout_val:
                output_parts.append(stdout_val.strip())
            if stderr_val:
                output_parts.append(f"[stderr] {stderr_val.strip()}")

            return ToolResult(
                success=True,
                output="\n".join(output_parts) if output_parts else "Code executed successfully (no output).",
            )

        except Exception as e:
            tb = traceback.format_exc()
            return ToolResult(
                success=False,
                output=stdout_capture.getvalue(),
                error=f"{type(e).__name__}: {e}",
            )
