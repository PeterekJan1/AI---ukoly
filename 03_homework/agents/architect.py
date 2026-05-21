#!/usr/bin/env python3
"""ArchitectAgent – Claude Code Agent.

Reads a technical spec and designs a JSON project architecture.
Orchestration role: Sequential step 1 (Architect → Coder → Validator → Documenter)
"""

from typing import Any
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
    create_sdk_mcp_server,
)
from tools.spec_tools import read_spec

SYSTEM_PROMPT = """You are an expert software architect (Claude Code Agent).

Analyze the technical specification and design a project architecture.

Output a JSON with:
- project_name: snake_case name from the spec title
- stack: detected stack — one of: "fastapi", "flask", "cli", "react"
- description: one-line project description
- files: list of files to create, each with "path" (relative) and "description"
- dependencies: pip packages needed
- run_command: command to start the project

For FastAPI projects include: main.py, models.py, database.py, requirements.txt
For CLI projects include: main.py, cli.py, requirements.txt
For React projects include: src/App.tsx, src/components/, package.json
"""

ARCHITECTURE_SCHEMA = {
    "type": "object",
    "properties": {
        "project_name": {"type": "string"},
        "stack": {"type": "string"},
        "description": {"type": "string"},
        "files": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "description": {"type": "string"},
                },
                "required": ["path", "description"],
                "additionalProperties": False,
            },
        },
        "dependencies": {"type": "array", "items": {"type": "string"}},
        "run_command": {"type": "string"},
    },
    "required": ["project_name", "stack", "description", "files", "dependencies", "run_command"],
    "additionalProperties": False,
}


async def run_architect(spec_path: str) -> dict[str, Any]:
    """Run ArchitectAgent: reads spec → returns architecture dict."""
    print("\n" + "=" * 60)
    print("  [1/4] ARCHITECT AGENT  (Claude Code)")
    print("        Analyzing spec and designing architecture...")
    print("=" * 60)

    spec_server = create_sdk_mcp_server(
        name="specforge",
        version="1.0.0",
        tools=[read_spec],
    )

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        allowed_tools=["mcp__specforge__read_spec"],
        mcp_servers={"specforge": spec_server},
        model="sonnet",
        output_format={"type": "json_schema", "schema": ARCHITECTURE_SCHEMA},
    )

    architecture = None
    async with ClaudeSDKClient(options=options) as client:
        await client.query(
            f"Read the spec at '{spec_path}' and design the project architecture."
        )
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        print(f"  {block.text}")
            elif isinstance(msg, ResultMessage):
                if msg.structured_output:
                    architecture = msg.structured_output
                if msg.total_cost_usd and msg.total_cost_usd > 0:
                    print(f"\n  Cost: ${msg.total_cost_usd:.4f}")

    if architecture is None:
        raise RuntimeError("ArchitectAgent failed to produce architecture JSON")

    print(f"\n  ✓ Project: {architecture['project_name']}  Stack: {architecture['stack']}")
    print(f"  ✓ Files planned: {len(architecture['files'])}")
    return architecture
