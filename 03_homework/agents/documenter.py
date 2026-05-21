#!/usr/bin/env python3
"""DocumenterAgent – Claude Code Agent.

Reads the generated project and writes a comprehensive README.md.
Orchestration role: Sequential step 4 (final step after validation passes)
"""

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
)
from tools.file_tools import list_files, read_file, write_file
from tools.spec_tools import read_spec

SYSTEM_PROMPT = """You are a technical writer (Claude Code Agent).

Write a comprehensive README.md for a generated software project.

The README must include:
- Project title and one-line description
- Prerequisites and installation steps
- Usage examples with real commands
- API endpoints (if applicable) with example curl requests
- Project structure overview (file tree)
- Dependencies list

Read the spec and generated source files first to understand the project, then write README.md.
"""


async def run_documenter(spec_path: str, project_dir: str) -> None:
    """Run DocumenterAgent: reads generated code → writes README.md."""
    print("\n" + "=" * 60)
    print("  [4/4] DOCUMENTER AGENT  (Claude Code)")
    print("        Writing README.md...")
    print("=" * 60)

    doc_server = create_sdk_mcp_server(
        name="doctools",
        version="1.0.0",
        tools=[read_spec, read_file, write_file, list_files],
    )

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        allowed_tools=[
            "mcp__doctools__read_spec",
            "mcp__doctools__read_file",
            "mcp__doctools__write_file",
            "mcp__doctools__list_files",
        ],
        mcp_servers={"doctools": doc_server},
        model="sonnet",
    )

    prompt = f"""Write a README.md for this generated project.

Spec file: {spec_path}
Project directory: {project_dir}

Steps:
1. read_spec(path="{spec_path}") — understand what was requested
2. list_files(path="{project_dir}") — see all generated files
3. read_file each important source file to understand the implementation
4. write_file(path="{project_dir}/README.md", content="...") — write the README"""

    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        print(f"  {block.text}")
                    elif isinstance(block, ToolUseBlock):
                        print(f"  → {block.name}")
            elif isinstance(msg, ResultMessage):
                if msg.total_cost_usd and msg.total_cost_usd > 0:
                    print(f"\n  Cost: ${msg.total_cost_usd:.4f}")

    print(f"\n  ✓ README.md written to {project_dir}/README.md")
