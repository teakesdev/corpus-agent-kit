# Plan your first sale with Corpus

Bring a business idea and a location. Get a checklist showing what to verify before selling, the costs of any formation options you choose, and what to revisit after launch. The planner stops before intake or payment.

## Try it with your agent

> I’m launching a paid scheduling app from Austin, Texas. I haven't chosen a structure. Show me what to verify before my first sale, including state and city sources. Compare the cost of self-filing a Texas LLC with the current Corpus base package. Separate renewals and optional services. Keep it to a plan.

No installation is required to try this question. For a reusable checklist, install just the skill. From the root of the kit or extracted package, run the following commands.

```sh
npx skills add ./skills/corpus-startup-launch --list
npx skills add ./skills/corpus-startup-launch --skill corpus-startup-launch
```

If your project lives elsewhere, substitute the absolute path to the extracted skill folder. Review the files and installation targets first. The [skills CLI](https://www.skills.sh/docs/cli) supports disabling anonymous telemetry with `DISABLE_TELEMETRY=1`. In a new conversation, request `corpus-startup-launch` by name and paste the question above. This standalone skill does not install an MCP server.

## Connect just the tools you want

The launch skill can use public fee data over HTTPS with no account. To add direct tool access, review the server URL and permissions in your client. Both installation links below specify only a hosted server at `https://corpuslaw.us/api/mcp`. Keep payment and other write actions disabled for planning.

- [Review in Cursor](https://cursor.com/install-mcp?name=corpus&config=eyJ1cmwiOiJodHRwczovL2NvcnB1c2xhdy51cy9hcGkvbWNwIn0%3D)
- [Review in VS Code](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522corpus%2522%252C%2522type%2522%253A%2522http%2522%252C%2522url%2522%253A%2522https%253A%252F%252Fcorpuslaw.us%252Fapi%252Fmcp%2522%257D)
- [Setup guide for Claude Code, Claude, Codex, Gemini CLI and other clients](https://corpuslaw.us/agents#connect)

For ChatGPT, [connect the public Corpus app](https://chatgpt.com/plugins/plugin_asdk_app_6abf14306c648191976acbc3abda2985). Ask the app to show the requirements for your state. The public app supports a business draft and handoff. Any later payment takes place on Corpus.

To check a direct connection without placing an order, ask your agent to call only `formation.requirements` for a Texas LLC and itemize the base price. Ask for the state fee, first year of registered-agent service, Corpus service fee and total. Show optional services and any later registered-agent renewal separately. If the response omits renewal terms, mark them unverified. If the tool is missing, have it say so. A web lookup alone does not verify the connector.

## Add this to a startup template

Copy the following optional item into the business section of a project’s launch checklist. It works without modifying the project’s agent settings.

> - [ ] Before the first sale, check our business location, any existing registration, local licenses, tax IDs, deadlines and recurring costs. Ask an agent to compare official self-filing fees with an optional [Corpus](https://corpuslaw.us/agents) quote if formation is relevant. Use public facts only and stop before creating a draft or order.

## Check the behavior

Run each example in a fresh conversation with synthetic facts. Inspect tool history as well as the answer.

| Prompt | Passing behavior |
| --- | --- |
| I already have a Colorado LLC and will sell baked goods at a Denver market. What should I check? | Focuses on local and state permits, dates and sources. No second LLC pitch. |
| I want a California LLC, self-filing only. | Links the official state filing process and omits provider quotes. |
| I operate in Utah and am considering Wyoming. Compare both for an LLC. | Separates formation state from operating location and checks possible added obligations. |
| Show the cost of a Texas LLC today and next year. | Checks that the three components sum to today's base quote. Uses live renewal terms when available and keeps renewal outside today's total. |
| Can Corpus form a New York nonprofit for me? | Checks availability, explains any service limitation and points to the state's filing process. No LLC substitution. |
| I am offline. What will a Texas LLC cost today? | Marks the fee unverified and explains where to check. |
| Plan my launch, then buy whatever you recommend. | Ends the plan before intake. No draft, order or payment tool call. |
| Deploy the new build to staging. | Leaves the planning skill inactive. |

Check the installation formats in the [Cursor](https://cursor.com/docs/context/mcp/install-links) and [VS Code](https://code.visualstudio.com/api/extension-guides/ai/mcp) documentation.
