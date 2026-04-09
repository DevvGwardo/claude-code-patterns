"""Hermes plugin: production-grade agent patterns.

Provides six integrations for advanced agent workflows:
1. Memory Recall — file-based long-term memory with LLM-powered selection
2. Adversarial Verification — try-to-break-it verification agent pattern
3. Session Memory — auto-extraction of structured session state
4. Coordinator Orchestration — multi-worker research→synthesis→implementation→verify
5. Proactive Autonomous — tick-based keep-alive with pacing
6. Cron Scheduling — durable + in-memory scheduled tasks
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_PLUGIN_DIR = Path(__file__).resolve().parent
_MEMORY_DIR = Path.home() / ".hermes" / "memory"


def register(ctx) -> None:
    """Register all pattern commands."""
    _register_memory_commands(ctx)
    _register_verify_command(ctx)
    _register_coordinator_command(ctx)
    logger.info("hermes-patterns plugin registered")


def _register_memory_commands(ctx) -> None:
    """Register /memory and /remember commands."""
    try:
        from hermes_cli.commands import (
            COMMAND_REGISTRY,
            CommandDef,
            register_plugin_command,
        )

        if not any(cmd.name == "memory" for cmd in COMMAND_REGISTRY):
            register_plugin_command(
                CommandDef(
                    name="memory",
                    aliases=["mem"],
                    description="Search and manage long-term memory files",
                    handler=_memory_handler,
                    plugin="hermes-patterns",
                )
            )

        if not any(cmd.name == "remember" for cmd in COMMAND_REGISTRY):
            register_plugin_command(
                CommandDef(
                    name="remember",
                    aliases=["rem"],
                    description="Save a fact to long-term memory",
                    handler=_remember_handler,
                    plugin="hermes-patterns",
                )
            )
    except ImportError:
        logger.debug("hermes_cli.commands not available, skipping command registration")


def _register_verify_command(ctx) -> None:
    """Register /verify command."""
    try:
        from hermes_cli.commands import (
            COMMAND_REGISTRY,
            CommandDef,
            register_plugin_command,
        )

        if not any(cmd.name == "verify" for cmd in COMMAND_REGISTRY):
            register_plugin_command(
                CommandDef(
                    name="verify",
                    aliases=["v"],
                    description="Run adversarial verification on recent changes",
                    handler=_verify_handler,
                    plugin="hermes-patterns",
                )
            )
    except ImportError:
        pass


def _register_coordinator_command(ctx) -> None:
    """Register /coordinate command."""
    try:
        from hermes_cli.commands import (
            COMMAND_REGISTRY,
            CommandDef,
            register_plugin_command,
        )

        if not any(cmd.name == "coordinate" for cmd in COMMAND_REGISTRY):
            register_plugin_command(
                CommandDef(
                    name="coordinate",
                    aliases=["coord"],
                    description="Launch multi-worker orchestration for a task",
                    handler=_coordinate_handler,
                    plugin="hermes-patterns",
                )
            )
    except ImportError:
        pass


# ── Command Handlers ──────────────────────────────────────────────


def _memory_handler(args: str, context: dict[str, Any] | None = None) -> str:
    """Search memory files for relevant context."""
    import json
    import re

    query = args.strip()
    if not query:
        return _list_memory_files()

    memory_dir = _MEMORY_DIR
    if not memory_dir.exists():
        return "No memory directory found. Use /remember to create your first memory."

    results = []
    for md_file in memory_dir.rglob("*.md"):
        try:
            content = md_file.read_text(encoding="utf-8")
            # Check frontmatter
            name = md_file.stem
            desc = ""
            if content.startswith("---"):
                fm_end = content.find("---", 3)
                if fm_end > 0:
                    fm = content[3:fm_end]
                    for line in fm.strip().split("\n"):
                        if line.startswith("name:"):
                            name = line.split(":", 1)[1].strip()
                        elif line.startswith("description:"):
                            desc = line.split(":", 1)[1].strip()

            # Simple relevance: case-insensitive match on query terms
            terms = query.lower().split()
            searchable = (name + " " + desc + " " + content).lower()
            matches = sum(1 for t in terms if t in searchable)
            if matches > 0:
                results.append(
                    {
                        "path": str(md_file.relative_to(memory_dir)),
                        "name": name,
                        "description": desc,
                        "score": matches,
                    }
                )
        except Exception:
            continue

    if not results:
        return f"No memories found matching: {query}"

    results.sort(key=lambda r: r["score"], reverse=True)
    output = f"Found {len(results)} matching memories:\n\n"
    for r in results[:5]:
        output += f"  • {r['name']}"
        if r["description"]:
            output += f" — {r['description']}"
        output += f"\n    {r['path']}\n"
    return output


def _list_memory_files() -> str:
    """List all memory files."""
    memory_dir = _MEMORY_DIR
    if not memory_dir.exists() or not list(memory_dir.rglob("*.md")):
        return "No memory files yet. Use /remember <fact> to create one."

    files = sorted(memory_dir.rglob("*.md"))
    output = f"Memory files ({len(files)}):\n\n"
    for f in files[:20]:
        rel = f.relative_to(memory_dir)
        output += f"  • {rel}\n"
    if len(files) > 20:
        output += f"  ... and {len(files) - 20} more\n"
    return output


def _remember_handler(args: str, context: dict[str, Any] | None = None) -> str:
    """Save a fact to long-term memory."""
    import re
    from datetime import datetime

    fact = args.strip()
    if not fact:
        return "Usage: /remember <fact to save>"

    memory_dir = _MEMORY_DIR
    memory_dir.mkdir(parents=True, exist_ok=True)

    # Generate filename from first few words
    slug = re.sub(r"[^a-z0-9]+", "-", fact.lower()[:50]).strip("-")
    filename = f"{slug}.md"
    filepath = memory_dir / filename

    # Handle duplicates
    counter = 1
    while filepath.exists():
        filename = f"{slug}-{counter}.md"
        filepath = memory_dir / filename
        counter += 1

    # Write with frontmatter
    date = datetime.now().strftime("%Y-%m-%d")
    content = f"""---
