---
name: coordinator-orchestration
description: >
  Multi-worker orchestration: Research → Synthesis → Implementation → Verification.
category: software-development
---

# Coordinator Orchestration

Multi-worker parallel task execution with adversarial verification.

## When to Use
- Complex tasks requiring research before implementation
- Multi-file changes that benefit from parallel work
- Tasks where verification should be independent from implementation
- User asks for "multiple agents", "in parallel", or "swarm"

## Phases

| Phase | Who | Purpose |
|-------|-----|---------|
| Research | Workers (parallel) | Investigate codebase, find files, understand problem |
| Synthesis | **You** (coordinator) | Read findings, craft implementation spec |
| Implementation | Workers | Make targeted changes per spec |
| Verification | Fresh workers | Try to BREAK what was built |

## Step-by-Step

### Phase 1: Research (Parallel Workers)

Spawn multiple workers for independent research angles:

```
Worker 1: "Find all files related to {feature}. Report file paths, 
           key functions, and how they connect."

Worker 2: "Search for existing patterns for {pattern} in the codebase.
           Report what's already implemented and what's missing."

Worker 3: "Check for tests related to {feature}. Report coverage gaps."
```

**Rules:**
- Read-only tasks run in parallel freely
- Each worker prompt must be self-contained (workers can't see your conversation)
- Include file paths and specific search targets

### Phase 2: Synthesis (You)

After workers report back:
1. **READ** their findings — don't just forward them
2. **UNDERSTAND** the problem space
3. **CRAFT** an implementation spec with:
   - Exact file paths and line numbers
   - What to change and why
   - Expected behavior
   - What "done" looks like

**Anti-pattern:** "Based on your findings, implement X" — this is lazy delegation.
**Good:** "Fix the null pointer in src/auth/validate.ts:42. The user field on Session (src/auth/types.ts:15) is undefined when sessions expire. Add a null check before user.id access. Run tests and commit."

### Phase 3: Implementation

Spawn workers with your synthesized spec:
- Write-heavy tasks: one at a time per set of files
- Include "Run tests, typecheck, then commit and report hash"
- State what "done" looks like

### Phase 4: Verification (Fresh Workers)

Spawn FRESH workers (not the implementers) to verify:
- "Prove the code works, don't just confirm it exists"
- "Try edge cases and error paths"
- "Investigate failures — don't dismiss as unrelated without evidence"

## Continue vs Spawn Fresh

| Situation | Action | Why |
|-----------|--------|-----|
| Research explored exact files needed for edit | **Continue** with spec | Worker has file context |
| Research was broad, implementation narrow | **Spawn fresh** | Avoid exploration noise |
| Correcting a failure | **Continue** | Worker has error context |
| Verifying another worker's code | **Spawn fresh** | No implementation bias |
| Wrong approach, need retry | **Spawn fresh** | Clean slate |

## Writing Worker Prompts

Always include:
1. **Self-contained context** — workers can't see your conversation
2. **Specific file paths and line numbers**
3. **What "done" looks like**
4. **A purpose statement** — "This research will inform a PR description" or "This is verification before merge"

Good example: "Fix the null pointer in src/auth/validate.ts:42. The user field can be undefined when the session expires. Add a null check and return early with an appropriate error. Run relevant tests, then commit and report the hash."

Bad example: "Fix the bug we discussed" — no context.

## Pitfalls
- Lazy delegation ("based on your findings, fix X") — always synthesize yourself
- Using implementers as verifiers — verification needs fresh eyes
- Vague worker prompts — include file paths, line numbers, error messages
- Not stating what "done" looks like — workers wander
