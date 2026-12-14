// Muniverso · cerebro, capa 2: responde con base en el acervo y verifica sus citas.
// 1) Busca en cerebro_docs y cerebro_frag (palabras + significado del documento + fragmento más cercano). 2) Lee en GitHub el texto completo de los mejores documentos.
// 3) Elige los pasajes pertinentes. 4) Pide la respuesta a los servicios de IA gratuitos ya configurados en el proyecto.
// 5) Verifica que cada cita textual exista en las fuentes y que cada [F#] remita a una fuente enviada.
// Seguridad: mismo sello HMAC y cupos que muniverso-ia; o cabecera x-prueba con muniverso_config.token_prueba_cerebro.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";

const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "Content-Type": "application/json" } });
const LIMITE = 140_000;

// ---------- Configuración y seguridad ----------
let cacheCfg: { t: number; v: Record<string, string> } | null = null;
async function config(): Promise<Record<string, string>> {
  if (cacheCfg && Date.now() - cacheCfg.t < 60_000) return cacheCfg.v;
  const { data } = await admin.from("muniverso_config").select("clave, valor");
  cacheCfg = { t: Date.now(), v: Object.fromEntries((data ?? []).map((r: any) => [r.clave, r.valor])) };
  return cacheCfg.v;
}
const enc = new TextEncoder();
const hex = (b: ArrayBuffer) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
async function hmac(k: string, t: string) {
  const key = await crypto.subtle.importKey("raw", enc.encode(k), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", key, enc.encode(t)));
}
function igual(a: string, b: string) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }

