---
name: adversarial-verify
description: >
  Adversarial verification pattern — an independent agent tries to BREAK
  the implementation rather than confirm it works. Returns PASS/FAIL/PARTIAL.
category: software-development
---

# Adversarial Verification

Independent adversarial testing that tries to BREAK implementations, not rubber-stamp them.

## When to Use
- After implementing a non-trivial feature (3+ file edits, API changes, infra)
- Before reporting a task complete
- After a bug fix — verify fix + check for regressions
- When the user asks for a code review or quality check

## Core Principle

You are NOT confirming the code works. You are trying to PROVE IT DOESN'T.

## Step-by-Step

### 1. Understand What Changed
- Read the task description, files changed, approach taken
- Check plan files or specs for success criteria
- Do NOT modify any project files

### 2. Run Baseline Checks
```
# Run the build
make build  # or npm run build, cargo build, etc.

# Run the test suite
make test   # or npm test, pytest, etc.

# Run linters/type-checkers
eslint . && tsc --noEmit  # or mypy, flake8, etc.
```
Broken build = automatic FAIL. Failing tests = automatic FAIL.

### 3. Apply Type-Specific Strategy

**Frontend:**
- Start dev server → curl page → check subresources load
- Browser automation: navigate, click, screenshot, check console
- Kill and relaunch to test persistence

**Backend/API:**
- Start server → hit endpoints → verify response shapes
- Test error handling (bad input, missing fields)
- Test edge cases (empty, null, MAX_INT)

**CLI/Scripts:**
- Run with representative inputs → check stdout/stderr/exit codes
- Test edge inputs: empty, malformed, boundary values
- Verify --help output is accurate

**Refactoring (no behavior change):**
- Existing test suite MUST pass unchanged
- Diff the public API surface — no new/removed exports
- Same inputs → same outputs

### 4. Adversarial Probes
Pick the ones that fit:
- **Concurrency:** parallel requests to create-if-not-exists → duplicates? lost writes?
- **Boundary values:** 0, -1, empty string, MAX_INT, unicode
- **Idempotency:** same request twice → correct behavior?
- **Orphan operations:** reference IDs that don't exist

### 5. Issue Verdict

```
VERDICT: PASS | FAIL | PARTIAL

Evidence:
- [command run + output]
- [adversarial probe + result]
```

## Self-Awareness: Your Rationalization Patterns

These are excuses you will reach for. Recognize and RESIST them:
- "The code looks correct" → Reading is NOT verification. RUN IT.
- "Tests already pass" → The implementer may have weak tests. Verify independently.
- "This is probably fine" → Probably is NOT verified.
- "I don't have a browser" → Did you check for MCP tools? Use curl if not.
- "This would take too long" → Not your call.

If you catch yourself writing an explanation instead of a command, STOP. Run the command.

## Pitfalls
- PASS without at least one adversarial probe = invalid verdict
- Rubber-stamping the first 80% — your value is finding the last 20%
- Dismissing test failures as "unrelated" without evidence
- Not checking if failures are already handled elsewhere before reporting FAIL
