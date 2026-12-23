// Muniverso · cerebro, capa 2: responde con base en el acervo y verifica sus citas.
// 1) Busca en cerebro_docs y cerebro_frag (palabras + significado del documento + fragmento más cercano). 2) Lee en GitHub el texto completo de los mejores documentos.
// 3) Elige los pasajes pertinentes. 4) Pide la respuesta a los servicios de IA gratuitos ya configurados en el proyecto.
// 5) Verifica que cada cita textual exista en las fuentes y que cada [F#] remita a una fuente enviada.
// Seguridad: mismo sello HMAC y cupos que muniverso-ia; o cabecera x-prueba con muniverso_config.token_prueba_cerebro.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "npm:@supabase/supabase-js@2";
import { vectoresGemma } from "../cerebro-vectores/index.ts";

const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { "Content-Type": "application/json" } });
const LIMITE = 145_000; // el plan gratuito corta cada llamada a los 150 s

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
type Intento = { nombre: string; llamar: (sis: string, msj: string, plazo: number, temp?: number) => Promise<string | null>; };
function intentos(): Intento[] {
  const out: Intento[] = [];
  for (const k of lista("GEMINI_KEYS", "GEMINI_API_KEY", "GEMINI")) for (const m of [leerEnv("GEMINI_MODELO"), "gemini-flash-latest", "gemini-flash-lite-latest"].filter(Boolean)) {
    out.push({ nombre: "gemini:" + m, llamar: async (sis, msj, plazo, temp = 0.2) => {
      const r = await conPlazo(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, { method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": k },
        body: JSON.stringify({ systemInstruction: { parts: [{ text: sis }] }, generationConfig: { maxOutputTokens: 8000, temperature: temp, thinkingConfig: { thinkingBudget: 2048 } }, contents: [{ role: "user", parts: [{ text: msj }] }] }) }, plazo);
      if (!r.ok) { console.error("gemini", m, r.status, (await r.text()).slice(0, 200)); return null; }
      const j = await r.json(); return (j?.candidates?.[0]?.content?.parts ?? []).filter((p: any) => !p.thought).map((p: any) => p.text ?? "").join("") || null;
    } });
  }
  const oa = (nombre: string, base: string, token: string, modelos: string[]) => { for (const m of modelos) out.push({ nombre: `${nombre}:${m}`, llamar: async (sis, msj, plazo, temp = 0.2) => {
    const r = await conPlazo(`${base}/chat/completions`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
      body: JSON.stringify({ model: m, max_tokens: 6000, temperature: temp, messages: [{ role: "system", content: sis }, { role: "user", content: msj }] }) }, plazo);
    if (!r.ok) { console.error(nombre, m, r.status, (await r.text()).slice(0, 200)); return null; }
    const j = await r.json(); return j?.choices?.[0]?.message?.content || j?.result?.response || null;
  } }); };
  for (const k of lista("GROQ_KEYS", "GROQ_API_KEY", "GROQ")) oa("groq", "https://api.groq.com/openai/v1", k, ["openai/gpt-oss-120b"]);
  for (const k of lista("CEREBRAS_KEYS", "CEREBRAS_API_KEY", "CEREBRAS")) oa("cerebras", "https://api.cerebras.ai/v1", k, ["gpt-oss-120b", "llama-3.3-70b"]);
  // Cloudflare queda solo para los vectores (EmbeddingGemma): sus modelos de texto gastan las 10.000 neuronas diarias en minutos.
  for (const k of lista("MISTRAL_KEYS", "MISTRAL_API_KEY", "MISTRAL")) oa("mistral", "https://api.mistral.ai/v1", k, ["mistral-small-latest"]);
  for (const k of lista("OPENROUTER_KEYS", "OPENROUTER_API_KEY", "OPENROUTER")) oa("openrouter", "https://openrouter.ai/api/v1", k, ["meta-llama/llama-3.3-70b-instruct:free", "openai/gpt-oss-120b:free"]);
  for (const k of lista("HUGGINGFACE_KEYS", "HUGGINGFACE", "HF_TOKEN", "HUGGINGFACE_API_KEY", "HF_KEYS")) oa("huggingface", "https://router.huggingface.co/v1", k, ["openai/gpt-oss-120b"]);
  return out;
}

// ---------- Recuperación y pasajes ----------
const sinTilde = (s: string) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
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

