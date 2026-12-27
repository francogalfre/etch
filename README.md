<p align="center">
  <img src="branding/logo/app-icon.svg" width="96" alt="Etch logo">
</p>

<h1 align="center">etch</h1>

<p align="center">The fastest memory for coding agents. Captures every session in 4 ms and keeps only what matters.</p>

> Pre-alpha. Written in [Blood](https://blood-lang.org) 0.0.23, which is pre-alpha too.

## Why

Your agent forgets everything between sessions. The memory tools that fix this today either run a model on every tool call (claude-mem) or wait for the agent to remember to save (engram), and both keep a background process running.

Etch does neither:

- **No daemon, no port.** Each hook is one short process that writes to SQLite and exits.
- **Capture without a model.** Rules turn hook events into memories: a command that failed and then passed, the files that fixed it, the corrections you gave the agent, and the agent's own final message.
- **Three tools.** `etch_search`, `etch_save` and `etch_context` cost about 170 tokens of tool definitions per session.
- **Local, checked by the compiler.** Capture, search and the MCP protocol are packages with no host capabilities (`caps: []`). Blood refuses to build them if they touch the disk or the network, so your memory cannot leave the machine from there.

## Numbers

Measured on one Linux x86-64 machine with 4 CPUs, against claude-mem 17.20.9 and engram v3. Method and caveats are in the [benchmark](benchmark/README.md).

| | Etch | engram | claude-mem |
|---|---|---|---|
| Hook per tool call (median) | 3.9 to 4.5 ms | does not capture tool calls | 136 ms |
| Hook per prompt (median) | 4.0 ms | 58 ms | 140 ms |
| Background process | none | 17.5 MB server | 61 to 130 MB worker |
| MCP server memory | 7.8 MB | 17.3 MB | 82 MB |
| MCP tools / definition tokens | 3 / ~171 | 27 / ~8,600 | 26 / ~6,300 |
| Installed size | 5.5 MB | 23 MB | ~780 MB |

Recall on our 36-question dataset: 94% of answers in the top 3 with rules only, 100% in the top 5 with one model summary per session.

## Try it

Needs Blood 0.0.23 and Clang 16+.

```sh
blood test
blood build etch.main -o build/etch
echo '{"session_id":"s1","cwd":"/code/shop","prompt":"fix the cart total"}' | build/etch hook UserPromptSubmit
build/etch search shop "why did the cart test fail"
build/etch mcp
```

Data lives in `~/.etch/etch.db` (`ETCH_DB` overrides it). Wiring the hooks into Claude Code or Codex by hand is in [documentation/hooks.md](documentation/hooks.md) until `etch init` lands.

## Repository

| Folder | What it holds |
|---|---|
| `applications/etch` | The `etch` binary: command line, hooks and MCP server |
| `packages/memory` | Shared types: events, drafts and memories |
| `packages/capture` | Hook payload parsing and rule-based distillation |
| `packages/search` | Tokens and BM25 ranking |
| `packages/store` | SQLite schema and queries |
| `packages/mcp` | JSON-RPC protocol and tool definitions |
| `benchmark` | Dataset, scripts and results against claude-mem and engram |
| `documentation` | Architecture, hooks and contributing guides |
| `branding` | Logo, colors and type |

## Roadmap

- Mark memories that a newer one replaces (today both are returned).
- Meaning search with static model2vec embeddings next to BM25.
- `etch init` that wires hooks and MCP for Claude Code, Codex, opencode, Cursor and Gemini CLI.
- `etch import claude-mem` and `etch import engram`.
- Optional model summary at session end, with a token cap.

## License

MIT
