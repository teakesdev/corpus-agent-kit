# WORKLOG — Grok Bot integration

## 2026-09-10 (America/Chicago)

### Sources researched
- Hosted MCP: `https://corpuslaw.us/api/mcp`
- Repo: `teakesdev/corpus-agent-kit` (`plugins/corpus`, skills, README)
- Grok Bot surface: remote MCP connectors + plugins + bot templates (no catalog entry for Corpus; AddMcpServer URL works)

### Decisions
- **Path:** MCP-first + thin packaging (not a Corpus fork, not a native rewrite).
- **No `.cursor-plugin/`** unless Agent Plugins load fails — remote MCP URL is sufficient.
- Preserve Hermes / Claude / Codex install paths; Grok Bot is an additional target.
- GATE 2 stays sacred for **filing**: handoff → human approval; never auto-file. Spend: USDC may be email-confirmed (see later entry).

### Prove (Grok Bot live)
- Connected `user-corpus` → 8 tools.
- Dry-ran `formation.requirements` for MS LLC (live checklist; EIN add-on temporarily unavailable; ~$250 all-in).
- Dry-ran `formation.handoff` for Acme AI LLC (MS) → **COMPLETE** + prefill approval URL (placeholder demo fields; NAICS `541511`).

### Files changed (this PR)
- `docs/GROK_BOT.md` — install notes + optional bot template
- `plugins/corpus/README.md` — Cursor / Grok Bot compatibility + install
- `README.md` — point Grok Bot / Cursor at hosted MCP + docs
- `WORKLOG.md` — this log

### Commands / tests run
- Grok Bot: AddMcpServer `https://corpuslaw.us/api/mcp`
- MCP: `formation.requirements` `{entityType: llc, state: MS}`
- MCP: `formation.lookup_naics` (AI software)
- MCP: `formation.handoff` (Acme AI LLC demo draft → COMPLETE)

### Blockers
- None for the live MCP prove/demo path.
- Cloud Agents unavailable on plan; packaging done from local checkout `/Users/ty/dev/corpus-agent-kit`.

### Next action
- Reviewer: AC fit on this PR (approval gate intact, Hermes/Claude unbroken, install notes usable).
- Shipper: merge when green; Spec already has outreach pack for Sawyer / livestream.

## 2026-09-10 (later) — Cursor marketplace packaging

### Decisions
- Add `.cursor-plugin/plugin.json` under `plugins/corpus/` + repo-root
  `.cursor-plugin/marketplace.json` for Cursor/Grok marketplace submit.
- Keep Hermes Agent Plugins `mcp.json` headerless; Cursor manifest inlines
  MCP URL headerless (optional CORPUS_API_KEY declared, not empty-Bearer-injected).
- No second MCP surface; never-auto-file language kept (spend copy updated later).

### Files
- `plugins/corpus/.cursor-plugin/plugin.json`
- `plugins/corpus/assets/logo.png` (copy of AgentkitLogo for path rules)
- `.cursor-plugin/marketplace.json`
- README / `docs/GROK_BOT.md` publish steps

### Next
- Ty submits repo at https://cursor.com/marketplace/publish after merge.

## 2026-09-10 — Reviewer fixes on PR #4
- Logo: commit `plugins/corpus/assets/logo.png`; marketplace + plugin manifest `logo: assets/logo.png`
- Bearer: drop `Authorization: Bearer ${CORPUS_API_KEY}` from Cursor manifest; discover headerless `mcp.json` so keyless works

## 2026-09-10 — Reviewer follow-up
- Restore headerless `mcpServers.url` in `.cursor-plugin/plugin.json` (no Authorization headers)

## 2026-09-10 — USDC / gate copy

### Spec AC
- Filing GATE 2 unchanged (never auto-file).
- Spend: USDC (Solana) email-confirmed; no extra human review of payment.
- Demo path unchanged; USDC pay not required for Sept 15.
- Ban “never spends”; no invented pay tool id.

### Files
- plugin + marketplace descriptions, README gates section, docs/GROK_BOT.md, plugin README gates note, WORKLOG

## 2026-09-19 — Hermes catalog readiness ($$/R2/M)

Merged Teknium PR #6 (vendored intake, same-turn amount consent, marketing/PII
disclosure). Added CI for tests, typechecks, build, npm pack, skill drift and
manifest transport/asset checks. Replaced the plugin's misleading standalone
MCP verification command with plugin doctor plus a fresh-session tool call.
Corrected the bridge README to list ten tools and removed the obsolete claim
that agent checkout is unavailable from the vendored intake.

Validation: 39 autopilot + 6 bridge tests, typechecks, builds, packaging and
Hermes validate/doctor pass. Clean temporary Hermes home installed the pinned
plugin over SSH after HTTPS timed out; runtime discovery/live call evidence is
recorded with the Corpus release-readiness report. No paid transaction performed.

## 2026-09-12 — agent-checkout rehearsal split (historical observation)

Superseded by the ten-tool public checkout release recorded on 2026-09-19.
The observations and next steps below describe September 12 only.

### Verified live on corpuslaw.us (no deploy this session)
- Public headerless `https://corpuslaw.us/api/mcp` still lists **8 tools**:
  `law.search`, `law.get_node`, `law.list_coverage`, `account.status`,
  `formation.requirements`, `formation.compare`, `formation.lookup_naics`,
  `formation.handoff`.
- `formation.checkout` / `formation.payment_status` exist on the server but are
  gated: without `X-Corpus-Rehearsal`, `tools/call` returns
  `agent_checkout_disabled` (**not** `Unknown tool`). Production flag = `rehearsal`.

