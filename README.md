<img src="AgentkitLogo.png" alt="Corpus Agent Kit — give your AI agent real U.S. law" width="100%">

# corpus-agent-kit

**US law search down to the city, and business formation, for AI agents: one MCP server.**

Open-source connectors for [Corpus Law](https://corpuslaw.us). Two jobs, one server:

- **Search US law, down to the city.** Cited search over 2.9M+ provisions:
  federal law, all 50 states plus DC, and about 300 city and county codes of
  ordinances, in one call. Scope it with `jurisdiction` (`US`, `AZ`,
  `AZ-TUCSON`). Every result carries its official citation, and the full text
  is one call away, so answers can be checked. No case law: for court opinions,
  use [CourtListener](https://www.courtlistener.com/). API overview and price:
  [corpuslaw.us/law-api](https://corpuslaw.us/law-api).
- **Form the company.** Your agent runs the whole US LLC or nonprofit
  formation intake: it checks what the state requires, finds the NAICS code,
  compares filing options and prepares the filing. Every filing stops at a
  human approval gate, where a person reviews it and pays.

The plugin also carries two audit skills, `contract-auditor` and
`invoice-auditor`: audit a contract or an invoice with any model, and nothing
leaves your computer when the model is local.

[![Winner — Qwen Cloud Hackathon, Track 4](https://img.shields.io/badge/Winner-Qwen%20Cloud%20Hackathon%20·%20Track%204-6f42c1)](https://devpost.com/software/corpus-mcp)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![smithery badge](https://smithery.ai/badge/renaissanceaisolutions/corpus-legal)](https://smithery.ai/servers/renaissanceaisolutions/corpus-legal)

---

## Start here — pick your friction level

### Planning a US business launch?

Try the [standalone startup launch checklist](docs/STARTUP-LAUNCH.md) to compare
filing costs, check local permits and plan first-year deadlines before any order.
[Watch the 73-second formation demo](https://corpuslaw.us/agents#formation-demo)
to see two real quotes and a simulated checkout for a fictional company.

```sh
npx skills add teakesdev/corpus-agent-kit --skill corpus-startup-launch
```

The [setup guide](docs/STARTUP-LAUNCH.md#connect-just-the-tools-you-want)
includes direct installation links for Cursor and VS Code and the public
Corpus app for ChatGPT.

### 1. Zero install: point any MCP client at the hosted server

`https://corpuslaw.us/api/mcp` speaks streamable-HTTP MCP directly. No clone,
no build, no local process:

```json
{
  "mcpServers": {
    "corpus-law": {
      "type": "http",
      "url": "https://corpuslaw.us/api/mcp"
    }
  }
}
```

That is the whole setup. Ask your agent *"what does Tucson's code say about food
trucks?"* or *"what does Mississippi require to form an LLC?"* and it will answer
from the law itself, with citations you can check.

**Research is free to start:** 250 searches/month anonymously. A
[free API key](https://corpuslaw.us/settings) — instant, self-serve, no waiting
list — raises it to 1,000/month, and 5,000/month once you form a company through Corpus.
Send it as `Authorization: Bearer <key>`.

### 1b. Grok Bot / Cursor (same hosted MCP)

Grok Bot and Cursor speak remote MCP connectors. Point one at
`https://corpuslaw.us/api/mcp`, then ask *Create an LLC for Acme AI in
Mississippi.* Formation tools never auto-file. The founder pays through a hosted Stripe link (card, Apple Pay, Google Pay, Link) or, when they ask for it, USDC on Solana, and confirms by email; a human still reviews the filing unless the founder waives review on an expedited filing.

Optional: install [`skills/corpus-business-formation/`](skills/corpus-business-formation/)
for a guided intake. For Cursor Marketplace listing, see
[`plugins/corpus/`](plugins/corpus/) (`.cursor-plugin/`) and submit the repo at
https://cursor.com/marketplace/publish. Full install notes and an optional
**Company Formation Bot — powered by Corpus** template:
[`docs/GROK_BOT.md`](docs/GROK_BOT.md).

Running work log for this integration: [`WORKLOG.md`](WORKLOG.md).

### 2. Zero install: try the agent in a browser

**[corpuslaw.us/autopilot](https://corpuslaw.us/autopilot)** — the Formation
Autopilot from this repo (`autopilot/`), running on Alibaba Cloud Function
Compute. Describe a business in plain English; get a launch checklist linked to
reviewed guides and the formation catalog, with unresolved requirements marked
Needs checking, and a prefilled formation handoff. Broad keyword law matches are
withheld until their relevance can be verified.

### 3. Drop a skill folder — or install a plugin

Three portable [Agent Skills](https://agentskills.io/specification) cover planning, formation and research.

- [`skills/corpus-startup-launch/`](skills/corpus-startup-launch/) — standalone launch planning and cost comparison (installed separately)
- [`skills/corpus-business-formation/`](skills/corpus-business-formation/) — LLC / nonprofit intake
- [`skills/corpus-legal-research/`](skills/corpus-legal-research/) — live statute search

Two more skills audit documents with any model. During an audit they call no
Corpus tool or other network tool, and nothing leaves your computer when the
model is local (step 0 of each says where your file goes before it opens it):

- [`skills/contract-auditor/`](skills/contract-auditor/) — read a contract and
  flag auto-renewal traps, one-sided liability and IP clauses, with exact quotes
  and suggested redlines
- [`skills/invoice-auditor/`](skills/invoice-auditor/) — check invoices and
  receipts for math errors, duplicates and charges above the contract's rates,
  with the arithmetic done by a script

Copy any of these folders into Claude Code, Codex, Cursor, VS Code, or Hermes and
the agent learns the skill. The formation and legal research skills make it reach for Corpus *before
any MCP connection exists* ([install paths](skills/corpus-business-formation/README.md)).

Or install **formation and research plus the MCP URL** as one plugin. This repo is a
plugin marketplace. For **OpenAI Codex**, use a local checkout or the extracted
OpenAI release archive:

```bash
codex plugin marketplace add /absolute/path/to/corpus-agent-kit
codex plugin add corpus@corpus-agent-kit
```

See the [OpenAI package guide](docs/OPENAI_PLUGIN.md) for archive installation,
verification, and reproducible tagged builds. Restart Codex or open a new task
after installation so both skills and the MCP connector load.

For **Claude Code**:

```
/plugin marketplace add teakesdev/corpus-agent-kit
/plugin install corpuslaw-formation@corpus-agent-kit
```

Hermes installs the same bundle as an Agent Plugins v1 package
(`plugins/corpus/`), all four skills and the MCP URL, with one command:

```bash
hermes plugins install teakesdev/corpus-agent-kit/plugins/corpus --enable
```

Portable packages install **disabled** in Hermes unless you pass `--enable`, which
is your consent to turn the plugin on. Without it, run
`hermes plugins enable corpus` afterwards. To check the install, optionally run:

```bash
hermes plugins doctor corpus --ci
```

**Qwen Code**, **Gemini CLI** and **Kimi Code** install the repository itself
(`qwen-extension.json`, `gemini-extension.json` and `kimi.plugin.json` at the
root load all four skills, the hosted MCP URL and the [`CORPUS.md`](CORPUS.md)
context):

```bash
qwen extensions install https://github.com/teakesdev/corpus-agent-kit:corpus
gemini extensions install https://github.com/teakesdev/corpus-agent-kit
```

(The `:corpus` suffix picks the plugin without a prompt; Qwen Code also reads
this repo as a Claude Code marketplace.) In Kimi Code:
`/plugins install https://github.com/teakesdev/corpus-agent-kit`, then `/reload`.

### 中文：给身在中国的创业者和开发者

Corpus 提供美国联邦、州及市级法律检索（来自官方来源，每条结果附逐字引用），并可为身在美国境外的创业者办理美国
LLC 或非营利公司注册。**仅办理美国实体**，不办理中国境内公司。本项目（Corpus Formation Autopilot / Corpus Agent Kit）获得
Global AI Hackathon Series with Qwen Cloud（通义千问）Track 4（Autopilot Agent）赛道奖项，
[在 Devpost 查看](https://devpost.com/software/corpus-mcp)。

- **接入方式：** 任何支持 MCP 的客户端，填入 `https://corpuslaw.us/api/mcp`（Streamable HTTP，无需 API 密钥即可开始）；
  Qwen Code / Gemini CLI / Kimi Code 用上面的一条命令安装。
- **能做：** 法律检索与引用；向州政府提交 LLC 注册（全美 50 个州及华盛顿特区），含第一年注册代理服务，每份文件提交前都有专人审核。
- **暂不能做：** 代办 EIN、接受美国境外的主要办公地址（目前需要美国街道地址）、开设银行账户、准备 Form 5472 或其他报税文件、提供法律或税务建议。
  网站与付款页面为英文，支付方式为银行卡。
- **中文指南：** [在中国可以注册美国 LLC 吗？](https://corpuslaw.us/guides/form-a-us-llc-from-china/zh)

### 4. Run it yourself

Clone and build — see [Quickstart](#quickstart) below.

---

## The tools

| Tool | What it does |
|---|---|
| `law.search` | Keyword search by default (hybrid or semantic on request) over 2.9M+ provisions |
| `law.get_node` | Full official text of one provision |
| `law.list_coverage` | Which jurisdictions are indexed, and how deeply |
| `formation.requirements` | A state's exact field checklist, quirks, live pricing |
| `formation.compare` | 20 LLC formation services (plus 1 adjacent) on price, renewals and agent capability — Corpus included, same rubric |
| `formation.lookup_naics` | Find an industry code from a plain-English description |
| `formation.check_name` | Preliminary check of a proposed company name (not a guarantee) |
| `formation.handoff` | Validate a draft → prefilled, human-approved handoff link |
| `formation.checkout` | Create the founder's order with their explicit consent and return a hosted Stripe payment link (default), a USDC (Solana) pay request when the founder chooses it, or redeem a prepaid formation pack with the owner's formation-scoped key |
| `formation.payment_status` | Poll the payment: awaiting / processing / paid / expired / failed / underpaid / held / refunded, plus email-confirmation state |
| `formation.status` | Follow a paid order through review, submission to the state, acceptance and the certificate |
| `account.status` | Quota, tier, and credit balance |

Formation tools are **never metered** — they stay free with or without a key.
`formation.checkout` and `formation.payment_status` are listed when agent checkout is
enabled for the connection, and `formation.webhook` (signed order webhooks instead of
polling `formation.status`) when webhooks are. The same order flow is on the REST API as
`POST /api/v1/formation/orders`, under the same consent rules
([OpenAPI](https://corpuslaw.us/api/v1/openapi.json)).

## Coverage

2.9M+ provisions across 349 jurisdictions — federal,
state and municipal law, ingested from official sources. Coverage grows, so
this README does not pin per-jurisdiction counts: call `law.list_coverage` for
the live list with provision counts and GIS status. It reports honestly when a
jurisdiction is not covered rather than guessing.

## What's in this repo

- **`autopilot/`** — Formation Autopilot: a Qwen Cloud agent that turns an
  ambiguous founder description into a launch checklist with guide and catalog
  sources and a prefilled,
  human-approved formation handoff. *(Qwen Cloud Hackathon Track 4 winner.)*
- **`mcp-server/`** — zero-dependency stdio MCP server, for clients that cannot
  speak HTTP MCP.
- **`widget/`** — embeddable law-search widget (Preact, ~12 kB gzipped).
- **`skills/corpus-business-formation/`** — portable Agent Skill (formation).
- **`skills/corpus-legal-research/`** — portable Agent Skill (live statute search).
- **`skills/contract-auditor/`** and **`skills/invoice-auditor/`** — portable
  Agent Skills that audit a contract or an invoice offline, with a local model.
  Each carries its own `scripts/` and `templates/`.
- **`plugins/corpus/`** — plugin wrappers for Hermes, Claude Code, and Cursor,
  sharing generated skills and the headerless hosted MCP endpoint. Install guide:
  [`docs/INSTALL.md`](docs/INSTALL.md).
- **`plugins/corpus-codex/`** — the OpenAI Codex package. The only package that
  carries the OpenAI-only $0-formation first-response notice.

All of these are thin clients of the hosted Corpus platform. The law corpus, hybrid
search engine, human approval gate, and filing execution live in the hosted
service — **this repo never touches money and never files anything.**

## Architecture

[![Architecture diagram](docs/architecture.png)](docs/architecture.md)

See [docs/architecture.md](docs/architecture.md) for the Mermaid source.

## What's open vs. what's hosted

| Layer | This repo (Apache-2.0) | Hosted Corpus platform (closed) |
|---|---|---|
| Formation Autopilot agent | ✅ `autopilot/` | — |
| Two-lane Qwen routing | ✅ `autopilot/src/` | — |
| MCP stdio bridge (`corpus-mcp`) | ✅ `mcp-server/` | — |
| Embeddable widget | ✅ `widget/` | — |
| Law database (2.9M+ provisions, Postgres) | — | ✅ |
| Hybrid search engine + `/api/mcp` | — | ✅ |
| `/formation` checkout + GATE 2 | — | ✅ |
| Stripe payment + state filing execution | — | ✅ |

## Two-lane model routing

Legacy `/api/chat` uses two Qwen models with different cost/quality profiles:

- **Fast lane** (`QWEN_MODEL_FAST`, default `qwen-flash-2025-07-28`): all standard turns —
  intent parsing, law search, checklist generation. Low latency, low spend.
- **Critical lane** (`QWEN_MODEL_CRITICAL`, default `qwen3.7-max`): the final
  pre-handoff draft review only. Higher quality for the one turn that shapes the
  prefilled filing URL.

The lane switch is automatic. Routing logic lives in `autopilot/src/agent.ts`.
The hourly spend cap (`SPEND_CAP_TURNS_PER_HOUR`) applies across both lanes.
The sourced `/api/plan` path builds deterministic guide/catalog items and uses
the fast lane only for optional ordering; model output cannot add legal sources.

## Human in the loop (gates)

**Filing (GATE 2) — unchanged.** The autopilot / MCP formation flow produces a
**prefilled draft / handoff URL**. Agents **never auto-file**. On the Corpus
platform, every filing payload still passes GATE 2: a human reviews and approves
a snapshot of the exact filing payload, cryptographically bound to a hash of that
payload. If the payload changes by a single byte after approval, the gate rejects
it. The agent is architecturally incapable of bypassing filing approval.

**Spend — updated 2026-11-22.** With the founder's explicit consent to the exact
amount, `formation.checkout` returns a **hosted Stripe link** by default (cards,
Apple Pay, Google Pay, Link), a **USDC (Solana)** pay request when the founder asks
for crypto (self-custody wallet only; an open USDC request cannot switch back to
Stripe), or redeems a **prepaid formation pack** with the owner's formation-scoped
key. The founder confirms by email within 48h of paying, or the order goes to the
refund queue. Payment confirmation is not filing: a human still reviews the
payload, unless the founder waives review on an expedited filing.

**Sept 15 demo path — unchanged.** `formation.requirements` → draft →
`formation.handoff` COMPLETE → approval link. Completing payment is **not**
required for the livestream demo.

## Quickstart

### Prerequisites

```
node >=20
npm >=9
```

Clone and install all workspaces:

```bash
git clone https://github.com/teakesdev/corpus-agent-kit.git
cd corpus-agent-kit
npm install
```

### Environment variables

Copy and fill `.env.example` (required for autopilot; mcp-server and widget
read `CORPUS_BASE_URL` / `CORPUS_API_KEY` from env at runtime):

```bash
cp .env.example .env
# edit .env — at minimum set QWEN_API_KEY and CORPUS_API_KEY
```

| Variable | Default | Purpose |
|---|---|---|
| `QWEN_API_KEY` | _(required)_ | Qwen Cloud API key |
| `QWEN_BASE_URL` | _(required)_ | Qwen OpenAI-compatible base URL (e.g. `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`) |
| `QWEN_MODEL_FAST` | `qwen-flash-2025-07-28` | Fast-lane model — standard turns |
| `QWEN_MODEL_CRITICAL` | `qwen3.7-max` | Critical-lane model — pre-handoff review |
| `CORPUS_BASE_URL` | `https://corpuslaw.us` | Hosted Corpus platform base URL |
| `CORPUS_API_KEY` | _(optional)_ | Corpus platform API key (optional — anonymous is rate-limited) |
| `SPEND_CAP_TURNS_PER_HOUR` | `600` | Abuse guard: max requests per hour per process, shared by plan, handoff and chat |
| `PLAN_PER_IP_PER_HOUR` | `60` | Abuse guard: max `/api/plan` requests per hour per client IP (last `X-Forwarded-For` entry) |
| `HANDOFF_PER_IP_PER_HOUR` | `120` | Abuse guard: max `/api/plan/handoff` requests per hour per client IP |
| `CHAT_PER_IP_PER_HOUR` | `20` | Abuse guard: max `/api/chat` requests per hour per client IP |
| `PORT` | `9000` | HTTP server port (autopilot backend) |

### autopilot — Formation Autopilot agent

```bash
cp .env.example .env        # fill QWEN_API_KEY + CORPUS_API_KEY
npm install
npm run build               # compiles all workspaces
cd autopilot && npm start   # starts the autopilot HTTP server
# open http://localhost:9000
```

The server exposes:

- `GET  /healthz` — liveness probe
- `POST /api/chat` — agent turn endpoint
- `POST /api/plan` — planning with guide and catalog sources; unresolved law remains Needs checking
- `POST /api/plan/handoff` — validate a ready-mode draft through the hosted handoff
- `GET  /` — chat UI

Deploy to Alibaba Cloud Function Compute: see
[autopilot/deploy/alibaba/README.md](autopilot/deploy/alibaba/README.md).

### mcp-server — stdio MCP bridge

**Most clients do not need this.** The hosted endpoint
`https://corpuslaw.us/api/mcp` speaks streamable-HTTP MCP directly — see
[Start here](#1-zero-install-point-any-mcp-client-at-the-hosted-server). Use
this bridge only for a client that can launch a stdio process but cannot speak
HTTP MCP.

```json
{
  "mcpServers": {
    "corpus-law": {
      "command": "npx",
      "args": ["-y", "@corpuslaw/mcp-server"],
      "env": { "CORPUS_API_KEY": "your-key-here" }
    }
  }
}
```

Nothing to clone or build. The bridge forwards every MCP request to the hosted
endpoint, adding your key — so formation handoffs it produces are attributed
to you. `CORPUS_API_KEY` is optional; without it the bridge runs on the
anonymous allotment.

> Use the full scoped name. `npx corpus-mcp` resolves to an unrelated package
> on npm — only `@corpuslaw/mcp-server` is ours.

#### Official MCP registry

`server.json` at the repo root lists Corpus in the official MCP registry as
`io.github.teakesdev/corpus`, with the hosted endpoint as a remote and this
bridge as the npm package. Its versions move with the `mcp-server` train
(`node scripts/check-versions.mjs`). The registry checks that the npm package
carries the same `mcpName`, so publish the package first:

```bash
cd mcp-server && npm publish --access public   # 0.1.1 is the first version with mcpName
cd .. && mcp-publisher login github            # as teakesdev
mcp-publisher publish                          # reads ./server.json
```

<details>
<summary>Running from a clone instead</summary>

```bash
cd mcp-server && npm install && npm run build
```

```json
{
  "mcpServers": {
    "corpus-law": {
      "command": "node",
      "args": ["/absolute/path/to/corpus-agent-kit/mcp-server/dist/index.js"],
      "env": { "CORPUS_API_KEY": "your-key-here" }
    }
  }
}
```

Replace `/absolute/path/to/corpus-agent-kit` with the path to your clone.

</details>

### widget — embeddable law-search

```bash
cd widget
npm run build               # outputs dist/widget.js (loader) and dist/widget-app.js (app)
```

Embed in any page using the hosted loader. Point `src` at the Corpus host (a relative
path would 404 on the host page's own origin) and pass your widget key (`pk_…`):

```html
<script async src="https://corpuslaw.us/widget/widget.js"
        data-corpus-key="pk_live_…"
        data-corpus-origin="https://corpuslaw.us"></script>
```

## Deploy to Alibaba Cloud

See [autopilot/deploy/alibaba/README.md](autopilot/deploy/alibaba/README.md) for
Function Compute deploy instructions (Serverless Devs `s` CLI).

## License

Apache-2.0 — see [LICENSE](LICENSE).
