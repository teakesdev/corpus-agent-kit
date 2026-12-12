# Contributing

Thanks for looking. This kit is Apache-2.0 and contributions are welcome.

## Before you start

Open an issue first for anything beyond a bug fix or docs change. Some parts of
this repo are **one-way mirrors** of the upstream Corpus monorepo and cannot
accept changes here:

| Path | Status |
|---|---|
| `autopilot/`, `mcp-server/`, `widget/` | Open to contributions |
| `autopilot/src/tools/naics-data.ts` | Mirrored from upstream — file an issue instead |
| `skills/*/SKILL.md`, `skills/corpus-business-formation/references/` | Mirrored from upstream `packages/skills/` (hashes in `skills/UPSTREAM.sha256`) — file an issue instead |
| `plugins/corpus/skills/` | Generated copies — never edit; run `scripts/check-plugin-skill-drift.sh --write` |
| `plugins/corpus-codex/skills/` | Generated (canonical skills + `overlays/openai/snippets`) — never edit; run `python3 scripts/sync-codex-skills.py` |
| `plugins/corpus-claude-directory/skills/` | Maintained separately for the six read-only Claude directory tools. Keep the public server and directory skills in sync. |
| `overlays/openai/snippets/` | The OpenAI-only $0-formation first-response notice — mirrored from upstream; file an issue instead |

## Development

```bash
npm install
npm run build                       # all workspaces
npm run check:plugin-skill-drift    # mirrored skills vs UPSTREAM.sha256, generated plugin skills vs skills/
cd autopilot && npx vitest run      # 39 tests
cd mcp-server && npm test           # 6 tests
```

Requires Node >= 20. Both suites must be green, `npx tsc --noEmit` clean,
and the plugin-skill drift check passing, before a PR is reviewed.

`npm test` at the repo root runs the drift check first, then the workspace
suites. After editing a canonical skill, regenerate the plugin copies:

```bash
scripts/check-plugin-skill-drift.sh --write
```

## Versions

The kit releases on two version trains, and `npm run check:versions` (part of
`npm test`) fails when any file in a train disagrees:

| Train | Files |
|---|---|
| `plugins` | `gemini-extension.json`, `qwen-extension.json`, `kimi.plugin.json`, both `metadata.version` and every plugin entry in `.claude-plugin/marketplace.json` and `.cursor-plugin/marketplace.json`, and every `plugin.json` under `plugins/*/` (portable, `.claude-plugin`, `.cursor-plugin`, `.codex-plugin`) |
| `mcp-server` | `mcp-server/package.json`, its entry in `package-lock.json`, and `glama.json` if it ever carries a version |

The trains move separately: a listing republish bumps `plugins`, an npm release
bumps `mcp-server`. The root `package.json`, `autopilot/` and `widget/` are never
published and are not tracked. To bump a train, set every file at once:

```bash
npm run versions:bump -- plugins 0.3.0
npm run versions:bump -- mcp-server 0.1.2
```

It edits only the version strings (one line per field) and refuses, changing
nothing, if another `"version"` field in a file shares the old value. A new
package under `plugins/` is picked up without editing the script. The Codex
archive is still built from the tag `corpus-openai-v<version>`, which must match
the `plugins` train (see [docs/OPENAI_PLUGIN.md](docs/OPENAI_PLUGIN.md)).

## Ground rules

- **Never collect an SSN.** See [SECURITY.md](SECURITY.md).
- **Keep founder PII on the URL fragment**, never a query string.
- **Attribution must never block a handoff.** Every failure path in
  `resolveHandoffUrl` falls back to the local link on purpose — keep it that way.
- **Cited claims only.** This kit surfaces statutory text with verbatim
  citations. Do not add code that paraphrases law as fact without a citation,
  and do not add anything that gives legal advice.

## Testing against the hosted platform

The kit talks to `https://corpuslaw.us`. A [free API key](https://corpuslaw.us/settings)
is instant and self-serve; anonymous access works too at a lower rate limit.
Point `CORPUS_BASE_URL` elsewhere to test against your own deployment.
