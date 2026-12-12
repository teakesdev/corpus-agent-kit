# Hosted transcript fixture

`autopilot-hosted-transcripts.json` was generated through the real Corpus
`dispatch`/`runFormationRequirements`, `law.search`, `buildCoverageTranscript`, and
`formation.handoff` formatters using fictional mocked data, without network calls.
The fixture includes a separate registered-agent renewal line and a historical
discount for testing. It is not a current quote. Corpus's `mcp.test.ts`
pins these exact transcripts and requires regeneration when their format changes.
Keep this copy synchronized with `apps/web/src/__tests__/fixtures/autopilot-hosted-transcripts.json`
in Corpus; do not replace it with hand-written approximations.

`irrelevant-plan-searches.json` contains synthetic negative controls shaped like
hosted search transcripts. Education and insurance reports, aircraft registration,
and dog licensing must never become supporting law for a software-business plan.
These are parser-compatible test records, not verified legal citations or excerpts.
