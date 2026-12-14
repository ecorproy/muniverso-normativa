// Muniverso · cerebro: vectores de EmbeddingGemma 2 (Cloudflare Workers AI, 256 dimensiones) para documentos y fragmentos.
// Solo con la cabecera x-prueba (muniverso_config.token_prueba_cerebro). Cuerpo: {"items": [{"ruta", "orden"?, "ini"?, "fin"?, "titulo", "texto"}]}; con ini y fin crea el fragmento.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "Content-Type": "application/json" } });
function igual(a: string, b: string) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }

export function credencialesCloudflare(): { cuenta: string; token: string }[] {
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
let buena = -1;
export async function vectoresGemma(textos: string[]): Promise<number[][]> {
  const cs = credencialesCloudflare();
  const orden = buena >= 0 ? [buena, ...cs.keys()].filter((v, i, a) => a.indexOf(v) === i) : [...cs.keys()];
  let ultimo = "";
  for (const i of orden) {
    const { cuenta, token } = cs[i];
    const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${cuenta}/ai/run/@cf/google/embeddinggemma-2`, { method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ input: textos, dimensions: 256 }), signal: AbortSignal.timeout(60_000) });
    const j = await r.json().catch(() => ({}));
    const d = j?.result?.data ?? j?.data;
    if (r.ok && Array.isArray(d) && d.length === textos.length) { buena = i; return d.map((x: any) => x.embedding ?? x); }
    ultimo = `${r.status} ${j?.errors?.[0]?.message ?? ""}`;
  }
  throw new Error("Cloudflare: " + ultimo);
}

export function servir() { Deno.serve(async (req) => {
  const { data } = await admin.from("muniverso_config").select("valor").eq("clave", "token_prueba_cerebro").maybeSingle();
  const p = req.headers.get("x-prueba") ?? "";
  if (!data?.valor || !igual(p, data.valor)) return json({ error: "Acceso no autorizado" }, 401);
  const cuerpo = await req.json();
  if (cuerpo.tabla === "ingestar") {
    // Documentos nuevos o cambiados del acervo: metadatos, extracto e índice de palabras (sin vectores).
    const filas = cuerpo.items;
    if (!Array.isArray(filas) || filas.length === 0 || filas.length > 40) return json({ error: "items: de 1 a 40" }, 400);
    const r = await admin.rpc("cerebro_ingestar", { filas });
    return r.error ? json({ error: r.error.message }, 500) : json({ escritos: r.data });
  }
  if (cuerpo.tabla === "subtemas") {
    // Subtemas de las líneas jurisprudenciales: [{archivo, n, titulo, texto, rutas}] (hasta 50).
    const ss = cuerpo.items;
    if (!Array.isArray(ss) || ss.length === 0 || ss.length > 50) return json({ error: "items: de 1 a 50" }, 400);
    try {
      const vs = await vectoresGemma(ss.map((x: any) => `title: ${String(x.titulo).slice(0, 200)} | text: ${String(x.texto).slice(0, 6000)}`));
      const r = await admin.rpc("cerebro_poner_subtemas", { lote: ss.map((x: any, i: number) => ({ ...x, e: JSON.stringify(vs[i].map((v) => +v.toFixed(5))) })) });
      return r.error ? json({ error: r.error.message }, 500) : json({ escritos: r.data });
    } catch (e) { return json({ error: String(e) }, 502); }
  }
  const { items } = cuerpo;
  if (!Array.isArray(items) || items.length === 0 || items.length > 100) return json({ error: "items: de 1 a 100" }, 400);
  const textos = items.map((x: any) => `title: ${String(x.titulo || "none").slice(0, 200)} | text: ${String(x.texto).slice(0, 6000)}`);
  try {
    const vs = await vectoresGemma(textos);
    const lote = items.map((x: any, i: number) => ({ ruta: x.ruta, orden: x.orden ?? null, ini: x.ini ?? null, fin: x.fin ?? null, e: JSON.stringify(vs[i].map((v) => +v.toFixed(5))) }));
    const r = await admin.rpc("cerebro_poner_emb2", { lote });
    if (r.error) return json({ error: r.error.message }, 500);
    return json({ escritos: r.data });
  } catch (e) { return json({ error: String(e) }, 502); }
}); }
