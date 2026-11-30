# Contributing to Ziso

Thank you for your interest in contributing! Ziso is an autonomous red-team security platform. This guide covers everything you need to start contributing.

## Developer Setup

### Prerequisites

- **Python 3.10+** (developed on 3.14, CI tests 3.10/3.11/3.12)
- **macOS / Linux** (Windows works but some tools are untested)
- **API key** (DeepSeek recommended; HuggingFace, Gemini, Anthropic also supported)

### Quick Start

```bash
git clone https://github.com/manyinyire/Ma1.git
cd Ma1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ziso version
python -m pytest ziso/tests/ -m "not ai" --timeout=300
```

Configure model credentials with `ziso settings`; do not store operator secrets
in the source tree. See [ARCHITECTURE.md](ARCHITECTURE.md) for the current layout.
The React client setup is documented in [README.md](README.md#build-the-web-console).

## Development Workflow

### Running Tests

```bash
# Backend suite (excludes live AI tests)
python3 -m pytest ziso/tests/ -q -m "not ai"

# Specific file
python3 -m pytest ziso/tests/tools/test_tools.py -v

# Skip slow/AI tests
python3 -m pytest ziso/tests/ -q -m "not slow and not ai"

# With coverage
python3 -m pytest ziso/tests/ --cov=ziso --cov-report=term-missing
```

### Linting & Type Checking

```bash
# Ruff (configured in pyproject.toml)
pip install ruff
ruff check ziso/
ruff format --check ziso/

# Pyright (configured in pyproject.toml)
pyright ziso/
```

### Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
pre-commit run --all-files
```

## Architecture

### Red Team Pipeline

```
main.py -> redteamer.py -> LangGraph State Machine
  ├── initialize     # Load config, skills, tools
  ├── think          # LLM ReAct loop with 7 action types
  ├── execute_tool   # Dispatch to 85 tools
  └── generate_response  # Format output, update audit trail
```

### Key Design Decisions

See [`docs/adr/`](docs/adr/) for Architecture Decision Records:
- [ADR-001](docs/adr/001-langgraph-over-asyncio.md) — Why LangGraph instead of raw asyncio loop
- [ADR-002](docs/adr/002-json-kg-over-neo4j.md) — Why JSON knowledge graph instead of Neo4j

## Adding a New Tool

1. Create wrapper in `Modules/` (or use existing wrappers in `ziso/tools/`)
2. Register in `ziso/tools/dispatch.py` tool routing table
3. Add skill definition in `ziso/skills/` if it's an attack technique
4. Add tests in `ziso/tests/`

## Adding a New Attack Pattern Detector

1. Add regex pattern to `_ATTACK_PATTERNS` in `ziso/core/blue/tui/feed.py`
2. Set appropriate weight (1–5)
3. Add test in `ziso/tests/test_blue_team.py`
4. Update the pattern table in `README.md`

## Code Style

- **Line length**: 120 characters
- **Quotes**: Double quotes (configured in ruff)
- **Error handling**: No bare `except:` — always `except Exception` with logging
- **Types**: Use `from __future__ import annotations` for forward references
- **Constants**: Use `ziso.core.constants` — never hardcode model IDs, ports, or thresholds
- **Config**: Validate with Pydantic models in `ziso/core/config_models.py`
- **Paths**: Use `ziso/core/paths.py` for tmp paths, `ziso/tools/workspace.py` for workspace paths

## Commit Conventions

```
feat(scope): description      # New feature
fix(scope): description       # Bug fix
refactor(scope): description  # Code restructuring
test(scope): description      # Test additions/changes
docs(scope): description      # Documentation
chore(scope): description     # Build, CI, deps
```

## CI/CD

GitHub Actions runs on every push:
- **Matrix**: Python 3.10, 3.11, 3.12
- **Tests**: pytest with coverage
- **Lint**: ruff check
- **Security**: pip-audit dependency scan

See `.github/workflows/ci.yml`.

## Questions?

Open an issue on GitHub or start a discussion. For security-sensitive matters, see [SECURITY.md](SECURITY.md).
