# Contributing

## Setup

1. Install Blood 0.0.23 ([instructions](https://github.com/anomalyco/blood#readme)). The workspace pins this version in `workspace.blood`.
2. Clang 16 or newer.
3. From the repository root:

```sh
blood check
blood test
blood build etch.main -o build/etch
```

## Working with coding agents

The Blood skill for agents is in `.agents/skills/blood`, linked from `.claude/skills/blood`. It is the v0.0.23 copy that ships with the toolchain, so it matches the pinned compiler. When the pin moves, refresh it from the new toolchain (`~/.blood/toolchains/vX.Y.Z/share/skill`, without the `.sig` files) or with:

```sh
npx skills add anomalyco/blood --skill blood
```

That command installs the skill from Blood's main branch, which can be ahead of the pinned version.

## Conventions

- Commits: `feature(topic): description`, one line.
- Tests next to the code, as `name_tests.blood`, with titles written as sentences.
- Run `blood check` and `blood test` before pushing; CI runs both and builds the binary.
- See [architecture](architecture.md) for package rules.