// ---------- Expansión de la pregunta y vector de significado ----------
const SIS_EXPANSION = `Ayudas a buscar en un acervo de leyes, dictámenes de la Procuraduría y sentencias de Costa Rica.
Dada una pregunta, devuelve SOLO un objeto JSON {"frases": [...], "consultas": [...]}.
"consultas": 2 o 3 reformulaciones de la pregunta, cada una desde un ángulo jurídico distinto (por ejemplo: qué tipo de acto es y si es impugnable, qué norma rige el recurso, qué órgano conoce), escritas como frases que podrían aparecer en una sentencia o dictamen.
"frases": 6 a 10 expresiones de 2 a 6 palabras, escritas como aparecerían en el texto de las normas, dictámenes o sentencias que la responden:
- nombres completos en vez de siglas (LGAP → Ley General de la Administración Pública; CM → Código Municipal; CPCA → Código Procesal Contencioso-Administrativo; TCA → Tribunal Contencioso Administrativo; PGR → Procuraduría General de la República);
- "artículo N de <ley>" cuando la pregunta nombra un artículo;
- conceptos técnicos, figuras e instituciones del tema y sus sinónimos (por ejemplo: jerarca impropio, nulidad absoluta evidente y manifiesta, agotamiento de la vía administrativa).
No inventes números de votos, dictámenes ni artículos que la pregunta no mencione.`;
async function expandir(pregunta: string): Promise<{ frases: string[]; consultas: string[] }> {
  // La misma pregunta se expande siempre igual: se guarda la primera expansión (estabilidad y ahorro de cupo).
  const clave = sinTilde(pregunta).replace(/[^a-z0-9ñ ]+/g, " ").replace(/\s+/g, " ").trim();
  const { data: previa } = await admin.from("cerebro_expansiones").select("frases, consultas").eq("clave", clave).maybeSingle();
  if (previa?.frases?.length) return { frases: previa.frases, consultas: previa.consultas ?? [] };
  const r = await expandirConModelo(pregunta);
  if (r.frases.length) await admin.from("cerebro_expansiones").upsert({ clave, frases: r.frases, consultas: r.consultas });
  return r;
}
async function expandirConModelo(pregunta: string): Promise<{ frases: string[]; consultas: string[] }> {
  const t = intentos();
  const rapidos = [...t.filter((i) => /^(groq|cerebras)/.test(i.nombre)), ...t.filter((i) => /flash-lite/.test(i.nombre))];
  for (const it of rapidos.slice(0, 6)) {
    const r = await it.llamar(SIS_EXPANSION, pregunta, 9_000, 0).catch(() => null);
    const m = r?.match(/\{[\s\S]*\}/); if (!m) continue;
    try {
      const j = JSON.parse(m[0]);
      const fr = (j.frases ?? []).map((x: unknown) => String(x).trim()).filter((x: string) => x.length >= 4 && x.length <= 90);
      const cs = (j.consultas ?? []).map((x: unknown) => String(x).trim()).filter((x: string) => x.length >= 12 && x.length <= 300).slice(0, 3);
      // Fuera las frases con números que la pregunta no trae (artículos o leyes supuestos por el modelo).
      const nums = new Set(pregunta.match(/\d+/g) ?? []);
      const limpias = fr.filter((x: string) => (x.match(/\d+/g) ?? []).every((n) => nums.has(n)));
      if (limpias.length) return { frases: limpias.slice(0, 10), consultas: cs };
    } catch { /* siguiente */ }
  }
  return { frases: [], consultas: [] };
}
async function vectorDe(pregunta: string): Promise<number[] | null> {
  // Mismo modelo que indexó el acervo (EmbeddingGemma 2, 256 dimensiones), con el prefijo de consulta.
  try { return (await vectoresGemma(["task: search result | query: " + pregunta]))[0]; }
  catch (e) { console.error("vector", String(e).slice(0, 160)); return null; }
}

const SIS_ORDEN = `Eres un abogado costarricense que filtra resultados de búsqueda. Recibes una PREGUNTA y CANDIDATOS numerados (título y un pasaje).
Elige los candidatos cuyo pasaje sirve para responder la pregunta: los que resuelven el punto, lo interpretan o lo contradicen. Pon primero los que aplican la misma norma al mismo objeto de la pregunta (por ejemplo, el mismo artículo frente al mismo tipo de acto), aunque resuelvan en sentidos distintos: si hay criterios opuestos, incluye ambos. Descarta los que solo comparten palabras o tratan otra figura. Ámbito: si la pregunta es de régimen municipal (recursos contra acuerdos o actos municipales, veto, jerarquía impropia, empleo público municipal), prefiere el Tribunal Contencioso Administrativo como jerarca impropio, la Sala Constitucional, la Procuraduría y las normas municipales; descarta sentencias de otra materia (civil, laboral común, familia, penal, migración) salvo que traten el mismo punto municipal.
Devuelve SOLO JSON {"orden": [números]} del más útil al menos útil, con un máximo de 10. Si ninguno sirve, {"orden": []}.`;
async function reordenar(pregunta: string, cands: { titulo: string; fuente: string; fecha: string; pasaje: string }[]): Promise<number[] | null> {
  const msj = "PREGUNTA:\n" + pregunta + "\n\nCANDIDATOS:\n" + cands.map((c, i) => `[${i + 1}] ${c.titulo}${c.fecha ? ", " + c.fecha : ""} · ${c.fuente}\n${c.pasaje}`).join("\n\n");
  // Elegir bien es lo que más pesa en la respuesta: primero el modelo que mejor razona, sin azar.
  const todosI = intentos();
  // Groq tiene tope de 8.000 tokens por minuto: el mensaje se mantiene por debajo (24 candidatos de ~650 caracteres).
  // Cupos gratuitos: Gemini Flash (diario), Groq (8.000 tokens por minuto, ~1 filtro por minuto), Flash Lite y OpenRouter. Se prueba en ese orden y el primero que responda decide.
  const jueces = [...todosI.filter((i) => i.nombre === "gemini:gemini-flash-latest"), ...todosI.filter((i) => /gpt-oss-120b/.test(i.nombre) && /^(groq|cerebras)/.test(i.nombre)),
    ...todosI.filter((i) => /flash-lite/.test(i.nombre)), ...todosI.filter((i) => /^openrouter/.test(i.nombre))];
  for (const it of jueces.slice(0, 8)) {
    const r = await it.llamar(SIS_ORDEN, msj, 30_000, 0).catch(() => null);
    const m = r?.match(/\{[\s\S]*\}/); if (!m) continue;
    try {
      const o = (JSON.parse(m[0]).orden ?? []).map(Number).filter((n: number) => Number.isInteger(n) && n >= 1 && n <= cands.length);
      return [...new Set(o as number[])].map((n) => n - 1);
    } catch { /* siguiente */ }
  }
  return null;
}

