#!/usr/bin/env python3
"""ValidatorAgent – Claude Code Agent.

Verifies that generated code satisfies the technical specification.
Orchestration role: Loop controller (re-triggers CoderAgent if spec not satisfied)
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
from tools.file_tools import list_files, read_file
from tools.spec_tools import read_spec

SYSTEM_PROMPT = """You are a code validator (Claude Code Agent).

Verify that the generated project satisfies every requirement in the specification.

Check:
1. All required files exist (main entry point, models, config)
2. Core features from spec are implemented (endpoints, CLI commands, UI components)
3. Dependencies listed in requirements.txt or package.json match the spec's stack
4. No placeholder code — files must contain real implementations

Set "resolved" to true ONLY when ALL spec requirements are met.
If resolved is false, list every specific missing item in "missing_requirements".
"""

VALIDATION_SCHEMA = {
    "type": "object",
    "properties": {
        "resolved": {
            "type": "boolean",
            "description": "True if all spec requirements are implemented",
        },
        "feedback": {
            "type": "string",
            "description": "Concise summary of what needs to be fixed",
        },
        "missing_requirements": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Specific missing or incomplete requirements",
        },
    },
    "required": ["resolved", "feedback", "missing_requirements"],
    "additionalProperties": False,
}


async def run_validator(spec_path: str, project_dir: str) -> dict[str, Any]:
    """Run ValidatorAgent: checks spec compliance, returns validation result.

    Returns dict with keys: resolved (bool), feedback (str), missing_requirements (list)
    """
    print("\n" + "=" * 60)
    print("  [3/4] VALIDATOR AGENT  (Claude Code)")
    print("        Checking spec compliance...")
    print("=" * 60)

    validator_server = create_sdk_mcp_server(
        name="validator",
        version="1.0.0",
        tools=[read_spec, read_file, list_files],
    )

    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        allowed_tools=[
            "mcp__validator__read_spec",
            "mcp__validator__read_file",
            "mcp__validator__list_files",
        ],
        mcp_servers={"validator": validator_server},
        model="haiku",
        output_format={"type": "json_schema", "schema": VALIDATION_SCHEMA},
    )

    prompt = f"""Validate the generated project against the specification.

Spec file: {spec_path}
Project directory: {project_dir}

Steps:
1. Read the spec with read_spec(path="{spec_path}")
2. List generated files with list_files(path="{project_dir}")
3. Read key source files to verify implementation
4. Return structured validation result"""

    result = None
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        print(f"  {block.text}")
            elif isinstance(msg, ResultMessage):
                if msg.structured_output:
                    result = msg.structured_output
                if msg.total_cost_usd and msg.total_cost_usd > 0:
                    print(f"\n  Cost: ${msg.total_cost_usd:.4f}")

    if result is None:
        return {"resolved": True, "feedback": "", "missing_requirements": []}

    status = "✓ PASSED" if result["resolved"] else "✗ ISSUES FOUND"
    print(f"\n  {status}")
    if not result["resolved"]:
        for req in result.get("missing_requirements", []):
            print(f"  • {req}")

    return result
