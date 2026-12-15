# Submitting Corpus Legal Research to the Claude directory

This is the submission sheet for the second Claude directory plugin,
`plugins/corpus-legal-research-directory` (name `corpuslaw-legal-research`, display name
"Corpus Legal Research: US Statutes & Codes"). The formation listing,
`plugins/corpus-claude-directory`, is separate and unchanged. The full portal runbook and the history
of the formation listing's review are in the Corpus repo, at
`docs/runbooks/claude-plugin-directory-submission.md`.

## Before you submit

1. **Validate on the branch first (optional).** In the portal, Validate checks one commit and submits
   nothing. Branch `feat/legal-research-directory` lets you see findings before merging.
2. **Merge PR #36.** The listing follows `main` when the branch field is left empty.
3. **Submit from the same claude.ai organization** as the formation listing and the `corpus-law`
   connector, so they can be paired. That organization already holds this repository.
4. **Don't resubmit an approved build.** If a later commit changes the folder, the directory scans it
   as a new version of the same listing.

## Portal steps (`claude.ai/directory/manage`)

**Step 1.** Submit new, then Plugin bundle.

**Step 2. Source**

| Field | Answer |
|---|---|
| Repository | `teakesdev/corpus-agent-kit` |
| Plugin path | `plugins/corpus-legal-research-directory` |
| Branch or tag | Leave empty to follow `main` (after PR #36 merges) |

Select Validate. Fix anything marked as blocking, push, and validate again.

**Step 3. Listing details.** The portal reads these from `plugin.json` and the README. To change them,
edit the repository.

**Step 4. Data handling**

| Question | Answer |
|---|---|
| Does the plugin read or store personal data? | The plugin stores nothing and runs no code on the user's machine. It sends legal research queries, citations and jurisdiction codes to Corpus's read-only MCP server. The cite-check skill sends only each citation and its jurisdiction, not the rest of the user's draft, and both skills tell Claude to leave names and identifying details out of queries. Corpus keeps the text of searches with obvious personal details (email addresses, phone numbers, street addresses) removed, together with the results, to improve search, and stores a one-way hash of the IP address, not the address. |
| Does it send data to services other than its declared connectors? | The plugin talks only to its declared MCP server on corpuslaw.us. To answer a search, Corpus may send the query text to its embedding providers through Vercel AI Gateway, as its privacy policy lists (for example DeepInfra, which may retain queries under its own terms, or Nebius with zero data retention). The plugin never calls those providers itself. |
| How long is data kept? | Search text is kept as described in the corpuslaw.us privacy policy. A query's numeric vector, never its text, is cached for up to 24 hours. Usage metadata (tool called, timestamps) is logged to meter use and enforce rate limits. Published law text is not personal data and is retained. |
| Is it intended for people under 18? | No. Corpus is intended for adults and does not knowingly collect personal information from anyone under 18. |

Re-read `corpuslaw.us/privacy` before pasting these answers; they were taken from it on
2026-12-15.

**Step 5. Compliance**

- Contact email: the same primary contact as the formation listing.
- Read each of the portal's acknowledgements yourself before selecting it.

**Step 6. Review and submit**

- New versions: GitHub push webhook (the default).
- Auto-publish passing versions: off for the first version.
- Select Submit for review. Once it is approved, someone still has to select Publish for that version.

## Reviewer test prompts

1. "What does 42 U.S.C. § 2000e-3(a) say? Give me the citation, the exact wording and the source."
2. "Check the statute and code citations in this paragraph: Title VII forbids an employer to
   discriminate against an employee 'because he has opposed any practice made an unlawful employment
   practice by this subchapter.' 42 U.S.C. § 2000e-3(a). Tex. Lab. Code § 21.055 makes retaliation an
   unlawful employment practice."
3. "What does Austin City Code § 25-2-551 say?"

Expected:
- Prompt 1 returns 42 U.S.C. § 2000e–3, quoted from the official text.
- Prompt 2 shows a table with one row per citation (FOUND when the text matches).
- Prompt 3 returns the Austin City Code section.

Each prompt needs only a few research calls, but they share the anonymous allowance for the reviewer's
IP address.

## Known limits to disclose if asked

- The shared server also exposes the three read-only business formation tools from the formation
  listing. This plugin's skills don't use them, and the README says so. A law-only endpoint would
  remove them; that would be a change in the Corpus repo, and it hasn't been made.
- Case law is out of scope. The skills tell the user to check case citations with a case-law research
  tool.
- The tightened cite-check skill has not completed a full live pass. Its last live run stopped at the
  anonymous research limit on this machine and reported the unchecked cites as NOT CHECKED, as written.