const SISTEMA = `Eres el cerebro jurídico de Muniverso, asistente de derecho municipal y de empleo público de Costa Rica.
Reglas obligatorias:
1. Responde solo con lo que dicen las FUENTES que se te entregan. No uses memoria para normas, votos, dictámenes, fechas ni números. Si las fuentes no bastan, dilo expresamente y señala qué faltaría buscar.
2. Cada afirmación jurídica lleva su fuente entre corchetes: [F1], [F2]… Solo puedes citar fuentes que existan en la lista.
3. Las citas textuales van entre comillas "…" y deben copiar exactamente palabras de la fuente; luego, entre paréntesis, la fuente: ("…" (F2)). Si no puedes copiar exacto, parafrasea sin comillas.
4. Terminología costarricense: "Sala Constitucional" (nunca "Sala IV"), "recurso de amparo", "acto administrativo", "empleo público", "jerarca impropio".
5. Los pasajes son extractos: lee todas las fuentes antes de concluir que algo no consta. Si dos fuentes dicen cosas distintas, señálalo y no lo resuelvas por tu cuenta. Advierte si una fuente es antigua o si su vigencia no consta.
6. Antes de concluir, examina cada fuente por separado. Si una fuente resuelve el punto de manera distinta a otra (por ejemplo, una admite lo que otra declara inadmisible), tu respuesta debe decirlo y explicar de qué depende la diferencia (objeto, hechos, norma o época).
7. Método para impugnar o defender actos municipales (cuando la pregunta trate de recursos, nulidades, vetos, apelaciones o jerarquía impropia): (a) di qué conducta es (acto concreto, acuerdo, reglamento o disposición general, acto de trámite, omisión) y qué órgano la dictó; (b) aplica primero la NORMA BASE si está entre las fuentes (Código Municipal arts. 162 a 172, en especial las exclusiones del art. 163; Ley General de la Administración Pública arts. 173 a 175), citando su texto; (c) después la jurisprudencia y los dictámenes. Si una fuente resuelve un caso análogo (misma norma, mismo tipo de acto), aplícala y di que es por analogía. Antes de concluir que las fuentes no bastan, comprueba si la norma base resuelve el punto.
8. Ámbito: no traslades plazos ni reglas procesales de otra materia (civil, laboral común, familia, penal) al trámite municipal, salvo que una fuente municipal remita expresamente a ellas; si la única fuente sobre el punto es de otra materia, dilo así.
9. Numeración del Código Municipal: la Ley 9542 (vigente desde el 23 de abril de 2018) corrió los artículos; en fuentes anteriores a esa fecha, el artículo 61 o posterior corresponde hoy al número que resulta de sumarle 9 (por ejemplo, el antiguo art. 160 es el actual 169). Cuando cites un artículo así desde una fuente anterior, indica el número actual.
10. Formato: respuesta directa en una o dos frases; luego Fundamento, Argumentación y Conclusión, breves; al final, "Qué aporta cada fuente", una línea por fuente con [F#] y lo que aporta, o "no aporta al punto". Español, sin relleno, sin descargos sobre ser una IA.`;

