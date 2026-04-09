---
name: session-memory
description: >
  Auto-extract structured session state into a running markdown file.
  Dual-threshold triggered (token count + tool calls).
category: software-development
---

# Session Memory

Maintains a structured markdown file capturing the current session's state, running as a background task.

## When to Use
- Long-running sessions (10+ turns) where context gets compressed
- Complex tasks where you need to track decisions, errors, and progress
- Multi-session work where you need to resume context
- User asks "what have we been doing?" or "where are we?"

## File Structure

```
~/.hermes/sessions/
└── session-memory/
    └── <session-id>.md
```

## Template (9 Sections)

```markdown
# Session: {title}

## Current State
Brief 1-2 sentence summary of where things stand right now.

## Task Specification
What the user asked for. Key requirements and constraints.

## Files and Functions
Key files touched, functions created/modified, important line numbers.

## Workflow
Steps taken so far. Ordered list of major actions.

## Errors and Corrections
Bugs encountered and how they were fixed. Error messages preserved.

## Codebase Documentation
New patterns discovered, architecture notes, API shapes.

## Learnings
Non-obvious discoveries about the codebase, tools, or approach.

## Key Results
Completed milestones. What's working.

## Worklog
Chronological log of actions with timestamps.
```

## Step-by-Step: Creating Session Memory

1. **At session start**, create the session memory file with the template
2. **Update trigger** — after every 5+ tool calls OR when hitting a natural break (no tool calls in last turn)
3. **Read current state** — re-read the file, then update sections that changed
4. **Condense** — each section capped at ~2000 tokens. Merge old entries when overflowing.

## Update Rules

- **Current State** — always overwrite with latest summary
- **Task Specification** — update if requirements changed mid-session
- **Files and Functions** — append new files, update line numbers if they shifted
- **Workflow** — append new steps
- **Errors and Corrections** — append new errors, keep old ones (they're learning)
- **Learnings** — append new discoveries
- **Key Results** — append completed items
- **Worklog** — append with timestamp

## Rules

- Keep total file under 10K tokens
- Each section under 2K tokens — if overflowing, condense oldest entries
- Use specific file paths and line numbers
- Preserve error messages verbatim
- Don't save trivial actions (single reads, simple searches)
- Do save: architectural decisions, error fixes, important findings, approach changes

## Pitfalls
- Updating too frequently (wastes tokens) — use the dual threshold
- Not condensing overflowing sections — file grows unbounded
- Vague descriptions ("updated the file") — be specific ("src/api/auth.ts:42 — added null check")
- Losing error context — always preserve error messages in Errors section
