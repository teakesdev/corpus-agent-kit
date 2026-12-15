# Corpus Legal Research for Claude

Search official US federal, state and city statutes and codes, quote them with verbatim citations, and check the statute and code cites in a draft before it goes out. Corpus covers statutes and codes; pair it with a case-law tool such as CourtListener for court opinions. Corpus provides general information. It is not a law firm and does not give legal advice.

## Getting started

Review the plugin's connection to `https://corpuslaw.us/api/mcp/claude`. This public, read-only server requires no account or key. The plugin's skills use its three legal research tools: jurisdiction coverage, legal search and full-text provisions. The same server also offers the business formation tools from the Corpus Business & LLC Formation listing; this plugin's skills do not use them.

Try these prompts.

- “What does Texas law say about retaliation against a tenant who requests repairs? Give me the citation, exact wording and source.”
- “Check the statute and code citations in this brief before I file it.” (paste the brief)
- “Is Austin City Code § 25-2-551 still in effect, and what does it say?”

## Skills

- **Legal research** finds the provision, reads its full official text, and answers with the verified citation, a short quotation and the source.
- **Statute cite check** lists every statute, code and regulation cite in a draft and marks each FOUND, QUOTE DIFFERS, NOT FOUND, NOT COVERED or NOT CHECKED. It keeps to a small search budget and stops if Corpus reports a usage limit. It does not check case citations.

## What the plugin shares

Claude sends research queries, citations and jurisdictions to Corpus when you use the tools. The cite check sends only each citation and its jurisdiction, not the rest of your draft. Keep personal details and identification numbers out of chat.

## Troubleshooting

If the tools are missing, check the plugin connection and reopen the conversation. A coverage gap or an empty search result does not establish that a rule is absent; check the official source before relying on it.

[Privacy policy](https://corpuslaw.us/privacy) · [Terms of service](https://corpuslaw.us/terms) · [Support](https://corpuslaw.us/support) · [Claude setup](https://corpuslaw.us/agents/claude)

Licensed under [Apache 2.0](LICENSE).