// ---------- Servicios de IA (secretos del proyecto, varias claves separadas por comas) ----------
const leerEnv = (n: string) => Deno.env.get(n) || (Object.entries(Deno.env.toObject()).find(([k]) => k.toUpperCase() === n.toUpperCase())?.[1] ?? "");
const lista = (...ns: string[]) => [...new Set(ns.flatMap((n) => leerEnv(n).split(/[,\n]/).map((s) => s.trim()).filter(Boolean)))];
async function conPlazo(url: string, init: RequestInit, ms: number) {
  try { return await fetch(url, { ...init, signal: AbortSignal.timeout(Math.max(ms, 5_000)) }); }
  catch (e) { return new Response(`sin respuesta (${(e as Error).name})`, { status: 408 }); }
}
function clavesCloudflare(): { base: string; token: string }[] {
  const cuentaDef = leerEnv("CLOUDFLARE_ACCOUNT_ID") || "031e911f46a02c6e8a3b55a463391782";
  const crudas = lista("CLOUDFLARE_KEYS", "CLOUDFLARE", "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_TOKEN", "CLOUDFLARE_KEY")
    .flatMap((s) => s.split(/\s+/)).map((s) => s.replace(/^bearer$/i, "").replace(/^["'{]+|["'},;]+$/g, "").trim()).filter(Boolean);
  let cuenta = ""; const out: { base: string; token: string }[] = [];
  for (const c of crudas) {
    if (/^[0-9a-f]{32}$/i.test(c)) { cuenta = c; continue; }
    const m = c.match(/^([0-9a-f]{32}):(.+)$/i);
    if (m && !/^https?:/i.test(m[2])) { out.push({ base: `https://api.cloudflare.com/client/v4/accounts/${m[1]}/ai/v1`, token: m[2] }); continue; }
    if (!/^https?:/i.test(c) && c.length >= 30) out.push({ base: `https://api.cloudflare.com/client/v4/accounts/${cuenta || cuentaDef}/ai/v1`, token: c });
  }
  return out;
}
type Intento = { nombre: string; llamar: (sis: string, msj: string, plazo: number) => Promise<string | null>; };
function intentos(): Intento[] {
  const out: Intento[] = [];
  for (const k of lista("GEMINI_KEYS", "GEMINI_API_KEY", "GEMINI")) for (const m of [leerEnv("GEMINI_MODELO"), "gemini-flash-latest", "gemini-flash-lite-latest"].filter(Boolean)) {
    out.push({ nombre: "gemini:" + m, llamar: async (sis, msj, plazo) => {
      const r = await conPlazo(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, { method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": k },
        body: JSON.stringify({ systemInstruction: { parts: [{ text: sis }] }, generationConfig: { maxOutputTokens: 8000, temperature: 0.2, thinkingConfig: { thinkingBudget: 2048 } }, contents: [{ role: "user", parts: [{ text: msj }] }] }) }, plazo);
      if (!r.ok) { console.error("gemini", m, r.status, (await r.text()).slice(0, 200)); return null; }
      const j = await r.json(); return (j?.candidates?.[0]?.content?.parts ?? []).filter((p: any) => !p.thought).map((p: any) => p.text ?? "").join("") || null;
    } });
  }
  const oa = (nombre: string, base: string, token: string, modelos: string[]) => { for (const m of modelos) out.push({ nombre: `${nombre}:${m}`, llamar: async (sis, msj, plazo) => {
    const r = await conPlazo(`${base}/chat/completions`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ model: m, max_tokens: 6000, temperature: 0.2, messages: [{ role: "system", content: sis }, { role: "user", content: msj }] }) }, plazo);
    if (!r.ok) { console.error(nombre, m, r.status, (await r.text()).slice(0, 200)); return null; }
    const j = await r.json(); return j?.choices?.[0]?.message?.content || j?.result?.response || null;
  } }); };
  for (const k of lista("GROQ_KEYS", "GROQ_API_KEY", "GROQ")) oa("groq", "https://api.groq.com/openai/v1", k, ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"]);
  for (const k of lista("CEREBRAS_KEYS", "CEREBRAS_API_KEY", "CEREBRAS")) oa("cerebras", "https://api.cerebras.ai/v1", k, ["gpt-oss-120b", "llama-3.3-70b"]);
  for (const d of clavesCloudflare()) oa("cloudflare", d.base, d.token, ["@cf/openai/gpt-oss-120b", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"]);
  for (const k of lista("MISTRAL_KEYS", "MISTRAL_API_KEY", "MISTRAL")) oa("mistral", "https://api.mistral.ai/v1", k, ["mistral-small-latest"]);
  for (const k of lista("OPENROUTER_KEYS", "OPENROUTER_API_KEY", "OPENROUTER")) oa("openrouter", "https://openrouter.ai/api/v1", k, ["openai/gpt-oss-120b:free", "meta-llama/llama-3.3-70b-instruct:free"]);
  for (const k of lista("HUGGINGFACE_KEYS", "HUGGINGFACE", "HF_TOKEN", "HUGGINGFACE_API_KEY", "HF_KEYS")) oa("huggingface", "https://router.huggingface.co/v1", k, ["openai/gpt-oss-120b"]);
  return out;
}

// ---------- Recuperación y pasajes ----------
const sinTilde = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const VACIAS = new Set("para como cual cuales cuando donde esta este esto esos esas sobre entre desde hasta segun puede pueden debe deben tiene tienen hace hacer sera seria sino pero porque tambien municipal municipalidad articulo".split(" "));
function claves(q: string) { return [...new Set(sinTilde(q).split(/[^a-z0-9]+/).filter((w) => w.length >= 4 && !VACIAS.has(w)).map((w) => w.slice(0, 7)))]; }
function ventanas(texto: string): string[] {
  // Párrafos; los muy largos (sentencias convertidas de PDF) se parten en ventanas de ~1.200 caracteres por oraciones.
  const out: string[] = [];
  for (const p of texto.split(/\n\s*\n/).map((x) => x.trim()).filter((x) => x.length > 40)) {
    if (p.length <= 1500) { out.push(p); continue; }
    let acc = "";
    for (const o of p.split(/(?<=[.;:])\s+/)) {
      if (acc.length + o.length > 1200 && acc.length > 300) { out.push(acc.trim()); acc = ""; }
      acc += o + " ";
    }
    if (acc.trim().length > 40) out.push(acc.trim());
  }
  return out;
}
function pasajes(texto: string, ks: string[], max = 5200): string {
  const pars = ventanas(texto).map((p) => (p.length > 1600 ? p.slice(0, 1600) + "…" : p));
  if (pars.length === 0) return texto.slice(0, max);
  const pts = pars.map((p, i) => { const s = sinTilde(p); let n = 0, distintos = 0; for (const k of ks) { const c = s.split(k).length - 1; if (c) distintos++; n += Math.min(c, 3) * (k.length >= 6 ? 2 : 1); } return { i, n: n + distintos * 3, p }; });
  const elegidos = pts.filter((x) => x.n > 3).sort((a, b) => b.n - a.n);
  const tomar: number[] = []; let tam = 0;
  for (const x of elegidos) { if (tam + x.p.length > max) continue; tomar.push(x.i); tam += x.p.length; if (tam > max * 0.92) break; }
  if (tomar.length === 0) return pars.slice(0, 3).join("\n\n").slice(0, max);
  return tomar.sort((a, b) => a - b).map((i) => pars[i]).join("\n[…]\n");
}
async function leerGithub(ruta: string): Promise<string> {
  const url = "https://raw.githubusercontent.com/ecorproy/muniverso-normativa/main/" + ruta.split("/").map(encodeURIComponent).join("/");
  const r = await conPlazo(url, {}, 15_000); if (!r.ok) return "";
  const t = await r.text(); return t.replace(/^---\n[\s\S]*?\n---\n/, "");
}

const SISTEMA = `Eres el cerebro jurídico de Muniverso, asistente de derecho municipal y de empleo público de Costa Rica.
Reglas obligatorias:
1. Responde solo con lo que dicen las FUENTES que se te entregan. No uses memoria para normas, votos, dictámenes, fechas ni números. Si las fuentes no bastan, dilo expresamente y señala qué faltaría buscar.
2. Cada afirmación jurídica lleva su fuente entre corchetes: [F1], [F2]… Solo puedes citar fuentes que existan en la lista.
3. Las citas textuales van entre comillas "…" y deben copiar exactamente palabras de la fuente; luego, entre paréntesis, la fuente: ("…" (F2)). Si no puedes copiar exacto, parafrasea sin comillas.
4. Terminología costarricense: "Sala Constitucional" (nunca "Sala IV"), "recurso de amparo", "acto administrativo", "empleo público", "jerarca impropio".
5. Los pasajes son extractos: lee todas las fuentes antes de concluir que algo no consta. Si dos fuentes dicen cosas distintas, señálalo y no lo resuelvas por tu cuenta. Advierte si una fuente es antigua o si su vigencia no consta.
6. Antes de concluir, examina cada fuente por separado. Si una fuente resuelve el punto de manera distinta a otra (por ejemplo, una admite lo que otra declara inadmisible), tu respuesta debe decirlo y explicar de qué depende la diferencia (objeto, hechos, norma o época).
7. Formato: respuesta directa en una o dos frases; luego Fundamento, Argumentación y Conclusión, breves; al final, "Qué aporta cada fuente", una línea por fuente con [F#] y lo que aporta, o "no aporta al punto". Español, sin relleno, sin descargos sobre ser una IA.`;

Deno.serve(async (req) => {
  const t0 = Date.now();
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  const cfg = await config();
  const crudo = new Uint8Array(await req.arrayBuffer());
  if (crudo.length > 20_000) return json({ error: "Consulta demasiado larga" }, 413);
  const h = (n: string) => (req.headers.get(n) ?? "").trim();
  const prueba = h("x-prueba");
  if (!(cfg.token_prueba_cerebro && prueba && igual(prueba, cfg.token_prueba_cerebro))) {
    if (!cfg.token_app) return json({ error: "Servicio no disponible" }, 503);
    const hora = h("x-hora"), nonce = h("x-nonce"), sello = h("x-sello").toLowerCase(), firma = h("x-firma-app").toLowerCase(), disp = h("x-dispositivo").slice(0, 80);
    if (!/^\d{13}$/.test(hora) || !/^[0-9a-f]{32}$/.test(nonce) || !/^[0-9a-f]{64}$/.test(sello) || !/^[0-9a-f]{24}$/.test(disp)) return json({ error: "Acceso no autorizado" }, 401);
    if (Math.abs(Date.now() - Number(hora)) > 300_000) return json({ error: "La hora del teléfono no coincide con la del servidor." }, 401);
    const firmas = (cfg.firmas_app ?? "").toLowerCase().split(/[,\s]+/).filter(Boolean);
    if (firmas.length > 0 && !firmas.includes(firma)) return json({ error: "Esta copia de Muniverso no está autorizada." }, 403);
    const esperado = await hmac(cfg.token_app, `${hora}\n${nonce}\n${disp}\n${firma}\n${hex(await crypto.subtle.digest("SHA-256", crudo))}`);
    if (!igual(esperado, sello)) return json({ error: "Acceso no autorizado" }, 401);
    const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim().slice(0, 64) || "sin-ip";
    const cupo = await admin.rpc("muniverso_cupo", { p_dispositivo: disp, p_ip: ip, p_nonce: nonce, p_lim_disp: Number(cfg.limite_diario || 200), p_lim_ip: Number(cfg.limite_ip || 400), p_lim_global: Number(cfg.limite_global || 5000) });
    if (cupo.error || cupo.data !== "ok") return json({ error: cupo.data === "repetida" ? "Acceso no autorizado" : "Se alcanzó el límite diario de consultas." }, cupo.data === "repetida" ? 401 : 429);
  }
  let b: any; try { b = JSON.parse(new TextDecoder().decode(crudo)); } catch { return json({ error: "Cuerpo inválido" }, 400); }
  const pregunta = String(b?.pregunta ?? "").trim().slice(0, 1500);
  if (pregunta.length < 8) return json({ error: "Escriba la pregunta completa." }, 400);
  const cuantos = Math.min(Math.max(Number(b?.fuentes) || 6, 2), 8);
  const vector = Array.isArray(b?.vector) && b.vector.length === 384 ? JSON.stringify(b.vector.map(Number)) : null;

  // 1) Buscar
  const { data: hall, error } = await admin.rpc("cerebro_buscar_v2", { consulta: pregunta, consulta_emb: vector, cuantos: 12, solo_fuente: b?.fuente ?? null });
  if (error) return json({ error: "Búsqueda: " + error.message }, 500);
  let docs = (hall ?? []) as any[];
  if (docs.length === 0) return json({ respuesta: "No encontré documentos del acervo sobre esa pregunta. Pruebe con otras palabras o con el número de la norma, el voto o el dictamen.", fuentes: [], verificacion: { citas: [], fuentes_inexistentes: [] } });
  // Leyes y reglamentos muy generales no deben desplazar a la jurisprudencia: se toman hasta 2.
  const leyes = docs.filter((d) => /^(Leyes|Reglamentos)/.test(d.fuente)).slice(0, 2);
  docs = [...docs.filter((d) => !/^(Leyes|Reglamentos)/.test(d.fuente)).slice(0, cuantos - leyes.length), ...leyes].slice(0, cuantos);

  // 2) y 3) Leer y elegir pasajes
  const ks = claves(pregunta);
  const textos = await Promise.all(docs.map((d) => leerGithub(d.ruta)));
  const fuentes = docs.map((d, i) => ({ n: i + 1, titulo: d.titulo, numero: d.numero, fecha: d.fecha, fuente: d.fuente, serie: d.serie, enlace: d.enlace || null,
    texto_completo: "https://github.com/ecorproy/muniverso-normativa/blob/main/" + d.ruta.split("/").map(encodeURIComponent).join("/"),
    pasaje: (() => {
      const max = docs.length > 6 ? 5200 : 6500, t = textos[i] || "";
      const fr = d.frag_ini != null && t ? t.slice(d.frag_ini, d.frag_fin).trim().slice(0, 2200) : "";
      const resto = pasajes(t || d.extracto || "", ks, max - fr.length);
      return fr ? fr + (resto && !resto.includes(fr.slice(0, 80)) ? "\n[…]\n" + resto : "") : resto;
    })() }));
  const hoy = new Date().toISOString().slice(0, 10);
  const mensaje = "FECHA DE HOY: " + hoy + "\n\nPREGUNTA:\n" + pregunta + "\n\nFUENTES:\n" + fuentes.map((f) =>
    `[F${f.n}] ${f.titulo}${f.numero && !f.titulo.includes(f.numero) ? " (" + f.numero + ")" : ""}${f.fecha ? ", " + f.fecha : ""} · ${f.fuente}${f.serie ? " / " + f.serie : ""}\n${f.pasaje}`).join("\n\n----\n\n");

  // 4) Responder
  let respuesta: string | null = null, usado = "";
  let primero = true;
  for (const it of intentos()) {
    const resta = LIMITE - (Date.now() - t0); if (resta < 10_000) break;
    respuesta = await it.llamar(SISTEMA, mensaje, Math.min(resta, primero ? 95_000 : 45_000)); primero = false;
    if (respuesta && respuesta.trim().length > 40) { usado = it.nombre; break; }
  }
  if (!respuesta) return json({ error: "Los servicios de IA están ocupados. Intente en unos minutos.", fuentes: fuentes.map(({ pasaje, ...f }) => f) }, 503);

  // 5) Verificar citas y referencias
  const norm = (s: string) => sinTilde(s).replace(/[«»“”"'`´]/g, "").replace(/\s+/g, " ").trim();
  const corpus = fuentes.map((f, i) => norm(textos[i] || f.pasaje));
  const citas = [...respuesta.matchAll(/["“«]([^"”»\n]{18,600})["”»]/g)].map((m) => {
    const trozos = m[1].split(/\[?…\]?|\.\.\.|\(\.\.\.\)/).map(norm).filter((x) => x.length > 12);
    const donde = trozos.length ? corpus.findIndex((t) => trozos.every((x) => t.includes(x))) : -1;
    return { cita: m[1].slice(0, 200), verificada: donde >= 0, fuente: donde >= 0 ? `F${donde + 1}` : null };
  });
  const refs = [...new Set([...respuesta.matchAll(/\bF(\d{1,2})\b/g)].map((m) => Number(m[1])))];
  const inexistentes = refs.filter((n) => n < 1 || n > fuentes.length).map((n) => `F${n}`);
  return json({
    respuesta, proveedor: usado, segundos: Math.round((Date.now() - t0) / 1000),
    fuentes: fuentes.map(({ pasaje, ...f }) => f),
    verificacion: { citas, citas_no_encontradas: citas.filter((c) => !c.verificada).length, fuentes_inexistentes: inexistentes },
  });
});
