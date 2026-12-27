# Etch

Memory for coding agents, written in Blood 0.0.23 (pre-alpha).

## Before writing code

- Read the Blood skill in `.agents/skills/blood/SKILL.md`. `blood guide` and `blood guide std` cover syntax and the standard library.
- Read `documentation/architecture.md` for what each package owns and its capabilities.

## Layout

- `applications/etch`: the binary. Commands live in `commands/`, one file each.
- `packages/`: `memory` (types), `capture` (hooks and distill), `search` (BM25), `store` (SQLite), `mcp` (protocol).
- `benchmark/`, `documentation/`, `branding/`: not Blood code.

## Rules

- Keep pure packages at `caps: []`. Only `etch.store` and the binary touch the host.
- Tests go next to the code as `name_tests.blood`.
- Files under about 300 lines. No `util`, `common` or `helpers`.
- After an edit run `blood test`; before finishing run `blood check` and `blood build etch.main -o build/etch`.
- Commits: `feature(topic): description`, one line, no body.
