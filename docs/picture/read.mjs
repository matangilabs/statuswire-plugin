// Run: node docs/picture/read.mjs   (asks the live server and writes data.json, which make.mjs draws)
import { writeFileSync } from "node:fs";

const BASE = "https://feeds.statuswire.foo";
const ask = async (name, args) => {
  const res = await fetch(`${BASE}/mcp`, {
    method: "POST",
    headers: { "content-type": "application/json", accept: "application/json, text/event-stream" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } }),
  });
  const text = await res.text();
  return JSON.parse(text.startsWith("{") ? text : text.split("data:")[1]).result.structuredContent;
};

const checkout = await ask("current_problems", { ids: ["stripe", "twilio", "aws"] });
const project = await ask("current_problems", { ids: ["stripe", "openai", "github", "vercel"] });
const { vendors } = await (await fetch(`${BASE}/v1/vendors.json`)).json();
const categories = {};
for (const v of vendors) categories[v.category] = (categories[v.category] ?? 0) + 1;

const open = (r) => r.problems.map((p) => ({ id: p.id, state: p.state, open: (p.open ?? []).map((e) => e.title), planned: (p.planned ?? []).length }));
const data = { at: checkout.at, checkout: open(checkout), project: open(project), total: vendors.length, categories };
writeFileSync(new URL("data.json", import.meta.url), JSON.stringify(data, null, 2) + "\n");
console.log(data);
