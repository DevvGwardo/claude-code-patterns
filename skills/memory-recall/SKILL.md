---
name: memory-recall
description: >
  File-based long-term memory with LLM-powered recall.
  Scan MEMORY.md index + topic files, select relevant memories via semantic matching.
category: software-development
---

# Memory Recall System

File-based persistent memory at `~/.hermes/memory/` with typed taxonomy and semantic recall.

## When to Use
- User references something from a past conversation ("remember when we...", "like last time")
- You need context about user preferences, project conventions, or past decisions
- Starting a new task that might benefit from historical context
- User says "remember this" or "don't forget"

## Memory Structure

```
~/.hermes/memory/
├── MEMORY.md          # Index file — always loaded, capped at 200 lines / 25KB
├── user-preferences.md
├── project-conventions.md
├── api-quirks.md
└── tools/
    └── hermes-setup.md
```

## Topic File Format (YAML Frontmatter)

```markdown
---
name: User Preferences
description: Communication style, coding preferences, tool settings
type: user
created: 2026-04-09
---

Content goes here. Keep it factual and durable.
```

**Types:** `user` (about the person), `feedback` (corrections), `project` (codebase facts), `reference` (stable knowledge)

## Step-by-Step: Saving a Memory

1. Write the topic file to `~/.hermes/memory/<slug>.md` with frontmatter
2. Add a one-line pointer to `MEMORY.md` index:
   ```
   - **User Preferences** — communication style, coding prefs (`user-preferences.md`)
   ```
3. Keep MEMORY.md under 200 lines. If it grows too long, consolidate entries.

## Step-by-Step: Recalling Memories

1. Read `~/.hermes/memory/MEMORY.md` first (always loaded)
2. For deeper recall, scan topic files matching the current query
3. Use the `search_files` tool to grep memory directory for keywords
4. Select up to 5 relevant files — be selective, only load what's clearly useful
5. Exclude memories for tools you're actively using (you already have that context)

## Rules

- **Be factual** — memory is for stable facts, not session state
- **Be compact** — each file should be under 2KB. Move detail into sub-files.
- **Don't save** task progress, TODO state, or temporary data
- **Do save** user preferences, environment facts, tool quirks, conventions
- **Update** existing memories when facts change (don't create duplicates)
- **Two-step save**: write topic file, then update MEMORY.md index

## Pitfalls

- MEMORY.md over 200 lines → truncate with warning
- Duplicate topic files → check existing files before creating new ones
- Stale memories → include `updated: YYYY-MM-DD` in frontmatter, review periodically
