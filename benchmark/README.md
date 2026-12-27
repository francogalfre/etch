# Benchmark

Run on 27 Dec 2026, Linux x86-64, 4 CPUs. Etch prototype on Blood 0.0.23, claude-mem 17.20.9 from npm (isolated HOME, telemetry off, no Claude account so its observer never ran), engram v3 built from main.

## Speed and weight
| | Etch | engram | claude-mem |
|---|---|---|---|
| PostToolUse hook, median | 3.9 to 4.5 ms | no tool capture | 136 ms |
| UserPromptSubmit hook, median | 4.0 ms | 58 ms (bash + curl) | 140 ms |
| Background process | none | `engram serve` 17.5 MB | Bun worker 61 to 130 MB |
| MCP server RSS | 7.8 MB | 17.3 MB | 82 MB |
| MCP tools, definition tokens (chars / 4) | 3, ~171 | 27, ~8,600 | 26, ~6,300 |
| Installed size | 5.5 MB binary | 23 MB binary (`-s -w`) | 98 MB npm + 685 MB plugin |

Starting `/bin/true` costs 1.2 ms on this machine.

## Recall
`dataset/` has 12 Claude Code sessions (277 hook events) and 36 questions, written by an agent that never saw Etch's code. A question counts when every keyword appears in one returned memory.

| Variant | Top 1 | Top 3 | Top 5 | Tokens per search |
|---|---|---|---|---|
| Etch, rules only (no model) | 64% | 94% | 97% | ~1,300 |
| Etch, rules + one model summary per session | 69% | 94% | 100% | ~830 |
| Raw events, no distillation | 42% | 81% | 86% | ~670 |
| Same curated memories, Etch search | 72% | 86% | 92% | ~410 |
| Same curated memories, engram search | | | 89% | ~490 |

- On the 3 questions about a decision that changed, every variant also returns the old value.
- The per-session summary reads ~11,900 tokens for all 12 sessions. claude-mem sends every full tool call to its observer: at least ~50,300 tokens of payload plus its system prompt (a floor, not measured with its observer).

## Limits
- Small synthetic dataset; with 27 to 69 memories, a top 5 is a large share of the store.
- End-to-end recall of claude-mem and engram was not measured: it needs their observer or a real agent saving.

## Run
```sh
ETCH_BIN=./build/etch python3 -I benchmark/scripts/run_etch.py rules /tmp/etch-bench/rules.db
```
