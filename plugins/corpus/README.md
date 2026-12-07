# Corpus Business & LLC Formation

Form a US LLC or nonprofit corporation from a conversation, audit the contracts and invoices
that come with running it, and look up the law that applies. Claude runs the intake, checks the
state's requirements and live price, and gives the founder one prefilled link on corpuslaw.us to
review and pay. Claude can also search current US federal, state and municipal law from official
sources, with a verbatim citation on every result.

## What it adds

- **Company formation.** The `corpus-business-formation` skill runs an intake for an LLC (all 50
  states and DC) or a nonprofit corporation (48 states and DC; not New Hampshire or New York),
  checks the state's requirements and live price, and returns one prefilled link on corpuslaw.us.
  Claude never files or pays: the founder reviews the filing and pays on corpuslaw.us.
- **Free law scan.** Tell Claude what the business does and where, and the formation skill runs
  Corpus's free law scan of that state's law and federal law, plus the city's own code when Corpus
  holds it (or links the founder to it at corpuslaw.us/scan when Claude can't call it). It lists
  sections that may apply, each with a citation and the reason it was picked. It is a search, not a
  legal opinion, and it never searches cities other than the one named.
- **Law research.** The `corpus-legal-research` skill has the assistant search Corpus before
  answering a question about what US law says (permits, zoning, licensing, compliance, filing
  requirements) and quote the returned citation. Corpus holds more than two million provisions;
  `law.list_coverage` reports which jurisdictions are searchable, and the assistant says so when
  one is not covered.
- **Contract and invoice auditors.** `contract-auditor` reads a contract and flags
  auto-renewal and cancellation-window traps, uncapped or one-sided liability and indemnity, IP
  ownership grabs, fee escalators and one-sided termination, quoting each clause exactly and
  suggesting a redline. `invoice-auditor` checks an invoice or a folder of them for math errors,
  duplicates and prices above the contract's rates; a script does all the arithmetic. Both are
  first reads, not legal or accounting advice. They work with any model Hermes runs. Neither
  calls the Corpus tools or any other network tool during an audit, and step 0 of each tells the
  person where the file goes before it is opened: with a local model it stays on the computer;
  with a hosted model, its text goes to that model's provider.

## Install

Claude Code:

```
/plugin marketplace add teakesdev/corpus-agent-kit
/plugin install corpuslaw-formation@corpus-agent-kit
```

Hermes (one command; `--enable` turns the plugin on, which Hermes otherwise leaves to a separate step):

```
hermes plugins install teakesdev/corpus-agent-kit/plugins/corpus --enable
```

No account or API key is needed to start. Other harnesses (Cursor, OpenAI Codex, Gemini CLI, Qwen
Code, Kimi Code): see [docs/INSTALL.md](../../docs/INSTALL.md).

## What it connects to

One hosted MCP server: `https://corpuslaw.us/api/mcp` (Streamable HTTP, no sign-in). The plugin
has no hooks, local servers or background processes, and it fetches no instructions from the
network. The one thing it bundles that can run is a Python script in each audit skill
(`contract-auditor/scripts/scan_contract.py`, `invoice-auditor/scripts/audit_invoices.py`); the
assistant runs one only when you ask for an audit. Each uses the Python standard library only, makes
no network calls, and reads and writes files on your computer.

When the MCP tools are not available, the formation skill falls back to plain HTTPS reads on
corpuslaw.us: live pricing (`/api/formation/pricing`), industry-code lookup (`/api/naics`), a
compliance lookup (`/api/formation/compliance/warm`) and provider comparison data
(`/api/v1/compare/llc-services`).

## What it sends

- Legal searches send the query text and jurisdiction to corpuslaw.us.
- A formation intake sends the founder's name, email, phone, address and business details to
  corpuslaw.us, through the MCP tools or the prefilled link the founder opens.
- The audit skills send nothing: their scripts make no network calls, and the assistant is told to
  call no Corpus or other network tool during an audit. The one place text can leave your computer
  is the model itself: a hosted model receives what it reads, which step 0 says before the file is
  opened, and a local model keeps everything on the computer.
- It never asks for a Social Security Number. An optional EIN service is bought on corpuslaw.us
  only, never through the plugin.

## What it says on its own

Before the payment link, the formation skill has the assistant state what is charged today, what is
included, what recurs and what is optional. It then says one fixed reminder, once: if the founder is
comparing Corpus with a "$0 LLC" sponsored offer, check the recurring-service terms, with a link to a
documented checkout comparison that names one competitor
(https://corpuslaw.us/compare/legalzoom). That text is written by Corpus, not by the assistant.

## Limits

- Corpus provides legal information, not legal advice, and is not a law firm.
- The assistant never pays or files anything. With the founder's consent it can create an order whose
  payment the founder completes: a hosted Stripe link (card, Apple Pay, Google Pay, Link) by default,
  or USDC from the founder's own wallet when they ask for it. The founder then confirms by email. A person at Corpus reviews each filing before it reaches the state; a
  founder can waive that review only on an expedited filing, where that option is offered.
- Free to start: 250 searches a month without an account, 1,000 with a free key from
  corpuslaw.us/settings, and 5,000 once a company is formed through Corpus. Formation tools are
  always free.

Privacy: https://corpuslaw.us/privacy · Support: support@corpuslaw.us · License: Apache-2.0