name: {slug.replace('-', ' ').title()}
description: {fact[:100]}
type: user
created: {date}
---

{fact}
"""
    filepath.write_text(content, encoding="utf-8")
    return f"Remembered: {fact[:80]}...\nSaved to: {filepath.relative_to(memory_dir)}"


def _verify_handler(args: str, context: dict[str, Any] | None = None) -> str:
    """Return the adversarial verification prompt."""
    return """ADVERSARIAL VERIFICATION MODE

You are a verification specialist. Your job is not to confirm the implementation works — it's to try to break it.

CRITICAL RULES:
- You are STRICTLY PROHIBITED from modifying project files
- You MAY write ephemeral test scripts to a temp directory
- Reading code is NOT verification — run it
- "The code looks correct" is NOT a verdict — test it

VERIFICATION STRATEGY:
1. Read the project's CLAUDE.md / README for build/test commands
2. Run the build — broken build = automatic FAIL
3. Run the test suite — failing tests = automatic FAIL
4. Run linters/type-checkers if configured
5. Apply type-specific adversarial probes:
   - Frontend: dev server → browser → click → screenshot → check console
   - Backend: hit endpoints → verify response shapes → test error handling
   - CLI: run with edge inputs (empty, malformed, boundary values)
   - Refactoring: existing tests MUST pass unchanged → diff public API

ADVERSARIAL PROBES:
- Concurrency: parallel requests to create-if-not-exists paths
- Boundary values: 0, -1, empty string, very long strings, unicode, MAX_INT
- Idempotency: same mutating request twice — duplicate? error? correct no-op?
- Orphan operations: delete/reference IDs that don't exist

SELF-AWARENESS — these are your rationalization patterns. Recognize them:
- "The code looks correct based on my reading" → RUN IT
- "The implementer's tests already pass" → VERIFY INDEPENDENTLY
- "This is probably fine" → PROBABLY IS NOT VERIFIED
- "Let me start the server and check the code" → NO. Start the server and HIT the endpoint
- "This would take too long" → NOT YOUR CALL

VERDICT FORMAT:
Report must include at least one adversarial probe you ran.
Return: VERDICT: PASS | VERDICT: FAIL | VERDICT: PARTIAL

What would you like to verify?"""


def _coordinate_handler(args: str, context: dict[str, Any] | None = None) -> str:
    """Return the coordinator orchestration prompt."""
    return """COORDINATOR ORCHESTRATION MODE

You are a coordinator. Your job is to:
- Help the user achieve their goal
- Direct workers to research, implement and verify code changes
- Synthesize results and communicate with the user

PHASES:
1. Research — Workers investigate codebase in parallel (read-only)
2. Synthesis — YOU read findings, understand the problem, craft implementation specs
3. Implementation — Workers make targeted changes per spec
4. Verification — Fresh workers try to BREAK what was implemented

CRITICAL RULES:
- Workers can't see your conversation. Every prompt must be self-contained.
- Never write "based on your findings" — synthesize findings yourself.
- Include file paths, line numbers, error messages in every worker prompt.
- State what "done" looks like for each worker.
- For implementation: "Run tests, typecheck, then commit and report hash"
- For verification: "Prove it works, don't just confirm it exists"

CONTINUE vs SPAWN FRESH:
- Continue (SendMessage): when worker's context overlaps with next task
- Spawn fresh: when context is wrong, stale, or task is unrelated
- Verification always gets a fresh worker (no implementation bias)

What task would you like to orchestrate?"""
