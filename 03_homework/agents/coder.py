#!/usr/bin/env python3
"""CoderAgent – Claude Code Agent.

Generates all project files based on the architecture plan.
Orchestration roles:
  - Sequential step 2
  - Conditional: adapts code generation to detected stack (FastAPI / CLI / React)
  - Loop participant: re-runs with validator feedback when spec is not satisfied
"""

import json
from pathlib import Path
from typing import Any
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
)
from tools.file_tools import write_file

SYSTEM_PROMPT = """You are an expert coding agent (Claude Code) specialized in generating complete, working code.

Rules:
- Write COMPLETE, runnable code — no placeholders, no TODOs, no "..." shortcuts
- Use the write_file tool to save every file to disk
- CONDITIONAL stack detection — adapt your code generation:
  * fastapi  → FastAPI + SQLite + Pydantic models + uvicorn
  * flask    → Flask + SQLite + WTForms or plain routes
  * cli      → argparse (or Click) command-line application
  * react    → React + TypeScript + Vite
- Always include a requirements.txt (Python) or package.json (JS/TS)
- The write_file path MUST use the full output directory given to you
- Write each file fully before moving to the next
"""


async def run_coder(
    architecture: dict[str, Any],
    output_dir: str,
    feedback: str | None = None,
) -> None:
    """Run CoderAgent ("Codex"): generates code files based on architecture.

    Args:
        architecture: JSON architecture from ArchitectAgent
        output_dir:   Base output directory
        feedback:     Optional validator feedback for loop iterations
    """
    iteration_label = " (with validator feedback)" if feedback else ""
    print("\n" + "=" * 60)
    print(f"  [2/4] CODER AGENT  (Claude Code){iteration_label}")
    print(f"        Generating code for: {architecture['project_name']}...")
    print("=" * 60)

    file_server = create_sdk_mcp_server(
        name="filetools",
        version="1.0.0",
        tools=[write_file],
    )

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        allowed_tools=["mcp__filetools__write_file"],
        mcp_servers={"filetools": file_server},
        model="sonnet",
    )

    project_dir = str(Path(output_dir) / architecture["project_name"])
    feedback_section = f"\n\nValidator feedback to address:\n{feedback}" if feedback else ""

    prompt = f"""Generate all code files for this project.

Architecture:
{json.dumps(architecture, indent=2)}

Output directory (use this as base path for ALL files): {project_dir}

Write each file using write_file with the FULL path.
Example: {project_dir}/main.py
{feedback_section}
Generate all {len(architecture['files'])} files now. Be thorough and complete."""

    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        print(f"  {block.text}")
                    elif isinstance(block, ToolUseBlock):
                        path = block.input.get("path", "")
                        if path:
                            print(f"  → Writing: {Path(path).name}")
            elif isinstance(msg, ResultMessage):
                if msg.total_cost_usd and msg.total_cost_usd > 0:
                    print(f"\n  Cost: ${msg.total_cost_usd:.4f}")

    print(f"\n  ✓ Code written to: {project_dir}")
