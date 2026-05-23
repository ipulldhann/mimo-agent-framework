"""Date/time utility tool."""

from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from ..tools import Tool, ToolResult


class DateTimeTool(Tool):
    name = "datetime_tool"
    description = "Get current date, time, timezone info, or perform date arithmetic."
    parameters = {
        "action": {
            "type": "string",
            "description": "Action: 'now' (current datetime), 'parse' (parse a date string), or 'diff' (difference between dates)",
        },
        "date_str": {
            "type": "string",
            "description": "Date string for parse/diff operations (ISO format preferred)",
        },
        "date_str2": {
            "type": "string",
            "description": "Second date string for diff operations",
        },
    }

    async def execute(self, action: str = "now", date_str: str = "",
                      date_str2: str = "", **kwargs) -> ToolResult:
        try:
            if action == "now":
                now = datetime.now(timezone.utc)
                data = {
                    "utc": now.isoformat(),
                    "unix": int(now.timestamp()),
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "day_of_week": now.strftime("%A"),
                }
                return ToolResult(success=True, output=json.dumps(data, indent=2))

            elif action == "parse":
                if not date_str:
                    return ToolResult(success=False, output="", error="date_str required for parse action")
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                return ToolResult(success=True, output=json.dumps({
                    "parsed": dt.isoformat(),
                    "date": dt.strftime("%Y-%m-%d"),
                    "time": dt.strftime("%H:%M:%S"),
                    "day_of_week": dt.strftime("%A"),
                }, indent=2))

            elif action == "diff":
                if not date_str or not date_str2:
                    return ToolResult(success=False, output="", error="Both date_str and date_str2 required")
                dt1 = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                dt2 = datetime.fromisoformat(date_str2.replace("Z", "+00:00"))
                delta = dt2 - dt1
                return ToolResult(success=True, output=json.dumps({
                    "difference_days": delta.days,
                    "difference_hours": delta.total_seconds() / 3600,
                    "difference_seconds": int(delta.total_seconds()),
                }, indent=2))

            else:
                return ToolResult(
                    success=False, output="",
                    error=f"Unknown action '{action}'. Use: now, parse, diff",
                )

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))
