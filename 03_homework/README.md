# SpecForge – AI Tech Spec → Code Generator

Multi-agent system built with **Claude Agent SDK** that transforms a Markdown technical specification into a fully working code project — automatically.

Write a spec, run one command, get a complete project with source code, dependencies, and documentation.

---

## How It Works

```
specs/todo_api.md  ──►  SpecForge  ──►  output/todo_api/
                                          ├── main.py
                                          ├── models.py
                                          ├── database.py
                                          ├── requirements.txt
                                          └── README.md
```

Four specialized Claude Code agents collaborate in a sequential chain. Each agent builds on the output of the previous one. If the generated code doesn't satisfy the spec, the Validator agent sends feedback back to the Coder and the loop repeats (max 3×).

---

## Orchestration Patterns

| Pattern | Implementation |
|---------|---------------|
| **Sequential** | Architect → Coder → Validator → Documenter run one after another |
| **Collaboration** | Every agent receives the previous agent's output as context |
| **Conditional** | CoderAgent detects the stack (FastAPI / Flask / CLI / React) and adapts the generated code accordingly |
| **Loop** | ValidatorAgent checks spec compliance and re-triggers CoderAgent with feedback until all requirements are met (max 3 iterations) |

---

## Agent Architecture

```
main.py
  └─► SpecForgeWorkflow
        │
        ├─[1] ArchitectAgent    (Claude Sonnet)
        │      Reads spec → outputs architecture JSON
        │      Tools: read_spec
        │      Output: project_name, stack, file list, dependencies
        │
        ├─[2] CoderAgent        (Claude Sonnet)
        │      Generates all code files based on architecture
        │      Tools: write_file
        │      CONDITIONAL: adapts to detected stack
        │        fastapi  → FastAPI + SQLite + Pydantic
        │        flask    → Flask + SQLite
        │        cli      → argparse / Click
        │        react    → React + TypeScript + Vite
        │
        ├─[3] ValidatorAgent    (Claude Haiku)
        │      Checks if generated code satisfies the spec
        │      Tools: read_spec, read_file, list_files
        │      LOOP: resolved=false → feedback → CoderAgent (max 3×)
        │
        └─[4] DocumenterAgent   (Claude Sonnet)
               Reads generated code → writes README.md
               Tools: read_spec, read_file, write_file, list_files
```

Each agent runs in its own isolated `ClaudeSDKClient` session. Structured JSON output (`output_format`) is used for agents that need to pass structured data to the next agent (Architect, Validator).

---

## Agents

| Agent | Role | Model | Pattern |
|-------|------|-------|---------|
| **ArchitectAgent** | Analyzes spec, designs file architecture | Claude Sonnet | Sequential |
| **CoderAgent** | Generates complete, runnable code | Claude Sonnet | Sequential + Conditional |
| **ValidatorAgent** | Verifies spec compliance | Claude Haiku | Loop controller |
| **DocumenterAgent** | Writes project README | Claude Sonnet | Sequential |

---

## Setup

**Requirements:** Python 3.10+, [uv](https://docs.astral.sh/uv/)

```bash
# Clone and enter the project
cd 9_Practical_Coding_Agents

# Create virtual environment and install dependencies
uv venv && source .venv/bin/activate
uv sync

# Set your Anthropic API key
export ANTHROPIC_API_KEY=sk-ant-...
```

---

## Usage

```bash
# Run with the included example spec
python main.py --spec specs/todo_api.md --output output/

# Run with your own spec
python main.py --spec path/to/my_spec.md --output output/
```

### Console Output

```
============================================================
  SpecForge – AI Tech Spec → Code Generator
============================================================

============================================================
  [1/4] ARCHITECT AGENT  (Claude Code)
        Analyzing spec and designing architecture...
============================================================
  ✓ Project: todo_api  Stack: fastapi
  ✓ Files planned: 4

============================================================
  [2/4] CODER AGENT  (Claude Code)
        Generating code for: todo_api...
============================================================
  → Writing: models.py
  → Writing: database.py
  → Writing: main.py
  → Writing: requirements.txt
  ✓ Code written to: output/todo_api

============================================================
  [3/4] VALIDATOR AGENT  (Claude Code)
        Checking spec compliance...
============================================================
  ✗ ISSUES FOUND
  • GET /tasks missing optional done query parameter
  • TaskCreate missing title max_length validation

  ↻ Spec not satisfied — re-running Coder (iteration 2/3)...

============================================================
  [2/4] CODER AGENT  (Claude Code) (with validator feedback)
        Generating code for: todo_api...
============================================================
  → Writing: models.py
  → Writing: database.py
  → Writing: main.py
  → Writing: requirements.txt

============================================================
  [3/4] VALIDATOR AGENT  (Claude Code)
============================================================
  ✓ PASSED

============================================================
  [4/4] DOCUMENTER AGENT  (Claude Code)
        Writing README.md...
============================================================
  ✓ README.md written

============================================================
  ✓ SpecForge complete!
  ✓ Project at: output/todo_api
============================================================
```

---

## Writing a Spec

Create a `.md` file with these sections:

```markdown
# Project Name

Short description.

## Stack
- Language (Python, TypeScript…)
- Framework (FastAPI, Flask, React…)
- Database (SQLite, PostgreSQL…)

## Features
- Feature 1
- Feature 2

## API Endpoints  (if applicable)
| Method | Path       | Description  |
|--------|------------|--------------|
| GET    | /items     | List items   |
| POST   | /items     | Create item  |

## Data Model
- field_name: type (constraints)
```

See [`specs/todo_api.md`](specs/todo_api.md) for a complete example.

---

## Project Structure

```
9_Practical_Coding_Agents/
├── main.py                  ← CLI entry point (--spec, --output)
├── pyproject.toml           ← Dependencies (claude-agent-sdk, anyio)
├── agents/
│   ├── architect.py         ← ArchitectAgent — reads spec → JSON architecture
│   ├── coder.py             ← CoderAgent — generates all source files
│   ├── validator.py         ← ValidatorAgent — checks spec compliance
│   └── documenter.py        ← DocumenterAgent — writes README.md
├── workflows/
│   └── collaboration.py     ← SpecForgeWorkflow — orchestrates all agents
├── tools/
│   ├── file_tools.py        ← write_file, read_file, list_files (MCP tools)
│   └── spec_tools.py        ← read_spec (MCP tool)
└── specs/
    └── todo_api.md          ← Example: FastAPI TODO API
```

---

## Tech Stack

- **[Claude Agent SDK](https://github.com/anthropics/claude-code)** — multi-agent orchestration
- **[anyio](https://anyio.readthedocs.io/)** — async runtime
- **[uv](https://docs.astral.sh/uv/)** — Python package manager
