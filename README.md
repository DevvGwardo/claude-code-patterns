# hermes-patterns

> Six production-grade agent patterns — memory, verification, orchestration, and more — packaged as Hermes plugins and skills.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Hermes](https://img.shields.io/badge/Hermes-%E2%89%A50.7.0-purple.svg)](https://github.com/devgwardo/hermes-agent)
[![Patterns](https://img.shields.io/badge/Patterns-6-orange.svg)](#-patterns)
[![Skills](https://img.shields.io/badge/Skills-6-green.svg)](#-installation)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-yellow.svg)](https://modelcontextprotocol.io)

---

## 🧠 What Is This?

Six battle-tested agent architecture patterns — extracted from a production coding agent's internals and adapted for [Hermes](https://github.com/devgwardo/hermes-agent). Each solves a real problem: long-term memory, quality assurance, context management, parallel execution, autonomous operation, and task scheduling.

```mermaid
mindmap
  root((hermes-patterns))
    memory-recall
      YAML frontmatter
      MEMORY.md index
      LLM-powered recall
    adversarial-verify
      try to BREAK code
      self-aware rationalization
      PASS / FAIL / PARTIAL
    session-memory
      9-section template
      dual-threshold trigger
      background extraction
    coordinator-orchestration
      4-phase pipeline
      parallel workers
      fresh verification
    proactive-autonomous
      tick-based keep-alive
      Sleep pacing
      terminal focus
    cron-scheduler
      durable jobs
      one-shot + recurring
      multi-delivery targets
```

---

## 📦 Patterns

### 1. [memory-recall](skills/memory-recall/SKILL.md)

File-based long-term memory with YAML frontmatter, a `MEMORY.md` index, and semantic recall.

```mermaid
flowchart LR
    A[User Query] --> B{Read MEMORY.md}
    B --> C[Scan topic files]
    C --> D[Select top 5 relevant]
    D --> E[Inject into context]
    
    F[New Fact] --> G[Write topic file]
    G --> H[Update MEMORY.md index]
```

**Key features:**
- Typed taxonomy: `user`, `feedback`, `project`, `reference`
- Two-step save: topic file → index pointer
- `~/.hermes/memory/` directory
- Capped at 200 lines / 25KB

---

### 2. [adversarial-verify](skills/adversarial-verify/SKILL.md)

Independent adversarial testing agent that tries to **BREAK** implementations, not rubber-stamp them.

```mermaid
flowchart TD
    A[Implementation Complete] --> B[Read task + files changed]
    B --> C[Run build]
    C -->|FAIL| D[❌ VERDICT: FAIL]
    C -->|PASS| E[Run test suite]
    E -->|FAIL| D
    E -->|PASS| F[Run linters]
    F --> G[Type-specific probes]
    G --> H[Adversarial probes]
    H --> I{Found breakage?}
    I -->|Yes| D
    I -->|No| J[✅ VERDICT: PASS]
    
    style D fill:#ff6b6b,color:#fff
    style J fill:#51cf66,color:#fff
```

**Key features:**
- Self-aware of rationalization patterns ("The code looks correct" → RUN IT)
- Type-specific strategies: frontend, backend, CLI, refactoring, database
- Adversarial probes: concurrency, boundary, idempotency, orphan ops
- Requires evidence — no PASS without running at least one adversarial probe

---

### 3. [session-memory](skills/session-memory/SKILL.md)

Auto-extract structured session state into a running markdown file.

```mermaid
flowchart LR
    A[Turn Complete] --> B{Dual Threshold?}
    B -->|No| C[Continue]
    B -->|Yes| D[Read current file]
    D --> E[Update changed sections]
    E --> F[Condense overflow]
    
    subgraph template["9-Section Template"]
        T1[Current State]
        T2[Task Spec]
        T3[Files & Functions]
        T4[Workflow]
        T5[Errors & Corrections]
        T6[Codebase Docs]
        T7[Learnings]
        T8[Key Results]
        T9[Worklog]
    end
```

**Key features:**
- Dual-threshold trigger: token count + tool call count
- 9 structured sections with per-section token caps
- Chronological worklog with timestamps
- Survives context compression

---

### 4. [coordinator-orchestration](skills/coordinator-orchestration/SKILL.md)

Multi-worker pipeline: Research → Synthesis → Implementation → Verification.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Coordinator
    participant R1 as Research Worker 1
    participant R2 as Research Worker 2
    participant I as Implementer
    participant V as Verifier (Fresh)

    U->>C: Task request
    C->>R1: Research angle A
    C->>R2: Research angle B
    R1-->>C: Findings
    R2-->>C: Findings
    
    Note over C: SYNTHESIS — read findings,<br/>craft implementation spec
    
    C->>I: Synthesized spec with<br/>file paths, line numbers,<br/>exact changes
    I-->>C: Implementation + commit hash
    
    Note over C: Spawn FRESH verifier<br/>(no implementation bias)
    
    C->>V: Verify — try to BREAK it
    V-->>C: PASS/FAIL + evidence
    C-->>U: Final result
```

**Key features:**
- Workers can't see your conversation — every prompt must be self-contained
- Continue vs spawn-fresh decision matrix based on context overlap
- Verification always uses fresh workers (no implementation bias)
- Anti-pattern detection: "based on your findings" = lazy delegation

---

### 5. [proactive-autonomous](skills/proactive-autonomous/SKILL.md)

Tick-based autonomous agent with pacing and terminal focus awareness.

```mermaid
stateDiagram-v2
    [*] --> FirstTick
    FirstTick --> GreetUser: Greet + ask for direction
    GreetUser --> Working
    
    Working --> HasWork: Tick received
    HasWork --> DoWork: Yes useful work
    HasWork --> Sleep: Nothing to do
    
    DoWork --> Working: Complete action
    Sleep --> Working: Wake up
    
    Working --> RespondUser: User engaged
    RespondUser --> Working
    
    Working --> [*]: Session end
```

**Key features:**
- Sleep tool for pacing (10s to 15min based on context)
- Terminal focus awareness: unfocused = go full autonomous
- Bias toward action: read, explore, commit without asking
- Never waste tokens on "still waiting" messages

---

### 6. [cron-scheduler](skills/cron-scheduler/SKILL.md)

Schedule durable and in-memory tasks with cron expressions.

```mermaid
flowchart TD
    A[Schedule Request] --> B{One-shot or Recurring?}
    B -->|One-shot| C[ISO timestamp / +30m]
    B -->|Recurring| D[Cron expression / every 2h]
    
    C --> E{Durable?}
    D --> E
    
    E -->|Yes| F[Persist to scheduled_tasks.json]
    E -->|No| G[In-memory only]
    
    F --> H[Survives restarts]
    G --> I[Dies with session]
    
    H --> J[Deliver to target]
    I --> J
    
    J --> K{Target}
    K -->|origin| L[Back to spawning channel]
    K -->|telegram| M[Telegram chat]
    K -->|discord| N[Discord channel]
    K -->|local| O[Local terminal]
```

**Key features:**
- Durable (survives restarts) vs in-memory (session-only)
- One-shot and recurring modes
- Self-contained prompts (cron session has no conversation context)
- Multi-delivery: origin, telegram, discord, local, email, etc.
- Skill attachment for specialized tasks

---

## 🚀 Installation

### Hermes Plugin

```bash
# Clone the repo
git clone https://github.com/DevvGwardo/hermes-patterns.git

# Symlink the plugin
ln -sf "$(pwd)/hermes-patterns/plugin" ~/.hermes/plugins/hermes-patterns

# Copy skills
cp -r hermes-patterns/skills/* ~/.hermes/skills/software-development/

# Restart Hermes
hermes restart
```

### Verify Installation

```bash
# Check plugin loaded
hermes plugins list | grep hermes-patterns

# Check skills available
hermes skills list | grep -E "memory-recall|adversarial-verify|session-memory|coordinator|proactive|cron"

# Test a slash command
/memory
/verify
```

---

## 📂 Structure

```
hermes-patterns/
├── README.md                  ← You are here
├── LICENSE                    ← MIT
├── plugin/
│   ├── plugin.yaml            ← Plugin metadata
│   └── __init__.py            ← Slash commands: /memory, /remember, /verify, /coordinate
├── skills/
│   ├── memory-recall/
│   │   └── SKILL.md           ← File-based memory with LLM recall
│   ├── adversarial-verify/
│   │   └── SKILL.md           ← Try-to-break verification agent
│   ├── session-memory/
│   │   └── SKILL.md           ← Structured session state extraction
│   ├── coordinator-orchestration/
│   │   └── SKILL.md           ← Multi-worker pipeline
│   ├── proactive-autonomous/
│   │   └── SKILL.md           ← Tick-based autonomous execution
│   └── cron-scheduler/
│       └── SKILL.md           ← Durable + in-memory scheduling
└── docs/
    └── architecture.md        ← Deep dive into internals
```

---

## 🔬 Architecture

These patterns were extracted from a production agent system with:

- **QueryEngine** — core conversation loop with prompt caching
- **40+ tools** — Agent, Team, Cron, Sleep, Skill, and more
- **Multi-tier services** — compaction, session memory, background extraction, auto-consolidation
- **Coordinator mode** — multi-worker orchestration with fresh verification
- **Proactive mode** — tick-based autonomous execution

See [docs/architecture.md](docs/architecture.md) for the full deep dive.

---

## 🧩 Pattern → Hermes Mapping

| Pattern | Source Component | Hermes Skill |
|---------|-----------------|--------------|
| File-based memory | `memdir/` system | `memory-recall` + `/memory`, `/remember` |
| Adversarial verification | Verification agent | `adversarial-verify` + `/verify` |
| Session state extraction | SessionMemory service | `session-memory` |
| Multi-worker orchestration | Coordinator prompt | `coordinator-orchestration` + `/coordinate` |
| Autonomous execution | Proactive mode | `proactive-autonomous` |
| Task scheduling | Cron tools | `cron-scheduler` |

---

## 📄 License

[MIT](LICENSE) — use it however you want.

---

<p align="center">
  <sub>Extracted from production agent internals. Adapted for Hermes.<br/>
  The patterns work. The implementation is clean. Ship it.</sub>
</p>
