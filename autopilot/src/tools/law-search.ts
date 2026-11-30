/** Thin client of the hosted Corpus MCP endpoint (anonymous, rate-limited). */
let rpcId = 0;

export function corpusBase(): string {
  return (process.env.CORPUS_BASE_URL || "https://corpuslaw.us").replace(/\/$/, "");
}

/** `_meta` key the hosted MCP route puts on a tool call that a quota or rate limit refused. */
const REFUSAL_META_KEY = "us.corpuslaw/refusal";

const unavailable = (reason: string) =>
  `Law search is temporarily unavailable (${reason}). Continue the intake and note that citations are pending.`;

export async function searchLaw(query: string, jurisdiction?: string): Promise<string> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (process.env.CORPUS_API_KEY) headers.Authorization = `Bearer ${process.env.CORPUS_API_KEY}`;
  try {
    const res = await fetch(`${corpusBase()}/api/mcp`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        jsonrpc: "2.0",
        id: ++rpcId,
        method: "tools/call",
        params: { name: "law.search", arguments: { query, ...(jurisdiction ? { jurisdiction } : {}), limit: 6 } },
      }),
    });
    if (!res.ok) return unavailable(`HTTP ${res.status}`);
    const json: any = await res.json();
    if (json.error) return unavailable(json.error.message);
    const parts: string[] = (json.result?.content ?? [])
      .filter((c: any) => c.type === "text")
      .map((c: any) => c.text);
    // A quota or rate-limit refusal is a tool RESULT (isError: true, the old JSON-RPC code in _meta) on a hosted
    // deployment that has the Corpus change of 2026-11-29, and a JSON-RPC error on one that does not. Its text is
    // written for an agent whose user can make an API key; this model is mid-intake with a founder who cannot, so
    // both shapes degrade the same way.
    // Any other tool error (an unknown jurisdiction, say) passes through: the model can correct its own call.
    if (json.result?.isError === true && json.result?._meta?.[REFUSAL_META_KEY]) return unavailable(parts.join("\n"));
    return parts.join("\n") || "No results found for that query.";
  } catch (err) {
    return unavailable((err as Error).message);
  }
}
