from typing import Any
from pathlib import Path
from claude_agent_sdk import tool


@tool(
    "read_spec",
    "Read a technical specification Markdown file and return its full contents",
    {"path": str},
)
async def read_spec(args: dict[str, Any]) -> dict[str, Any]:
    try:
        content = Path(args["path"]).read_text(encoding="utf-8")
        return {"content": [{"type": "text", "text": content}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error reading spec: {e}"}]}
