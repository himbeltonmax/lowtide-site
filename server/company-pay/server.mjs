// Company checkout on lowtide.eu/bedrijven + /companies (max 12-16: "direct afrekenen op de bedrijvenpagina").
// Standalone Node 22 server (no packages, no database). Runs on Render (max 12-16: "geen supabase, simpel houden").
// Lives in the public site repo so Render can deploy it (Render has no access to the private app repo). No secrets here.
//
// POST /checkout  {plan, seats, company, email, invoice, lang}  → {url}  (Mollie Checkout; amount is computed HERE)
// GET  /status?id=tr_…                                         → {status} (for betaald.html, status only)
// POST /webhook   (Mollie, form body id=tr_…)                  → asks Mollie for the payment; optional mail to max
//
// GET  /health → ok (the company page pings this on load, so a sleeping free Render instance wakes up in time)
//
// Secrets (Render env): MOLLIE_API_KEY (test_… first, then live_…). Optional: RESEND_API_KEY + MAIL_FROM + NOTIFY_TO for a
// "betaald" mail; without them max sees payments in the Mollie dashboard (and Mollie's own payment mails).
// Invoices stay in SnelStart (max 11-11): a Mollie payment is not an invoice.

import { createServer } from "node:http";

const env = (k) => process.env[k] || undefined;
const SITE = "https://lowtide.eu";
const PRICE_CENTS = { month: 449, year: 249 }; // per person per month, excl. btw (same as the page)
const MONTHS = { month: 1, year: 12 };
const MIN = 5, MAX = 10000, VAT = 0.21;
const EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const ORIGINS = new Set([SITE, "https://www.lowtide.eu", "https://himbeltonmax.github.io"]);

const cors = (req) => {
  const o = req.headers.get("origin") ?? "";
  return { "access-control-allow-origin": ORIGINS.has(o) ? o : SITE, "access-control-allow-methods": "GET, POST, OPTIONS",
           "access-control-allow-headers": "content-type", "vary": "origin" };
};
const json = (req, body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { ...cors(req), "content-type": "application/json" } });

async function mollie(path, init = {}) {
  const r = await fetch(`https://api.mollie.com/v2/${path}`, { ...init, headers: {
    authorization: `Bearer ${env("MOLLIE_API_KEY")}`, "content-type": "application/json" } });
  const d = await r.json();
  if (!r.ok) throw new Error(`mollie ${r.status}: ${d?.detail ?? ""}`);
  return d;
}

const value = (cents) => (cents / 100).toFixed(2);
const clean = (s, n = 120) => String(s ?? "").replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n);

export function amount(plan, seats) {
  const net = PRICE_CENTS[plan] * seats * MONTHS[plan];
  const vat = Math.round(net * VAT);
  return { net, vat, total: net + vat };
}

async function checkout(req) {
  if (!env("MOLLIE_API_KEY")) return json(req, { error: "not_configured" }, 503);
  const b = await req.json().catch(() => ({}));
  const plan = b.plan === "year" ? "year" : b.plan === "month" ? "month" : null;
  const seats = Math.floor(Number(b.seats));
  const company = clean(b.company), email = clean(b.email, 200), invoice = clean(b.invoice, 200);
  const en = b.lang === "en";
  if (!plan) return json(req, { error: "plan" }, 400);
  if (!(seats >= MIN && seats <= MAX)) return json(req, { error: "seats" }, 400);
  if (!company) return json(req, { error: "company" }, 400);
  if (!EMAIL.test(email)) return json(req, { error: "email" }, 400);
  if (invoice && !EMAIL.test(invoice)) return json(req, { error: "invoice" }, 400);
  const a = amount(plan, seats);
  const period = plan === "year" ? (en ? "1 year" : "1 jaar") : (en ? "1 month" : "1 maand");
  // Public URL of this server (Mollie calls /webhook on it). Render: RENDER_EXTERNAL_URL is set automatically.
  const base = env("SELF_URL") ?? env("RENDER_EXTERNAL_URL") ?? new URL(req.url).origin;
  const page = `${SITE}/betaald${en ? "?lang=en&" : "?"}`;
  const p = await mollie("payments", { method: "POST", body: JSON.stringify({
    amount: { currency: "EUR", value: value(a.total) },
    description: `Lowtide ${seats} ${en ? "accounts" : "accounts"}, ${period} - ${company}`.slice(0, 255),
    redirectUrl: page, webhookUrl: `${base}/webhook`, locale: en ? "en_US" : "nl_NL",
    metadata: { company, email, invoice: invoice || email, plan, seats, net: value(a.net), vat: value(a.vat) },
  }) });
  // Now we know the id: put it in the return link, so betaald.html can show paid / not paid.
  await mollie(`payments/${p.id}`, { method: "PATCH", body: JSON.stringify({ redirectUrl: `${page}id=${p.id}` }) }).catch(() => {});
  return json(req, { url: p._links.checkout.href });
}

async function status(req) {
  const id = new URL(req.url).searchParams.get("id") ?? "";
  if (!/^tr_[A-Za-z0-9]{4,40}$/.test(id)) return json(req, { error: "id" }, 400);
  const p = await mollie(`payments/${id}`);
  return json(req, { status: p.status });
}

async function webhook(req) {
  const id = new URLSearchParams(await req.text()).get("id") ?? "";
  if (!/^tr_[A-Za-z0-9]{4,40}$/.test(id)) return new Response("no id", { status: 400 });
  const p = await mollie(`payments/${id}`); // never trust the call itself
  const key = env("RESEND_API_KEY"), to = env("NOTIFY_TO");
  if (p.status === "paid" && key && to) {
    const m = p.metadata ?? {};
    await fetch("https://api.resend.com/emails", { method: "POST",
      headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
      body: JSON.stringify({ from: env("MAIL_FROM") ?? "Lowtide <hallo@lowtide.eu>", to,
        subject: `Betaald: ${m.company} € ${p.amount.value} - maak factuur in SnelStart`,
        text: `Mollie ${p.id}, ${p.paidAt}\n\nBedrijf: ${m.company}\nContact: ${m.email}\nFactuurmail: ${m.invoice}\n` +
          `Plan: ${m.plan === "year" ? "jaarlijks" : "maandelijks"}, ${m.seats} accounts\n` +
          `Excl. btw: € ${m.net}\nBtw 21%: € ${m.vat}\nTotaal (betaald): € ${p.amount.value}\n` }) }).catch(() => {});
  }
  return new Response("ok");
}

async function handle(req) {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors(req) });
  const path = new URL(req.url).pathname;
  try {
    if (req.method === "GET" && path === "/health") return json(req, { ok: true });
    if (req.method === "POST" && path === "/checkout") return await checkout(req);
    if (req.method === "GET" && path === "/status") return await status(req);
    if (req.method === "POST" && path === "/webhook") return await webhook(req);
    return json(req, { error: "not found" }, 404);
  } catch (e) {
    console.error(e);
    return json(req, { error: "server" }, 502);
  }
}

// Node http → web Request/Response (Node 22 has fetch, Request, Response built in).
createServer(async (req, res) => {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const body = chunks.length ? Buffer.concat(chunks) : undefined;
  const url = `https://${req.headers.host ?? "localhost"}${req.url}`;
  const r = await handle(new Request(url, { method: req.method, headers: req.headers,
    body: req.method === "GET" || req.method === "HEAD" ? undefined : body }));
  res.writeHead(r.status, Object.fromEntries(r.headers));
  res.end(Buffer.from(await r.arrayBuffer()));
}).listen(Number(process.env.PORT ?? 10000));
