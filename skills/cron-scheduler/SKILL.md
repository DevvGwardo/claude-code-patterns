---
name: cron-scheduler
description: >
  Durable + in-memory scheduled tasks with cron expressions.
category: software-development
---

# Cron Scheduler

Schedule recurring or one-shot prompts with cron expressions. Supports durable (survives restarts) and in-memory (session-only) jobs.

## When to Use
- User asks to "schedule" or "remind" something
- Recurring tasks: daily reports, periodic checks, cleanup jobs
- One-shot delays: "run this in 30 minutes", "check on this tomorrow"
- Monitoring: periodic health checks, status polls

## How It Works

Hermes has built-in cron support via the `cronjob` tool. This skill provides patterns and best practices for scheduling effectively.

## Scheduling Patterns

### One-Shot (run once, then auto-delete)
```
Schedule a task to run at a specific time:
- Use ISO timestamp: "2026-04-09T15:30:00"
- Or relative: "30m" for 30 minutes from now
- repeat: 1 (runs once)
```

### Recurring (auto-repeating)
```
Schedule a recurring task:
- Use cron expression: "0 9 * * *" (daily at 9am)
- Or shorthand: "every 2h", "every 30m"
- Omit repeat for forever recurring
```

### Durable vs Session-Only
- **Durable:** persists to disk, survives restarts. Use for reminders, daily tasks.
- **Session-only:** in-memory only, dies when session ends. Use for short-term monitoring.

## Step-by-Step: Schedule a Task

1. **Define the prompt** — make it self-contained (the cron session has no context from your current conversation):
   ```
   Good: "Check if the CI pipeline for repo X has any failed runs. 
          Report the status of the last 5 runs."
   Bad:  "Check on the build" (no context)
   ```

2. **Choose schedule:**
   - One-shot: ISO timestamp or relative time
   - Recurring: cron expression or shorthand

3. **Choose delivery:**
   - `origin` — back to the channel that spawned it
   - `local` — local terminal
   - `telegram:CHAT_ID` — Telegram message
   - `discord:#channel` — Discord channel

4. **Set model** (optional) — default uses current provider. Override for cost savings:
   ```
   model: {provider: "openrouter", model: "anthropic/claude-haiku-4-5"}
   ```

5. **Attach skills** (optional) — load specific skills before running:
   ```
   skills: ["github-issues", "memory-recall"]
   ```

## Example Schedules

### Daily standup prep (every weekday at 8:55am)
```
schedule: "55 8 * * 1-5"
prompt: "Review yesterday's git commits and today's open issues. 
         Prepare a brief standup summary."
deliver: "telegram:-1001234567890"
```

### CI monitoring (every 15 minutes)
```
schedule: "*/15 * * * *"
prompt: "Check CI status for my-project. Alert only if there are failures."
repeat: 20  # stop after 20 checks (5 hours)
```

### One-shot reminder (in 2 hours)
```
schedule: "+2h"
prompt: "Remind me: check on the deployment status"
deliver: "origin"
repeat: 1
```

### Weekly cleanup (Sunday midnight)
```
schedule: "0 0 * * 0"
prompt: "List all branches merged to main in the last week. 
         Suggest which ones to delete."
skills: ["github-pr-workflow"]
```

## Cron Expression Reference

```
* * * * *
│ │ │ │ │
│ │ │ │ └── Day of week (0-6, 0=Sun)
│ │ │ └──── Month (1-12)
│ │ └────── Day of month (1-31)
│ └──────── Hour (0-23)
└────────── Minute (0-59)

Examples:
*/5 * * * *     Every 5 minutes
0 */2 * * *     Every 2 hours
0 9 * * 1-5     Weekdays at 9am
30 14 28 * *    28th of each month at 2:30pm
0 0 * * 0       Every Sunday at midnight
```

## Rules

- Cron prompts must be self-contained — include all context needed
- Use `repeat: 1` for one-shot tasks
- Set reasonable schedules — every 1 minute is wasteful
- Include `deliver` to specify where results go
- Attach skills when the task needs specific capabilities
- Don't schedule tasks that require user interaction

## Pitfalls
- Prompts without context — the cron session can't see your conversation
- Too-frequent schedules — each run costs API tokens
- No repeat limit on monitoring tasks — set `repeat` to bound cost
- Scheduling tasks that need interactive input — they'll fail silently
