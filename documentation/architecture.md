# Architecture

Etch is one Blood workspace: a binary in `applications/` and five libraries in `packages/`. Each library sits where its permissions change, so the compiler checks the privacy promise.

| Package | Namespace | Capabilities | Depends on |
|---|---|---|---|
| `packages/memory` | `etch.memory` | none | |
| `packages/capture` | `etch.capture` | none | memory |
| `packages/search` | `etch.search` | none | memory |
| `packages/mcp` | `etch.mcp` | none | |
| `packages/store` | `etch.store` | Clock, Fs, Stdio | memory, bsqlite |
| `applications/etch` | `etch`, `etch.commands` | Clock, Env, Fs, Stdio | all of the above |

No package has `.Net`, so nothing in Etch can open a connection.

## Flow

1. **Hooks.** The agent runs `etch hook <Event>` with the hook JSON on stdin. `etch.capture.parse` turns it into a compact event, and `etch.store` writes it to SQLite (WAL). Hook errors exit 0, so they never block the agent.
2. **Distill at session end.** On `Stop` or `SessionEnd`, `etch.capture.distill` turns the session's events into memories: the goal and the agent's final message, fixes (a failing command that later passes, with the files edited in between), and user corrections. A memory is kept once per title.
3. **Storage.** `pkg/bsqlite`, Blood's own SQLite engine: tables `events` and `memories`, plus an FTS5 table.
4. **Search.** bsqlite has no `bm25()`, so `etch.search` scores memories with BM25 in Blood, title terms weighted twice, with a small boost for memories that helped before.
5. **Context.** `SessionStart` prints the newest memories within a byte budget.
6. **MCP.** `etch mcp` reads JSON-RPC lines from stdin. `etch.mcp` answers the protocol, and the binary runs the three tools against the store.

## Rules for new code

- A new capability boundary gets its own package with the smallest `caps` it needs.
- Pure logic stays in packages; reading the environment, stdin and the database stays in the binary or in `etch.store`.
- Tests sit next to the file they cover, as `name_tests.blood`.
- No `util`, `common` or `helpers` folders. Name files after the concept they hold.
- Keep files under about 300 lines and folders under about 15 files.
