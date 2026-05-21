#!/usr/bin/env python3
"""SpecForgeWorkflow – Multi-agent collaboration orchestrator.

Orchestration patterns demonstrated:
  Sequential   – Architect → Coder → Validator → Documenter (linear chain)
  Collaboration– Each agent builds on the previous agent's output
  Conditional  – CoderAgent adapts code generation to detected stack
  Loop         – ValidatorAgent re-triggers CoderAgent until spec is satisfied
"""

from pathlib import Path
from agents.architect import run_architect
from agents.coder import run_coder
from agents.documenter import run_documenter
from agents.validator import run_validator

MAX_CODER_ITERATIONS = 3


class SpecForgeWorkflow:
    """Orchestrates four agents to turn a tech spec into a working project.

    Agent chain:
        [1] ArchitectAgent (Claude Code)  — analyzes spec → architecture JSON
        [2] CoderAgent     (Claude Code)  — generates all code files
        [3] ValidatorAgent (Claude Code)  — checks spec compliance (loop)
        [4] DocumenterAgent(Claude Code)  — writes README.md
    """

    def __init__(self, spec_path: str, output_dir: str):
        self.spec_path = spec_path
        self.output_dir = output_dir

    async def run(self) -> str:
        # ── Sequential step 1: Architect analyzes spec ──────────────────────
        architecture = await run_architect(self.spec_path)

        project_dir = str(Path(self.output_dir) / architecture["project_name"])

        # ── Sequential step 2 + Loop: Coder generates, Validator checks ─────
        # Conditional: CoderAgent detects stack from architecture and adapts
        feedback: str | None = None

        for iteration in range(1, MAX_CODER_ITERATIONS + 1):
            await run_coder(architecture, self.output_dir, feedback)

            validation = await run_validator(self.spec_path, project_dir)

            if validation["resolved"]:
                print(f"\n  ✓ Validation passed (iteration {iteration}/{MAX_CODER_ITERATIONS})")
                break

            feedback = validation["feedback"]

            if iteration < MAX_CODER_ITERATIONS:
                print(
                    f"\n  ↻ Spec not satisfied — re-running Coder "
                    f"(iteration {iteration + 1}/{MAX_CODER_ITERATIONS})..."
                )
            else:
                print(f"\n  ⚠ Max iterations ({MAX_CODER_ITERATIONS}) reached — continuing.")

        # ── Sequential step 3: Documenter writes README ─────────────────────
        await run_documenter(self.spec_path, project_dir)

        print(f"\n{'=' * 60}")
        print("  ✓ SpecForge complete!")
        print(f"  ✓ Project at: {project_dir}")
        print(f"{'=' * 60}\n")

        return project_dir
