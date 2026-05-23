"""Web search tool (simulated for demonstration)."""

from __future__ import annotations

import json
from ..tools import Tool, ToolResult


class WebSearchTool(Tool):
    name = "web_search"
    description = "Search the web for information. Returns relevant search results with titles, URLs, and snippets."
    parameters = {
        "query": {
            "type": "string",
            "description": "Search query string",
            "required": True,
        },
        "num_results": {
            "type": "integer",
            "description": "Number of results to return (default: 3)",
        }
    }

    async def execute(self, query: str = "", num_results: int = 3, **kwargs) -> ToolResult:
        # In production, this would call a real search API (SerpAPI, Bing, etc.)
        # For now, return structured placeholder results
        results = []
        for i in range(min(num_results, 5)):
            results.append({
                "title": f"Result {i+1} for: {query}",
                "url": f"https://example.com/result-{i+1}",
                "snippet": f"This is a simulated search result for '{query}'. "
                           f"In production, this tool connects to a real search API "
                           f"like SerpAPI or Bing Search API.",
            })

        output = json.dumps(results, indent=2)
        return ToolResult(
            success=True,
            output=output,
            metadata={"query": query, "result_count": len(results)},
        )