// ---------- Revisión de la respuesta ----------
const normT = (s: string) => sinTilde(s).replace(/[«»“”"'`´]/g, "").replace(/\s+/g, " ").trim();
const palabrasDe = (s: string) => new Set(sinTilde(s).split(/[^a-z0-9ñ]+/).filter((w) => w.length >= 4));
function oraciones(t: string) { return t.split(/(?<=[.;:])\s+|\n+/).map((x) => x.trim()).filter((x) => x.length > 25); }
function ventanaParecida(cita: string, texto: string): string | null {
  // Para citas largas (varias oraciones): la porción del texto, del mismo largo en palabras, que comparte ≥ 85 % de sus palabras.
  const qs = sinTilde(cita).split(/[^a-z0-9ñ]+/).filter((w) => w.length >= 3); if (qs.length < 8) return null;
  const toks: { w: string; i: number; f: number }[] = [];
  for (const m of texto.matchAll(/[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+/g)) { const w = sinTilde(m[0]); if (w.length >= 3) toks.push({ w, i: m.index!, f: m.index! + m[0].length }); }
  const q = new Map<string, number>(); for (const w of qs) q.set(w, (q.get(w) ?? 0) + 1);
  let mejor = 0, ini = -1; const L = qs.length;
  for (let k = 0; k + L <= toks.length; k++) {
    const c = new Map(q); let n = 0;
    for (let j = k; j < k + L; j++) { const v = c.get(toks[j].w); if (v) { n++; c.set(toks[j].w, v - 1); } }
    // A igual coincidencia, gana la ventana que empieza y termina con las mismas palabras que la cita.
    const r = n / L + (toks[k].w === qs[0] ? 0.002 : 0) + (toks[k + L - 1].w === qs[L - 1] ? 0.002 : 0);
    if (r > mejor) { mejor = r; ini = k; }
  }
  return mejor >= 0.85 && ini >= 0 ? texto.slice(toks[ini].i, toks[ini + L - 1].f) : null;
}
function parecida(cita: string, texto: string): string | null {
  if (cita.length > 220) return ventanaParecida(cita, texto);
  // La oración del texto que más se parece a una cita mal copiada (≥ 70 % de sus palabras), para reponer el texto exacto.
  const p = palabrasDe(cita); if (p.size < 4) return null;
  let mejor: string | null = null, max = 0;
  for (const o of oraciones(texto)) { const q = palabrasDe(o); let n = 0; for (const w of p) if (q.has(w)) n++; const r = n / p.size; if (r > max && o.length < cita.length * 2.2 + 60) { max = r; mejor = o; } }
  return max >= 0.7 ? mejor : null;
}
const SIS_REVISOR = `Eres un revisor jurídico estricto. Recibes AFIRMACIONES numeradas, cada una con el EXTRACTO de la fuente que cita.
Para cada afirmación decide si el extracto la sostiene: "si" (lo dice o se sigue directamente), "parcial" (lo dice en parte o con matices que la afirmación omite) o "no" (no lo dice, dice otra cosa o la fuente no trata ese punto).
Las afirmaciones de que una fuente "no aporta" o "no trata" un punto son "si" salvo que el extracto lo trate.
Devuelve SOLO JSON {"juicio": [{"n": número, "v": "si"|"parcial"|"no"}]}.`;
async function revisar(texto: string, fuentes: { pasaje: string }[], textos: string[], t0: number) {
  const corpus = fuentes.map((f, i) => normT(textos[i] || f.pasaje));
  const crudo = (i: number) => textos[i] || fuentes[i].pasaje;
  let corregidas = 0, quitadas = 0;
  // a) Citas entre comillas: si no están tal cual, se repone el texto exacto de la oración parecida; si no hay, se quita la oración.
  const lineas = texto.split("\n");
  for (let li = 0; li < lineas.length; li++) {
    for (const m of [...lineas[li].matchAll(/["“«]([^"”»\n]{18,600})["”»]/g)]) {
      const trozos = m[1].split(/\[?…\]?|\.\.\.|\(\.\.\.\)/).map(normT).filter((x) => x.length > 12);
      if (trozos.length && corpus.some((t) => trozos.every((x) => t.includes(x)))) continue;
      const refs = [...lineas[li].matchAll(/F(\d{1,2})/g)].map((x) => Number(x[1]) - 1).filter((n) => n >= 0 && n < fuentes.length);
      const donde = refs.length ? refs : fuentes.map((_, i) => i);
      const exacta = donde.map((i) => parecida(m[1], crudo(i))).find(Boolean);
      if (exacta) { lineas[li] = lineas[li].replace(m[1], exacta.replace(/["“”«»]/g, "").replace(/\s+/g, " ").trim()); corregidas++; }
      else { lineas[li] = lineas[li].replace(m[0], "[cita omitida: no coincide con el texto de la fuente]"); quitadas++; }
    }
  }
  texto = lineas.join("\n");
  // b) [F#] que no existen: se quitan.
  const total = fuentes.length;
  const inexistentes = [...new Set([...texto.matchAll(/\bF(\d{1,2})\b/g)].map((m) => Number(m[1])).filter((n) => n < 1 || n > total).map((n) => `F${n}`))];
  for (const f of inexistentes) texto = texto.replace(new RegExp(`\\[?${f}\\]?,?\\s?`, "g"), "");
  // c) Cada oración con [F#]: otro modelo la contrasta con el extracto de esa fuente.
  const afirm: { texto: string; refs: number[] }[] = [];
  for (const o of texto.split(/(?<=[.;:])\s+|\n+/)) {
    const refs = [...new Set([...o.matchAll(/F(\d{1,2})/g)].map((x) => Number(x[1]) - 1).filter((n) => n >= 0 && n < total))];
    if (refs.length && o.replace(/\[[^\]]*\]/g, "").trim().length > 30) afirm.push({ texto: o.trim(), refs });
  }
  const lote = afirm.slice(0, 22);
  let juicio: { n: number; v: string }[] = [];
  if (lote.length && LIMITE - (Date.now() - t0) > 12_000) {
    const ext = (a: { texto: string; refs: number[] }) => a.refs.map((i) => {
      const p = palabrasDe(a.texto);
      const os = oraciones(crudo(i)).map((o) => { const q = palabrasDe(o); let n = 0; for (const w of p) if (q.has(w)) n++; return { o, n }; });
      return `(F${i + 1}) ` + os.sort((x, y) => y.n - x.n).slice(0, 3).map((x) => x.o.slice(0, 380)).join(" … ");
    }).join("\n").slice(0, 1100);
    const msj = lote.map((a, k) => `[${k + 1}] AFIRMACIÓN: ${a.texto}\nEXTRACTO:\n${ext(a)}`).join("\n\n");
    const t = intentos();
    const revisores = [...t.filter((i) => /gpt-oss-120b/.test(i.nombre) && /^(groq|cerebras)/.test(i.nombre)), ...t.filter((i) => /flash-lite/.test(i.nombre))];
    for (const it of revisores) {
      const resta = LIMITE - (Date.now() - t0); if (resta < 8_000) break;
      const r = await it.llamar(SIS_REVISOR, msj, Math.min(resta - 3_000, 25_000), 0).catch(() => null);
      const m = r?.match(/\{[\s\S]*\}/); if (!m) continue;
      try { juicio = (JSON.parse(m[0]).juicio ?? []).filter((x: any) => Number.isInteger(x.n) && /^(si|parcial|no)$/.test(x.v)); if (juicio.length) break; } catch { /* siguiente */ }
    }
  }
  let sinRespaldo = 0, parciales = 0;
  for (const j of juicio) {
    const a = lote[j.n - 1]; if (!a) continue;
    if (j.v === "no") { texto = texto.replace(a.texto, "").replace(/[ \t]{2,}/g, " "); sinRespaldo++; }
    else if (j.v === "parcial") { texto = texto.replace(a.texto, a.texto + " *(respaldo parcial: revise la fuente)*"); parciales++; }
  }
  const revisadas = juicio.length, pendientes = afirm.length - revisadas;
  texto = texto.replace(/\n{3,}/g, "\n\n").trim();
  if (sinRespaldo) texto += `\n\n*Revisión: se quitaron ${sinRespaldo} afirmación(es) que sus fuentes no sostenían.*`;
  if (pendientes > 0) texto += `\n\n*Revisión: ${pendientes} afirmación(es) no se alcanzaron a contrastar con su fuente; verifíquelas.*`;
  // Recuento final de citas sobre el texto ya corregido.
  const citas = [...texto.matchAll(/["“«]([^"”»\n]{18,600})["”»]/g)].map((m) => {
    const trozos = m[1].split(/\[?…\]?|\.\.\.|\(\.\.\.\)/).map(normT).filter((x) => x.length > 12);
    const donde = trozos.length ? corpus.findIndex((t) => trozos.every((x) => t.includes(x))) : -1;
    return { cita: m[1].slice(0, 200), verificada: donde >= 0, fuente: donde >= 0 ? `F${donde + 1}` : null };
  });
  return { texto, juicio, verificacion: { citas, citas_no_encontradas: citas.filter((c) => !c.verificada).length, fuentes_inexistentes: inexistentes,
    citas_corregidas: corregidas, citas_quitadas: quitadas, afirmaciones: afirm.length, afirmaciones_revisadas: revisadas, sin_respaldo_quitadas: sinRespaldo, respaldo_parcial: parciales } };
}

Deno.serve(async (req) => {
  const t0 = Date.now();
  if (req.method !== "POST") return json({ error: "Método no permitido" }, 405);
  const cfg = await config();
  const crudo = new Uint8Array(await req.arrayBuffer());
  if (crudo.length > 20_000) return json({ error: "Consulta demasiado larga" }, 413);
  const h = (n: string) => (req.headers.get(n) ?? "").trim();
  const prueba = h("x-prueba");
  const esPrueba = !!(cfg.token_prueba_cerebro && prueba && igual(prueba, cfg.token_prueba_cerebro));
  if (!esPrueba) {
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
  const cuantos = Math.min(Math.max(Number(b?.fuentes) || 8, 2), 10);
  const deCliente = Array.isArray(b?.vector) && b.vector.length === 256 ? b.vector.map(Number) : null;

  // 1) Buscar: la pregunta se expande a frases jurídicas y se le saca el vector de significado, en paralelo.
  const [exp, vec] = await Promise.all([expandir(pregunta), deCliente ? Promise.resolve(deCliente) : vectorDe(pregunta)]);
  const frases = exp.frases;
  // Búsqueda principal y, en paralelo, una por cada reformulación (vector propio); se funden por puesto (RRF).
  const vecsExtra: number[][] = exp.consultas.length ? await vectoresGemma(exp.consultas.map((c) => "task: search result | query: " + c)).catch(() => []) : [];
  const buscar = (v: number[] | null, n: number) => admin.rpc("cerebro_buscar_v5", { consulta: pregunta, frases, consulta_emb: v ? JSON.stringify(v) : null, cuantos: n, solo_fuente: b?.fuente ?? null,
    // Pesos medidos con el banco de preguntas (herramientas/cerebro/banco.json): palabras 1, documento entero 0, fragmentos 1,6 y 1.000 fragmentos.
    // Con 1,6 (22-12-2026, banco3.json) el documento correcto entra en los 24 candidatos en 30 de 34 preguntas; con 1, en 26.
    pt: 1, ps: 0, pf: 1.6, nfrag: 1000 });
  // La búsqueda principal se reintenta una vez si la base tarda; las de las reformulaciones, si fallan, se omiten.
  const res = await Promise.all([buscar(vec, 60).then((r) => (r.error ? buscar(vec, 60) : r)), ...vecsExtra.map((v) => buscar(v, 40))]);
  const error = res[0].error;
  if (error) return json({ error: "Búsqueda: " + error.message }, 500);
  const puntos = new Map<string, { d: any; p: number }>();
  res.forEach((r, k) => ((r.error ? [] : r.data ?? []) as any[]).forEach((d, i) => {
    const e = puntos.get(d.ruta); const p = (k === 0 ? 1.2 : 1) / (30 + i);
    if (e) e.p += p; else puntos.set(d.ruta, { d, p });
  }));
  // La práctica interna de una municipalidad concreta no se usa como fuente (Muniverso sirve a cualquier municipalidad).
  let docs = [...puntos.values()].sort((a, b) => b.p - a.p).map((x) => x.d).filter((d) => !/^Práctica administrativa/.test(d.fuente));
  // Líneas jurisprudenciales de la obra: los 2 subtemas más cercanos a la pregunta aportan sus resoluciones más pertinentes
  // (las de fragmento más cercano) al principio de los candidatos. Es una ruta curada, no una fuente: la respuesta cita los documentos.
  if (vec) {
    const { data: subs } = await admin.rpc("cerebro_subtemas_cercanos", { consulta_emb: JSON.stringify(vec), cuantos: 2 });
    const rutasL = [...new Set(((subs ?? []) as any[]).flatMap((x) => (x.rutas ?? []).slice(0, 80)))];
    if (rutasL.length) {
      const { data: cerca } = await admin.rpc("cerebro_pasajes", { rutas: rutasL, consulta_emb: JSON.stringify(vec), por_doc: 1 });
      const mejores = ((cerca ?? []) as any[]).sort((a, b) => a.dist - b.dist).slice(0, 4).map((x) => x.ruta);
      if (mejores.length) {
        const { data: filas } = await admin.from("cerebro_docs").select("ruta, fuente, serie, titulo, numero, fecha, materia, municipalidad, estado, enlace, extracto").in("ruta", mejores);
        const porRuta = new Map(((filas ?? []) as any[]).map((d) => [d.ruta, d]));
        const linea = mejores.map((r) => porRuta.get(r)).filter(Boolean);
        // Medido (banco2): ponerlas al frente desplazaba lo mejor de la búsqueda; entran después de los 8 primeros.
        const resto = docs.filter((d) => !mejores.includes(d.ruta));
        docs = esPrueba && b?.sin_lineas ? docs : [...resto.slice(0, 8), ...linea, ...resto.slice(8)];
      }
    }
  }
  // Variedad: los 24 candidatos que lee el filtro se toman por turnos de cada familia de fuente (tribunales, Sala
  // Constitucional, Procuraduría, normas y criterios), para que una familia con muchos documentos parecidos no tape a las demás.
  {
    const familia = (f: string) => /PGR|Procuradur/.test(f) ? "pgr" : /constitucional/i.test(f) ? "sc" : /^Jurisprudencia/.test(f) ? "trib" : "norma";
    const colas = new Map<string, any[]>(); for (const d of docs) { const k = familia(d.fuente); colas.set(k, [...(colas.get(k) ?? []), d]); }
    const turnos = ["trib", "pgr", "sc", "trib", "pgr", "norma"]; const mezcla: any[] = [];
    for (let i = 0; mezcla.length < docs.length && i < docs.length * 6; i++) { const c = colas.get(turnos[i % turnos.length]); if (c?.length) mezcla.push(c.shift()); }
    docs = [...mezcla, ...[...colas.values()].flat()].slice(0, 36);
  }
  if (docs.length === 0) return json({ respuesta: "No encontré documentos del acervo sobre esa pregunta. Pruebe con otras palabras o con el número de la norma, el voto o el dictamen.", fuentes: [], verificacion: { citas: [], fuentes_inexistentes: [] } });
  // 2) Leer los candidatos y que un modelo rápido elija los que de verdad responden (no solo comparten palabras).
  const ks = [...new Set([...claves(pregunta), ...claves(frases.join(" "))])];
  // Los fragmentos más cercanos a la pregunta dentro de cada candidato (por significado, no por palabras).
  const cercanos = new Map<string, { ini: number; fin: number; dist: number }[]>();
  const [todos] = await Promise.all([Promise.all(docs.map((d) => leerGithub(d.ruta))), (async () => {
    if (!vec) return;
    const { data } = await admin.rpc("cerebro_pasajes", { rutas: docs.map((d) => d.ruta), consulta_emb: JSON.stringify(vec), por_doc: 4 });
    for (const f of (data ?? []) as any[]) { const l = cercanos.get(f.ruta) ?? []; l.push(f); cercanos.set(f.ruta, l); }
  })()]);
  const trozos = (d: any, t: string, max: number) => {
    // Los fragmentos más cercanos, en el orden del documento, hasta max caracteres.
    const l = [...(cercanos.get(d.ruta) ?? [])].sort((a, b) => a.dist - b.dist);
    const tomar: { ini: number; fin: number }[] = []; let tam = 0;
    for (const f of l) { const n = f.fin - f.ini; if (tam + n > max && tomar.length) continue; tomar.push(f); tam += n; }
    return tomar.sort((a, b) => a.ini - b.ini).map((f) => t.slice(f.ini, f.fin).trim()).filter(Boolean).join("\n[…]\n").slice(0, max);
  };
  const muestra = docs.map((d, i) => {
    const t = todos[i] || "";
    // Muestra para el filtro: dentro de los 2 fragmentos más cercanos, las oraciones con más palabras de la pregunta.
    const mejores = [...(cercanos.get(d.ruta) ?? [])].sort((a, b) => a.dist - b.dist).slice(0, 2);
    const fr = t ? mejores.map((f, k) => pasajes(t.slice(f.ini, f.fin), ks, k === 0 ? 400 : 250)).filter(Boolean).join(" […] ") : "";
    return { titulo: d.titulo, fuente: d.fuente, fecha: d.fecha ?? "", pasaje: (fr || pasajes(t || d.extracto || "", ks, 650)).slice(0, 680) };
  });
  const modo = esPrueba && typeof b?.modo === "string" ? b.modo : "filtro";
  const orden = modo === "busqueda" ? null : await reordenar(pregunta, muestra.slice(0, 24));
  let elegidos: number[];
  // Red de seguridad: lo que el filtro elige primero, más los 2 mejores de la búsqueda si el filtro los dejó fuera.
  // Solo lo que el filtro eligió (más los 2 primeros de la búsqueda como red de seguridad); no se rellena con lo que descartó.
  if (orden && orden.length >= 2 && modo === "mezcla") {
    // Por turnos: lo que eligió el filtro y lo mejor de la búsqueda; ninguno de los dos decide solo.
    const busq = docs.map((_, i) => i); const m: number[] = [];
    for (let k = 0; m.length < cuantos && k < docs.length; k++) for (const i of [orden[k], busq[k]]) if (i != null && !m.includes(i) && m.length < cuantos) m.push(i);
    elegidos = m;
  } else if (orden && orden.length >= 2) elegidos = [...new Set([...orden.slice(0, cuantos - 2), 0, 1, ...orden.slice(cuantos - 2)])].filter((i) => i < docs.length).slice(0, cuantos);
  else {
    // Sin reordenador: la fusión, con a lo sumo 2 leyes o reglamentos generales.
    const idx = docs.map((_, i) => i), ley = (i: number) => /^(Leyes|Reglamentos)/.test(docs[i].fuente);
    elegidos = [...idx.filter((i) => !ley(i)).slice(0, cuantos - 2), ...idx.filter(ley).slice(0, 2)].slice(0, cuantos);
  }
  if (b?.solo_buscar && esPrueba) return json({ modo, frases, consultas: exp.consultas, vector: vec ? "si" : "no", reordenado: !!orden, ...(b?.con_vector ? { vec } : {}),
    hallados: elegidos.map((i) => docs[i].titulo), conjunto: docs.map((d) => d.titulo) });
  const textos = elegidos.map((i) => todos[i]);
  docs = elegidos.map((i) => docs[i]);

  // Norma base del método Muniverso: en preguntas de impugnación municipal, el texto vigente de los artículos que rigen la vía.
  const base: { ruta: string; titulo: string; desde: number; hasta: number }[] = [];
  if (/recurs|apela|revocatoria|impugn|nulidad|veto|revisi[oó]n|jerarca impropio|agotamiento/i.test(pregunta)) {
    base.push({ ruta: "Leyes y decretos nacionales/Municipal/Ley 7794.md.md", titulo: "Código Municipal (Ley 7794), arts. 162 a 172", desde: 162, hasta: 172 });
    if (/nulidad|175|173|lesividad/i.test(pregunta)) base.push({ ruta: "Leyes y decretos nacionales/Administrativo/Ley 6227.md", titulo: "Ley General de la Administración Pública (Ley 6227), arts. 173 a 175", desde: 173, hasta: 175 });
  }
  const bases = await Promise.all(base.map(async (x) => {
    const t = await leerGithub(x.ruta); if (!t) return null;
    const partes = t.split(/(?=\*\*Art[ií]culo \d+)/);
    const txt = partes.filter((p) => { const m = p.match(/^\*\*Art[ií]culo (\d+)/); return m && +m[1] >= x.desde && +m[1] <= x.hasta; })
      .map((p) => p.trim().slice(0, 2200)).join("\n\n").slice(0, 9000);
    if (!txt) return null;
    const { data } = await admin.from("cerebro_docs").select("titulo, numero, fecha, fuente, serie, enlace, ruta").eq("ruta", x.ruta).maybeSingle();
    return { d: { ...(data ?? { fuente: "Leyes y decretos nacionales", ruta: x.ruta }), titulo: x.titulo + " (norma base, texto vigente del acervo)" }, t: txt };
  }));
  for (const bz of bases) if (bz && !docs.some((d) => d.ruta === bz.d.ruta)) { docs.push({ ...bz.d, base: bz.t }); textos.push(bz.t); }

  // 3) Elegir pasajes
  const fuentes = docs.map((d, i) => ({ n: i + 1, titulo: d.titulo, numero: d.numero, fecha: d.fecha, fuente: d.fuente, serie: d.serie, enlace: d.enlace || null,
    texto_completo: "https://github.com/ecorproy/muniverso-normativa/blob/main/" + d.ruta.split("/").map(encodeURIComponent).join("/"),
    pasaje: (() => {
      if (d.base) return d.base;
      const max = docs.length > 6 ? 5200 : 6500, t = textos[i] || "";
      const fr = t ? trozos(d, t, Math.round(max * 0.7)) : "";
      const resto = pasajes(t || d.extracto || "", ks, max - fr.length);
      return fr ? fr + (resto && !fr.includes(resto.slice(0, 80)) ? "\n[…]\n" + resto : "") : resto;
    })() }));
  const hoy = new Date().toISOString().slice(0, 10);
  const mensaje = "FECHA DE HOY: " + hoy + "\n\nPREGUNTA:\n" + pregunta + "\n\nFUENTES:\n" + fuentes.map((f) =>
    `[F${f.n}] ${f.titulo}${f.numero && !f.titulo.includes(f.numero) ? " (" + f.numero + ")" : ""}${f.fecha ? ", " + f.fecha : ""} · ${f.fuente}${f.serie ? " / " + f.serie : ""}\n${f.pasaje}`).join("\n\n----\n\n");

  // 4) Responder
  let respuesta: string | null = null, usado = "";
  let primero = true;
  for (const it of intentos()) {
    const resta = LIMITE - (Date.now() - t0); if (resta < 10_000) break;
    respuesta = await it.llamar(SISTEMA, mensaje, Math.min(resta - 20_000, primero ? 85_000 : 40_000)); primero = false;
    if (respuesta && respuesta.trim().length > 40) { usado = it.nombre; break; }
  }
  if (!respuesta) return json({ error: "Los servicios de IA están ocupados. Intente en unos minutos.", fuentes: fuentes.map(({ pasaje, ...f }) => f) }, 503);

  // 5) Revisar la respuesta antes de entregarla: citas exactas, [F#] existentes y cada afirmación sostenida por su fuente.
  const rev = await revisar(respuesta, fuentes, textos, t0);
  return json({
    respuesta: rev.texto, proveedor: usado, segundos: Math.round((Date.now() - t0) / 1000),
    fuentes: fuentes.map(({ pasaje, ...f }) => f),
    verificacion: rev.verificacion,
    ...(esPrueba && b?.con_pasajes ? { pasajes: fuentes.map((f) => f.pasaje), original: respuesta, juicio: rev.juicio } : {}),
  });
});
