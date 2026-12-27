# Wiring Etch into your agent

`etch init` will write this for you. Until then, add it by hand. Build the binary first and put it on your `PATH`.

## Claude Code

In `.claude/settings.json` of a project, or `~/.claude/settings.json` for all projects:

```json
{
  "hooks": {
    "SessionStart": [{ "hooks": [{ "type": "command", "command": "etch hook SessionStart" }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "etch hook UserPromptSubmit" }] }],
    "PostToolUse": [{ "matcher": "*", "hooks": [{ "type": "command", "command": "etch hook PostToolUse" }] }],
    "Stop": [{ "hooks": [{ "type": "command", "command": "etch hook Stop" }] }]
  }
}
```

Then add the MCP server:

```sh
claude mcp add etch -- etch mcp
```

## Codex and other MCP clients

Point the client at `etch mcp` as a stdio server. `ETCH_PROJECT` sets the project name; without it Etch uses the current folder's name.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `ETCH_DB` | `~/.etch/etch.db` | Database file |
| `ETCH_LIMIT` | `5` | Results per search |
| `ETCH_PROJECT` | current folder | Project for `etch mcp` |
