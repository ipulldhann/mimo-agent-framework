# MiMo Agent Framework 🤖

Lightweight autonomous agent framework powered by MiMo LLM.

## Features

- **MiMo LLM Integration** — OpenAI-compatible API for reasoning and planning
- **Tool System** — Register custom tools for the agent to use
- **Conversation Memory** — SQLite-backed persistent memory across sessions
- **Multi-Step Reasoning** — Autonomous planning and execution loops
- **Extensible Architecture** — Easy to add new tools and capabilities
- **CLI Interface** — Run tasks from the command line

## Installation

```bash
pip install -e .
# or
pip install -r requirements.txt
```

## Quick Start

```bash
# Run a task
python -m agent --task "Research the latest developments in AI" --tools web_search,calculator

# Interactive mode
python -m agent --interactive

# With custom memory database
python -m agent --task "Analyze X" --db my_memory.db
```

## Writing Custom Tools

```python
from agent_framework.tools import Tool, ToolResult

class MyTool(Tool):
    name = "my_tool"
    description = "Does something useful"
    parameters = {
        "query": {"type": "string", "description": "What to search for"}
    }

    async def execute(self, **kwargs) -> ToolResult:
        query = kwargs["query"]
        result = do_something(query)
        return ToolResult(success=True, output=result)

# Register it
agent.register_tool(MyTool())
```

## Built-in Tools

| Tool | Description |
|------|-------------|
| `calculator` | Evaluate mathematical expressions |
| `web_search` | Search the web (simulated) |
| `code_runner` | Execute Python code snippets |
| `file_reader` | Read file contents |
| `datetime_tool` | Get current date/time info |

## Architecture

```
agent_framework/
├── __main__.py     # CLI entrypoint
├── agent.py        # Core agent with reasoning loop
├── llm.py          # MiMo LLM client wrapper
├── tools.py        # Tool base class and registry
├── memory.py       # SQLite-backed conversation memory
├── planner.py      # Multi-step task planner
└── builtin_tools/  # Built-in tool implementations
    ├── __init__.py
    ├── calculator.py
    ├── web_search.py
    ├── code_runner.py
    └── datetime_tool.py
```

## How It Works

1. **Task Reception** — User provides a task via CLI or API
2. **Planning** — MiMo analyzes the task and creates a step-by-step plan
3. **Tool Selection** — For each step, the agent selects and invokes the right tool
4. **Reasoning** — Results are fed back to MiMo for further analysis
5. **Iteration** — The loop continues until the task is complete
6. **Memory** — All interactions are stored for future reference

## License

MIT
