from typing import Any
from pathlib import Path
from claude_agent_sdk import tool


@tool(
    "write_file",
    "Write content to a file, creating parent directories if needed",
    {"path": str, "content": str},
)
async def write_file(args: dict[str, Any]) -> dict[str, Any]:
    try:
        path = Path(args["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(args["content"], encoding="utf-8")
        return {"content": [{"type": "text", "text": f"Written: {path}"}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error writing file: {e}"}]}


@tool(
    "read_file",
    "Read the full contents of a file from disk",
    {"path": str},
)
async def read_file(args: dict[str, Any]) -> dict[str, Any]:
    try:
        content = Path(args["path"]).read_text(encoding="utf-8")
        return {"content": [{"type": "text", "text": content}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error reading file: {e}"}]}


@tool(
    "list_files",
    "List all files in a directory recursively",
    {"path": str},
)
async def list_files(args: dict[str, Any]) -> dict[str, Any]:
    try:
        base = Path(args["path"])
        if not base.exists():
            return {"content": [{"type": "text", "text": "Directory does not exist or is empty"}]}
        files = sorted(str(f.relative_to(base)) for f in base.rglob("*") if f.is_file())
        text = "\n".join(files) if files else "No files found"
        return {"content": [{"type": "text", "text": text}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error listing files: {e}"}]}
