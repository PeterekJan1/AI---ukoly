#!/usr/bin/env python3
"""SpecForge – AI Tech Spec → Code Generator.

Transforms a Markdown technical specification into a working code project
using a multi-agent collaboration workflow.

Usage:
    python main.py --spec specs/todo_api.md --output output/
"""

import argparse
from pathlib import Path

import anyio

from workflows.collaboration import SpecForgeWorkflow


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="SpecForge: Generate a project from a Markdown tech spec"
    )
    parser.add_argument("--spec", required=True, help="Path to the Markdown spec file")
    parser.add_argument(
        "--output", default="output", help="Output base directory (default: output/)"
    )
    return parser.parse_args()


async def main() -> None:
    args = parse_args()
    spec_path = Path(args.spec).resolve()
    output_dir = Path(args.output).resolve()

    if not spec_path.exists():
        print(f"Error: Spec file not found: {spec_path}")
        return

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'=' * 60}")
    print("  SpecForge – AI Tech Spec → Code Generator")
    print(f"{'=' * 60}")
    print(f"  Spec:   {spec_path.name}")
    print(f"  Output: {output_dir}")
    print(f"{'=' * 60}")

    workflow = SpecForgeWorkflow(spec_path=str(spec_path), output_dir=str(output_dir))
    await workflow.run()


if __name__ == "__main__":
    anyio.run(main)
