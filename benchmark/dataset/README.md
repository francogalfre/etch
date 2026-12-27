# shoplane memory benchmark dataset

1. Scenario: "shoplane", a small TypeScript e-commerce monorepo (pnpm + turbo): Next.js web (apps/web), Express API (apps/api), email worker (apps/worker), Postgres via Drizzle (packages/db), env config (packages/config), Stripe payments, Vitest tests.
2. `sessions/s01.jsonl` ... `s12.jsonl` are 12 Claude Code sessions in chronological order over two weeks, replayable as hook events.
3. Each line is `{"event", "payload"}` with `event` in UserPromptSubmit, PostToolUse, Stop; `payload` mirrors the JSON Claude Code sends to hooks. The last line of each session is Stop with `last_assistant_message`.
4. Arc: s01 Drizzle setup, s02 cart, s03 Stripe Checkout + webhook, s04 BullMQ email worker, s05 integration tests, s06 product listing, s07 Next to API fetch bug, s08 duplicate emails, s09 stock reservations, s10 Redis replaced by pg-boss, s11 embedded Stripe payment form, s12 cart cookie, env validation, commits.
5. Sessions are noisy (reads, greps, passing tests, small edits) with real-looking commands, test output, TypeScript errors and stack traces.
6. Signal mixed in: bugs and fixes, decisions with reasons, user preferences and corrections (some in Spanish), file locations, setup gotchas, and three facts that change later (queue, checkout type, cart cookie lifetime).
7. `questions.json`: 36 questions (8 fix, 7 decision, 7 preference, 6 location, 5 setup, 3 changed), paraphrased the way a developer would ask weeks later.
8. `keywords`: lowercase strings that appear verbatim in the source session; a correct retrieved memory should contain all of them. `session` names where the answer lives.
9. `changed` questions point at the latest state; `stale` holds a keyword of the old state (found in an earlier session) that a good memory should not return as current.
10. 11 of the 36 questions have a keyword that appears only in that session's final assistant message, so tool-event-only capture will miss them.
