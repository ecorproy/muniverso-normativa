// Búsqueda directa en el acervo, sin modelo que redacte: palabras + significado de los pasajes (cerebro_buscar_v5).
// Exige la clave pública del proyecto (verify_jwt) y tiene cupo propio: 100 búsquedas al día por red y 1.500 en total.
// POST {"consulta", "cuantos"?: 1-30, "fuente"?} o GET ?consulta=…&cuantos=…&fuente=…
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type" };
const json = (o: unknown, status = 200) => Response.json(o, { status, headers: cors });

function credenciales(): { cuenta: string; token: string }[] {
  const crudo = Object.entries(Deno.env.toObject()).filter(([k]) => /^cloudflare/i.test(k)).map(([, v]) => v).join(",");
  const piezas = crudo.split(/[,\n\s]+/).map((s) => s.replace(/^["'{]+|["'},;]+$/g, "").trim()).filter(Boolean);
  let cuenta = Deno.env.get("CLOUDFLARE_ACCOUNT_ID") || "031e911f46a02c6e8a3b55a463391782"; const out: { cuenta: string; token: string }[] = [];
  for (const c of piezas) {
    if (/^[0-9a-f]{32}$/i.test(c)) { cuenta = c; continue; }
    const m = c.match(/^([0-9a-f]{32}):(.+)$/i);
    if (m) out.push({ cuenta: m[1], token: m[2] }); else if (c.length >= 30 && !/^https?:/i.test(c)) out.push({ cuenta, token: c });
  }
  return out.map((x) => ({ ...x, cuenta: x.cuenta || cuenta }));
}
async function vectorDe(q: string): Promise<number[] | null> {
  for (const { cuenta, token } of credenciales()) {
    try {
      const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${cuenta}/ai/run/@cf/google/embeddinggemma-2`, { method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({ input: ["task: search result | query: " + q], dimensions: 256 }), signal: AbortSignal.timeout(15_000) });
      const j = await r.json(); const d = j?.result?.data ?? j?.data;
      if (r.ok && Array.isArray(d) && d.length === 1) return d[0].embedding ?? d[0];
    } catch { /* siguiente credencial */ }
  }
  return null;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  let b: any;
  try { b = req.method === "POST" ? await req.json() : Object.fromEntries(new URL(req.url).searchParams); } catch { return json({ error: "cuerpo inválido" }, 400); }
  const q = String(b?.consulta ?? "").trim().slice(0, 500);
  if (q.length < 3) return json({ error: "consulta muy corta" }, 400);
  const cuantos = Math.min(Math.max(Math.trunc(Number(b?.cuantos)) || 10, 1), 30);
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || "sin-ip";
  const cupo = await admin.rpc("cerebro_cupo_buscar", { p_ip: ip });
  if (cupo.error) return json({ error: "servicio no disponible" }, 503);
  if (!cupo.data) return json({ error: "Se alcanzó el límite diario de búsquedas." }, 429);
  const v = await vectorDe(q);
  // Pesos medidos el 22-12-2026 con banco3.json: palabras 1, documento 0, pasajes 1,6.
  const { data, error } = await admin.rpc("cerebro_buscar_v5", { consulta: q, frases: null, consulta_emb: v ? JSON.stringify(v) : null, cuantos,
    solo_fuente: b?.fuente ? String(b.fuente).slice(0, 120) : null, pt: 1, ps: 0, pf: 1.6, nfrag: 1000 });
  if (error) { console.error(error.message); return json({ error: "La búsqueda falló. Intente de nuevo." }, 500); }
  const resultados = (data ?? []).map((r: any) => ({ ...r, texto_completo: "https://github.com/ecorproy/muniverso-normativa/blob/main/" + r.ruta.split("/").map(encodeURIComponent).join("/") }));
  return json({ consulta: q, modo_sentido: v ? "vector de la consulta" : "vecinos de los mejores resultados", resultados });
});