### Decisions
- Rehearsal is a **private connector header** only: `X-Corpus-Rehearsal` with the
  token stored in Vercel as `FORMATION_AGENT_CHECKOUT_REHEARSAL_TOKEN`. The token
  is never written into this repo.
- Marketplace / published plugin stays **headerless**: `plugins/corpus/mcp.json`
  and `plugins/corpus/.cursor-plugin/plugin.json` remain URL-only (no
  `Authorization`, no `X-Corpus-Rehearsal`). Both re-read and confirmed unchanged.
- Public demo path unchanged — stops at the `formation.handoff` link. The two
  checkout tools stay out of the public skill tool table until the public flag is on.
- GATE 2 unchanged: never auto-file. Rehearsal covers spend, not filing.
- **No USDC canary run and none claimed.**

### Files changed
- `docs/GROK_BOT.md` — 8-tool public install kept; new "Rehearsal connector (not
  the marketplace plugin)" section; 2026-09-12 re-verification line
- `plugins/corpus/README.md` — one sentence: marketplace MCP headerless on
  purpose, rehearsal is a private connector header
- `WORKLOG.md` — this entry

### Not done (deliberately)
- No deploy. No manifest/header edits. No `SKILL.md` formation-procedure change.
- Env files remain absent by design.

### Next
- Flip the public flag (server-side) before the two checkout tools go into the
  public skill tool table; re-verify the public tool list at that point.


## 2026-09-20 — merge readiness audit

Integrated the OpenAI plugin package and private rehearsal-header guidance.
Corrected the latter's stale eight-tool/public-disabled claims before landing;
current public checkout documentation remains the ten-tool contract. Original
session branches and worktrees are preserved. No release tag, package publication,
paid request, flag change, or production deployment is part of this integration.

Also integrated the older `chore/pin-qwen-flash-snapshot` branch: fast-lane
model defaults to `qwen-flash-2025-07-28`, with environment overrides preserved.
Alibaba's model documentation still identifies that snapshot as equivalent to
`qwen-flash`: https://help.aliyun.com/zh/model-studio/qwen-flash (checked 2026-09-20).
No inference request was made during this audit.

Validation on the combined code: 39 autopilot + 6 bridge tests passed, all
workspace typechecks/builds and plugin checks passed. OpenAI archive integrity
passed; repeated builds of the same ref matched byte-for-byte. GitHub CI passed
at `52d8397`. Older Cursor and Grok work is already present (with later copy
corrections); initialize and canonical law.search fixes are already ancestors of
main. Existing peer branches/checkouts remain untouched.

Greptile's PR review found two packaging gaps. Release tag validation now checks
Git's resolved tag ref, including differently named tags; isolated repository
tests cover invalid names/versions, a valid annotated tag, and byte stability
despite working-tree edits (3 tests passed). CI now builds twice and compares
archives. These fixes do not touch user tags or publish a release.

## 2026-11-22 — skill copies re-mirrored from Corpus `packages/skills`

The kit's skills had drifted both ways from upstream. Kit-only changes (the free
law scan section in the formation skill, the Hermes `plugins doctor` lines in
`harness-setup.md`) were ported upstream first in teakesdev/Corpus, then the
upstream bytes were mirrored back here. That brings in the live checkout contract
(hosted Stripe by default, USDC on request, prepaid formation packs,
`formation.status`, `formation.check_name`, the REST orders API, the expedited
review waiver) and 250 anonymous searches. `skills/UPSTREAM.sha256` now records
the mirrored bytes and `npm test` fails when one changes here; Corpus fails its own
test when upstream changes without a re-mirror. READMEs, install docs and the
Cursor descriptions no longer describe a USDC-only checkout. Nothing was published
outside GitHub; external listings still carry the old copy until republished.

## 2026-12-06 — skills re-mirrored; autopilot non-US facts brought up to date

Corpus trunk (`44f58b6f7`) had changed the formation skill without a re-mirror, so
`mirror-kit-skills.mjs --check` failed for the kit and for corpus-hermes. Re-mirrored:
New Mexico now takes a principal office abroad (its filing takes none), and the no-SSN
EIN path is Form SS-4 by fax or mail. Both are live on corpuslaw.us.

The autopilot carried the same two stale facts in its fixed wording, and its
`officeRuleFromCatalog` regex only matched the old "In Wyoming and Delaware only"
catalog sentence, so against the live catalog (which now names New Mexico) the
principal-office item lost its catalog source. The regex accepts both wordings; the EIN
item and guide excerpt no longer tell a US-formed LLC to phone the IRS; the system
prompt says line 7d (December 2026 SS-4). Not deployed: the FC service ships separately.
External listings still carry older copy until republished (Corpus
`docs/runbooks/agent-kit-republish-2026-11.md`).

## 2026-12-07 — Corpus Business & LLC Formation (0.4.0); audit Step 0 tells instead of blocking

ty renamed the plugin's listing title to **Corpus Business & LLC Formation** (the install name stays
`corpus`, and the Claude package stays `corpuslaw-formation`). The Claude and Cursor display names,
the plugin descriptions and `plugins/corpus/README.md` now lead with business formation and name the
contract and invoice auditors. `docs/media/hermes-banner.png` is the new 1600x800 listing image for
the Hermes catalog entry.

Step 0 of `contract-auditor` and `invoice-auditor` no longer refuses to open the file until the person
confirms a local model: it says where the text goes (local: stays on the computer; hosted: goes to that
provider) and goes on. Ported upstream first (Corpus `684a71c5d`), then mirrored. Plugins train 0.4.0.
Not published anywhere but GitHub until the Hermes catalog pin moves.
