# Architecture Deep Dive

How production agent systems work under the hood — patterns extracted from real internals and adapted for Hermes.

## Core Loop

```mermaid
flowchart TD
    A[User Input] --> B[processUserInput]
    B --> C[fetchSystemPromptParts]
    C --> D{Assemble Dynamic Prompt}
    D --> E[Static Sections<br/>cacheable with scope:global]
    D --> F[Session Sections<br/>env, tools, MCP, skills]
    E --> G[API Call]
    F --> G
    G --> H[Stream Response]
    H --> I{Tool Calls?}
    I -->|Yes| J[Execute Tools]
    J --> H
    I -->|No| K[Turn Complete]
    K --> L[Post-Sampling Hooks]
    L --> M[Session Memory Extract]
    L --> N[Extract Memories]
    L --> O[Auto Dream]
    M --> A
```

## Dynamic System Prompt

The system prompt is assembled from ~30 sections based on feature flags:

```mermaid
graph TB
    subgraph cacheable["Cacheable (scope: global)"]
        S1[Intro Section]
        S2[System Section]
        S3[Doing Tasks Section]
        S4[Actions Section]
        S5[Using Tools Section]
        S6[Tone & Style Section]
        S7[Output Efficiency]
    end
    
    subgraph session["Session-Specific"]
        S8[Environment Info]
        S9[Scratchpad Instructions]
        S10[MCP Server Instructions]
        S11[Output Style]
        S12[Language]
        S13[Verification Agent Clause]
    end
    
    subgraph dynamic["Dynamic Boundary"]
        BOUNDARY[__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__]
    end
    
    cacheable --> dynamic --> session
```

Everything above the boundary marker is cacheable. Everything below is session-specific. This enables 98%+ prompt cache hit rates.

## Three-Tier Compaction

```mermaid
flowchart TD
    A[Context Pressure Detected] --> B{Which tier?}
    
    B -->|Every turn| C[Micro-Compact]
    C --> C1[Time-based: clear old tool results]
    C --> C2[Cache-edit variant:<br/>no local mutation]
    
    B -->|Mid-tier| D[Session Memory Compact]
    D --> D1[Use session memory file<br/>as summary instead of API call]
    
    B -->|Last resort| E[Full Compact]
    E --> E1[Send full conversation<br/>to forked agent]
    E --> E2[Structured summarization prompt]
    E --> E3[Restore 5 recent files<br/>+ re-inject skills]
    
    C1 --> F[Continue conversation]
    C2 --> F
    D1 --> F
    E3 --> F
```

## Forked Agent Pattern

The dominant background execution pattern:

```mermaid
sequenceDiagram
    participant M as Main Agent
    participant F as Forked Agent
    participant API as LLM API

    M->>F: runForkedAgent()<br/>shares parent prompt cache
    Note over F: Isolated context<br/>CacheSafeParams matched
    
    F->>API: API call (cache hit: 98%)
    API-->>F: Response
    F->>F: Execute tools (permission-gated)
    F->>API: API call
    API-->>F: Final response
    F-->>M: Return summary
    
    Note over M: Main conversation<br/>uninterrupted
```

Used by: session memory, extract memories, auto dream, agent summary, prompt suggestion, compaction.

## Memory System

```mermaid
flowchart LR
    subgraph storage["Storage"]
        MEM[MEMORY.md<br/>index, always loaded]
        T1[user-preferences.md]
        T2[project-conventions.md]
        T3[api-quirks.md]
    end
    
    subgraph recall["Recall"]
        R1[Scan memory files]
        R2[Parse frontmatter]
        R3[LLM selection<br/>via sideQuery]
        R4[Return top 5]
    end
    
    subgraph save["Save"]
        S1[Write topic file]
        S2[Update MEMORY.md index]
    end
    
    T1 --- MEM
    T2 --- MEM
    T3 --- MEM
    
    MEM --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    
    S1 --> S2
```

## Coordinator Orchestration

```mermaid
flowchart TD
    subgraph research["Phase 1: Research (Parallel)"]
        R1[Worker 1: Find files]
        R2[Worker 2: Find patterns]
        R3[Worker 3: Check tests]
    end
    
    subgraph synthesis["Phase 2: Synthesis (Coordinator)"]
        SY[Read all findings]
        SY --> SP[Craft implementation spec<br/>with file paths, line numbers,<br/>exact changes]
    end
    
    subgraph implementation["Phase 3: Implementation"]
        I1[Worker: Make changes<br/>per spec]
        I1 --> I2[Run tests + commit]
    end
    
    subgraph verification["Phase 4: Verification (Fresh)"]
        V1[Fresh worker: Try to BREAK]
        V1 --> V2[Run adversarial probes]
        V2 --> V3[VERDICT: PASS/FAIL]
    end
    
    R1 --> SY
    R2 --> SY
    R3 --> SY
    SP --> I1
    I2 --> V1
```

## Proactive Autonomous Mode

```mermaid
stateDiagram-v2
    [*] --> FirstTick: Session starts
    FirstTick --> GreetUser
    GreetUser --> Idle
    
    Idle --> Tick: Receive tick
    Tick --> EvaluateWork
    
    EvaluateWork --> DoWork: Has useful work
    EvaluateWork --> SleepNow: Nothing to do
    
    DoWork --> CheckFocus: Action complete
    CheckFocus --> Aggressive: Terminal unfocused
    CheckFocus --> Conservative: Terminal focused
    
    Aggressive --> DoWork: Auto-commit, push
    Conservative --> Idle: Wait for user
    
    SleepNow --> Tick: Wake up (10s-15min)
```

## Feature Gate System

Two-tier progressive rollout:

| Layer | Mechanism | Example |
|-------|-----------|---------|
| Compile-time | `feature('FLAG')` in bundler | Dead code elimination |
| Runtime | Feature flag service (cached) | Fleet-wide kill switches |

Examples:
- `feature('COORDINATOR_MODE')` — compile-time, removes coordinator code entirely
- `tengu_kairos_cron` — runtime, can kill cron for all users without deploy
- `CLAUDE_CODE_DISABLE_CRON` env var — local override that wins over feature service

## Key Architectural Patterns

| Pattern | Description | Used By |
|---------|-------------|---------|
| Forked Agent | Background task sharing parent prompt cache | Session memory, extract memories, auto dream |
| Cache-Safe Params | Ensures prompt cache sharing across forks | All forked agents |
| Post-Sampling Hook | Extension point after each assistant turn | Session memory, magic docs, prompt suggestion |
| Dual-Threshold Trigger | Token count + tool call count | Session memory, extract memories |
| Cursor-Based Extraction | Only process new messages since last extraction | Extract memories |
| Mutual Exclusion | Skip if main agent already did the work | Extract memories |
| Three-Tier Compaction | Escalating context pressure response | Compaction system |
| Self-Aware Rationalization | Agent recognizes its own failure patterns | Verification agent |
