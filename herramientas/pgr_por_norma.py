#!/usr/bin/env python3
"""Todos los dictámenes de la PGR que citan una norma: inventario año por año en SINALEVI y descarga del texto.

Lee herramientas/pedido_pgr_norma.json:
  {"carpeta": "22 Empleo público (Ley Marco y Ley de Salarios)",
   "consultas": [{"q": "10159", "desde": 2022, "exige": "regex que el texto debe cumplir"}, ...]}
Para cada consulta y cada año desde «desde» hasta hoy, busca en el texto completo de los pronunciamientos (solo dictámenes),
recorre todas las páginas y anota el id. Después baja cada dictamen que no esté ya en la biblioteca y lo guarda si su texto
cumple «exige» (para descartar coincidencias de número que no son la ley). Una petición a la vez, con pausas. Reanudable:
el avance queda en herramientas/pgr_norma_estado.json; si se agota el tiempo, la próxima corrida sigue donde quedó.
Sin «desde», la consulta se hace una sola vez, para todos los años (SINALEVI corta esos listados en 100: si llega ahí,
hay que pedirla por año, con «desde» y, si se quiere, «hasta»). Con «opiniones»: true en el pedido, entran también las
opiniones jurídicas. Una consulta con «todos»: true no busca texto: hace el inventario completo de cada año. Con «indices» se lee, además, la lista oficial de pronunciamientos por artículo que SINALEVI trae en la
página de la norma ([{"norma": "Ley 7794", "url": "..."}]); queda en el estado, en «indices». Un pedido sin consultas solo lee
índices y no baja nada, salvo que traiga «carpeta_indice»: entonces baja lo que el índice cita y no está en la biblioteca. Una consulta con «norma» manda lo que
baje a «carpeta_indice»: sirve para completar la lista oficial, que SINALEVI no trae entera. Un pronunciamiento descartado en un pedido anterior se vuelve a examinar si sale en una consulta nueva.
"""
import json
import os
import re
import subprocess
import time
from datetime import date
from urllib.parse import quote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEDIDO = os.path.join(RAIZ, "herramientas", "pedido_pgr_norma.json")
ESTADO = os.path.join(RAIZ, "herramientas", "pgr_norma_estado.json")
INFORME = os.path.join(RAIZ, "herramientas", "ultimo_pgr_norma.md")
PGR = os.path.join(RAIZ, "Jurisprudencia administrativa (PGR)")
LIMITE = float(os.environ.get("MINUTOS", "270")) * 60
T0 = time.time()

TARJETA = re.compile(r"\n\s*\d+\.\s+([A-ZÁÉÍÓÚ][^:\n]{3,60}):\s*([^\n]+?)\s+del\s+(\d\d/\d\d/\d{4})\s*\n"
                     r"(?:Ver descriptores\s*\n)?\s*(?:Consultante:\s*([^\n]*)\n)?\s*(?:Institución:\s*([^\n]*)\n)?")
IDS = "()=>[...document.querySelectorAll('[onclick]')].map(e=>e.getAttribute('onclick')).filter(s=>/obtenerTextoCompleto\\(\\d+,0\\)/.test(s)).map(s=>s.match(/\\d+/)[0])"


def tiempo():
    return time.time() - T0 < LIMITE


def guardar(estado):
    if SIN_TEXTO:
        estado.setdefault("sin_texto", {}).update(SIN_TEXTO)
    json.dump(estado, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


PAGINADOR = """(n)=>{
  const cands=[...document.querySelectorAll('a,button,li,span')].filter(e=>e.innerText&&e.innerText.trim()===String(n)&&e.offsetParent!==null);
  const enPag=cands.filter(e=>e.closest('.pagination,.paginacion,.pager,nav,ul'));
  const el=(enPag[0]||cands[0]); if(!el) return false; el.scrollIntoView(); el.click(); return true; }"""
TOTAL = re.compile(r"Resultados para[^\n(]*\((\d[\d.,]*)\)|(\d[\d.,]*)\s+resultados", re.I)


def leer_resultados(pg):
    t = pg.evaluate("()=>document.body.innerText")
    ids = pg.evaluate(IDS)
    tarjetas = TARJETA.findall(t)
    if len(tarjetas) != len(ids):
        raise RuntimeError(f"{len(tarjetas)} tarjetas y {len(ids)} enlaces")
    m = TOTAL.search(t)
    total = int(re.sub(r"[.,]", "", m.group(1) or m.group(2))) if m else None
    return list(zip(tarjetas, ids)), total


TOPE = 1000  # cantidadResultados: SINALEVI devuelve como máximo esa cantidad, de 10 en 10 por página


def es_numero(q, resultados):
    """¿Está ya en los resultados el pronunciamiento cuyo número se busca (C-203-2002, OJ-173-2004)?"""
    clase, n, anio = q.split("-")
    return any(t[2][-4:] == anio and (t[0] == "Dictamen" and clase == "C" or t[0].startswith("Opinión Jur") and clase == "OJ") and (re.match(r"\d+", t[1].strip()) or [""])[0].zfill(3) == n for t, _ in resultados)


def busqueda(pg, q, anio, diag, por_numero=False):
    """Todos los resultados de una búsqueda: página 1 por dirección y las siguientes con clic en el paginador.
    Con «por_numero» deja de pasar páginas en cuanto aparece el pronunciamiento buscado."""
    u = (f"https://sinalevi.go.cr/BusquedaSimple/Resultados?pagina=1&radioBtnGroup=2&opcionSelected=2&textBuscar={quote(q)}"
         f"&textAnnio={anio}&selectedBuscarEn=T&TipoNorma=&TipoPronunciamiento=&ClaseAsunto=&cantidadResultados={TOPE}")
    for intento in range(3):
        try:
            pg.goto(u, timeout=120000, wait_until="domcontentloaded")
            for _ in range(60):
                pg.wait_for_timeout(1000)
                t = pg.evaluate("()=>document.body.innerText")
                if "Resultados para" in t or "No se encontraron" in t:
                    break
            pg.wait_for_timeout(1500)
            todos, total = leer_resultados(pg)
            if not diag.get("paginador"):
                diag["paginador"] = pg.evaluate("()=>{const p=document.querySelector('.pagination,.paginacion,.pager,nav ul');return p?p.outerHTML.slice(0,600):'(sin contenedor de paginación)'}")
            n = 2
            while n <= TOPE // 10 + 1 and not (por_numero and es_numero(q, todos)):
                antes = {i for _, i in todos[-10:]}
                if not pg.evaluate(PAGINADOR, n):
                    break
                for _ in range(30):
                    pg.wait_for_timeout(1000)
                    try:
                        r, _ = leer_resultados(pg)
                    except RuntimeError:
                        continue
                    if r and {i for _, i in r} != antes:
                        break
                else:
                    break
                r, _ = leer_resultados(pg)
                nuevos = [x for x in r if x[1] not in {i for _, i in todos}]
                if not nuevos:
                    break
                todos += nuevos
                n += 1
                time.sleep(2)
            return todos, total, n - 1
        except Exception as ex:
            print(f"  reintento {intento + 1} «{q}» {anio}: {str(ex)[:120]}", flush=True)
            time.sleep(20 * (intento + 1))
    return None, None, 0


SIGUIENTE = """()=>{const b=[...document.querySelectorAll('button,a')].find(x=>/página siguiente/i.test((x.getAttribute('aria-label')||'')+(x.title||'')+x.textContent));
  if(!b||b.disabled||b.getAttribute('aria-disabled')==='true'||/disabled/.test(b.className)) return false; b.scrollIntoView(); b.click(); return true}"""
MOSTRADOS = re.compile(r"Elementos mostrados\s+(\d+)\s*-\s*(\d+)\s+de\s+([\d.,]+)")


TARJETAS = """()=>[...document.querySelectorAll('li,[role=listitem]')].filter(e=>/^\\s*\\d+\\.\\s/.test(e.innerText)).map(e=>{
  const o=[...e.querySelectorAll('[onclick]')].map(x=>x.getAttribute('onclick').match(/obtenerTextoCompleto\\((\\d+),0\\)/)).find(Boolean); return ['\\n'+e.innerText+'\\n', o?o[1]:null]})"""


def leer_anio(pg):
    """Como leer_resultados, pero empareja tarjeta por tarjeta: SINALEVI lista algunos pronunciamientos sin texto completo."""
    try:
        return leer_resultados(pg)[0], []
    except RuntimeError:
        con, sin = [], []
        for t, i in pg.evaluate(TARJETAS):
            m = TARJETA.search(t)
            if m:
                con.append((m.groups(), i)) if i else sin.append(m.groups())
        if not con and not sin:
            raise
        return con, sin


SIN_TEXTO = {}


def todo_el_anio(pg, anio):
    """Todos los pronunciamientos de un año, con la búsqueda selectiva de SINALEVI: no tiene el tope de 100 de la búsqueda por texto."""
    u = ("https://sinalevi.go.cr/ResultadosPronunciamiento/BusquedaSelectiva?ListaTipoDictamen=&NumeroPronunciamiento=&radioFechas=1&rangos=1"
         f"&AnnioDesde={anio}&FechaDesde=&FechaDesdeString=&AnnioHasta={anio}&FechaHasta=&FechaHastaString=&Consultante=&Cargo=&DescEnteEmisor="
         "&CedulaFuncionario_input=&CedulaFuncionario=&CantidadResultados=-1")
    mejor, total, paginas = {}, None, 0
    for intento in range(3):
        try:
            pg.goto(u, timeout=180000, wait_until="domcontentloaded")
            pg.wait_for_function("()=>/Elementos mostrados\\s+1\\s/.test(document.body.innerText)", timeout=120000)
            paginas = 0
            while tiempo():
                pg.wait_for_timeout(400)
                r, sin = leer_anio(pg)
                SIN_TEXTO.update({" ".join(x[:3]): list(x) for x in sin})
                m = MOSTRADOS.search(pg.evaluate("()=>document.body.innerText"))
                total = int(re.sub(r"[.,]", "", m[3]))
                mejor.update({i: t for t, i in r})
                paginas += 1
                if int(m[2]) >= total or not pg.evaluate(SIGUIENTE):
                    break
                pg.wait_for_function("(d)=>{const m=document.body.innerText.match(/Elementos mostrados\\s+(\\d+)/);return m&&+m[1]===d}", arg=int(m[2]) + 1, timeout=60000)
                time.sleep(0.6)
            if total is not None and len(mejor) + sum(x[2].endswith(str(anio)) for x in SIN_TEXTO.values()) >= total:
                break
        except Exception as ex:
            print(f"  reintento {intento + 1} del año {anio} ({len(mejor)} de {total}): {str(ex)[:160]}", flush=True)
            time.sleep(20 * (intento + 1))
    return ([(t, i) for i, t in mejor.items()] or None), total, paginas


def iso(fecha):
    """SINALEVI da la fecha como DD/MM/AAAA; la ficha la guarda como AAAA-MM-DD, igual que el resto del acervo."""
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", fecha or "")
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else (fecha or "")


def texto(pg, i):
    url = f"https://sinalevi.go.cr/ResultadosPronunciamiento/Informacion?param1={i}&param2=0"
    pg.goto(url, timeout=120000, wait_until="domcontentloaded")
    for _ in range(40):
        pg.wait_for_timeout(1000)
        t = pg.evaluate("()=>document.body.innerText")
        if "Texto del pronunciamiento" in t and len(t) > 1500:
            break
    t = pg.evaluate("()=>document.body.innerText")
    a = t.rfind("Texto del pronunciamiento")
    b = t.rfind("Poder Judicial\nHacienda")
    cuerpo = t[a + len("Texto del pronunciamiento"): b if b > a else None].strip()
    return url, re.sub(r"\n+[ \t]*Ir al menú de pronunciamientos[ \t]*$", "", cuerpo)   # resto de navegación del sitio


LISTA = """()=>{const o=[];let a='';
  for(const e of document.querySelectorAll('a')){const h=e.getAttribute('href')||'';const t=e.innerText.trim();
    const m=t.match(/^Art[íi]culo:?\\s*(.+)$/i); if(m&&/param3=3/.test(h)){a=m[1].trim();continue}
    const p=h.match(/ResultadosPronunciamiento\\/Informacion\\?param1=(\\d+)/); if(p&&e.closest('p')) o.push([a,p[1],e.closest('p').innerText.replace(/\\s+/g,' ').trim()]);}
  return o}"""


def indice(pg, url):
    """Pronunciamientos de la PGR por artículo, según la página de la norma (de 5 en 5 artículos por página)."""
    pg.goto(url, timeout=120000, wait_until="domcontentloaded")
    pg.wait_for_selector("text=Ficha Artículo", state="attached", timeout=120000)
    pg.evaluate("()=>[...document.querySelectorAll('button')].find(b=>b.innerText.trim()==='Pronunciamientos de la PGR'||b.textContent.trim()==='Pronunciamientos de la PGR').click()")
    todo, antes, paginas = [], None, 0
    while paginas < 200:
        for _ in range(60):
            pg.wait_for_timeout(1500)
            r = [x for x in pg.evaluate(LISTA) if x[0]]   # sin artículo: enlaces del texto de la norma, no del índice
            if r and r != antes:
                break
        else:
            break
        todo += r
        antes = r
        paginas += 1
        sigue = pg.evaluate("""()=>{const b=[...document.querySelectorAll('button')].find(x=>/página siguiente/i.test((x.getAttribute('aria-label')||'')+(x.title||'')+x.textContent));
          if(!b||b.disabled) return false; b.click(); return true}""")
        if not sigue:
            break
        time.sleep(1)
    salida = {}
    for art, i, t in todo:
        m = re.search(r"(Dictamen|Opini[^:]*):\s*(\S+).*?del:?\s*(\d\d/\d\d/\d{4})", t)
        if m:
            fila = [i, f"{'OJ' if m[1].startswith('Opini') else 'C'}-{re.match(r'[0-9]+', m[2])[0].zfill(3)}-{m[3][-4:]}" if re.match(r"\d", m[2]) else m[2], iso(m[3])]
            if fila not in salida.setdefault(art, []):
                salida[art].append(fila)
        else:
            salida.setdefault("sin leer", []).append([art, i, t])
    return {"paginas": paginas, "leido": date.today().isoformat(), "articulos": salida}


def publicar(n):
    """En GitHub Actions, sube la tanda bajada sin esperar al final: si la corrida se corta, no se pierde nada.
    Sin detección de carpetas renombradas: si entretanto se clasificó «Por clasificar», Git mandaría lo nuevo a otra carpeta."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    g = lambda *a: subprocess.run(["git", "-C", RAIZ, *a], capture_output=True, text=True)
    g("config", "user.name", "Muniverso (dictámenes PGR)")
    g("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    g("add", "-A", "Jurisprudencia administrativa (PGR)", "herramientas/pgr_norma_estado.json")
    if g("diff", "--cached", "--quiet").returncode == 0:
        return
    g("commit", "-q", "-m", f"Dictámenes y opiniones jurídicas de la PGR: {n} textos bajados de SINALEVI")
    for _ in range(3):
        r = g("pull", "-q", "--rebase", "origin", "main")
        if r.returncode:
            g("rebase", "--abort")
            print("  no se pudo combinar:", (r.stdout + r.stderr)[-300:], flush=True)
        elif g("push", "-q", "origin", "HEAD:main").returncode == 0:
            print(f"  tanda subida ({n})", flush=True)
            return
        time.sleep(15)


def clase_de(numero):
    return {"OJ": "Opinión jurídica", "OL": "Opinión legal"}.get(numero.split("-")[0], "Dictamen")


def general(estado, pedido, i, v, url, c):
    """Guarda en el acervo general un pronunciamiento que no cita la norma pedida, en una carpeta por año, sin clasificar todavía."""
    q = lambda s: str(s or "").replace('"', "'")
    clase = clase_de(v["numero"])
    carpeta = os.path.join(PGR, pedido["guardar_todo"], "Por clasificar", v["fecha"][-4:])
    os.makedirs(carpeta, exist_ok=True)
    fm = ["---", f'numero: "{v["numero"]}"', f'tipo: "{clase} de la Procuraduría General de la República"', f'fecha: "{iso(v["fecha"])}"', f'consultante: "{q(v["consultante"])}"',
          f'institucion: "{q(v["institucion"])}"', 'materia: "Acervo general de la PGR (por clasificar)"', f'enlace: "{url}"', f'descargado: "{date.today().isoformat()}"', "---", ""]
    cuerpo = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t\u00a0]+\n", "\n", c))
    open(os.path.join(carpeta, f"{clase} {v['numero']}.md"), "w", encoding="utf-8").write("\n".join(fm) + f"# {clase} {v['numero']}\n\n" + cuerpo + "\n")
    estado.setdefault("generales", {})[i] = v["numero"]


def ya_en_biblioteca():
    vistos = set()
    for base, _, archivos in os.walk(PGR):
        for f in archivos:
            m = re.match(r"(?:Dictamen|Opinión jurídica|Opinión legal) ((?:C|OJ|OL)-\d+-\d{4})\.md$", f)
            if m:
                vistos.add(m.group(1))
    return vistos


def main():
    pedido = json.load(open(PEDIDO, encoding="utf-8"))
    estado = json.load(open(ESTADO, encoding="utf-8")) if os.path.exists(ESTADO) else {"busquedas": {}, "inv": {}, "bajados": {}, "descartados": {}}
    hoy = date.today().year
    if os.environ.get("GITHUB_ACTIONS"):
        subprocess.run(["git", "-C", RAIZ, "config", "merge.directoryRenames", "false"])
    diag = {}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pg = nav.new_page(locale="es-CR")
        # 0. Índices oficiales por artículo
        for x in pedido.get("indices", []):
            if estado.setdefault("indices", {}).get(x["norma"], {}).get("paginas", 0) < x.get("minimo", 1):
                try:
                    estado["indices"][x["norma"]] = indice(pg, x["url"])
                    print(f"{x['norma']}: {estado['indices'][x['norma']]['paginas']} páginas, {sum(map(len, estado['indices'][x['norma']]['articulos'].values()))} citas", flush=True)
                except Exception as ex:
                    print(f"índice de {x['norma']}: {str(ex)[:300]}", flush=True)
                guardar(estado)
            if pedido.get("carpeta_indice"):   # lo que el índice cita y no está en la biblioteca también se baja
                for filas in estado["indices"].get(x["norma"], {}).get("articulos", {}).values():
                    for i, num, fecha in filas:
                        if re.match(r"(C|OJ)-\d", num):
                            v = estado["inv"].setdefault(i, {"numero": num, "fecha": "/".join(reversed(fecha.split("-"))), "consultante": "", "institucion": "", "consultas": []})
                            v["indice"] = x["norma"]
                            if estado["descartados"].get(i):
                                estado["descartados"].pop(i)
                guardar(estado)
        # 1. Inventario
        for c in pedido["consultas"]:
            for anio in (range(c["desde"], c.get("hasta", hoy) + 1) if "desde" in c else [""]):
                clave = f"{c['q']}|{anio}"
                if clave in estado["busquedas"] or not tiempo():
                    continue
                r, total_sinalevi, paginas = todo_el_anio(pg, anio) if c.get("todos") else busqueda(pg, c["q"], anio, diag, c.get("por_numero", False))
                time.sleep(3)
                if r is None:
                    estado["busquedas"][clave] = "sin respuesta"
                else:
                    dict_n = 0
                    for (tipo, num, fecha, cons, inst), i in r:
                        sigla = {"Dictamen": "C", "Opinión Jurídica": "OJ", "Opinión Legal": "OL"}.get(tipo.strip())   # la opinión legal lleva numeración propia
                        if not sigla:
                            estado.setdefault("otros_tipos", {})[i] = [tipo, num, fecha]
                            continue
                        if sigla != "C" and not pedido.get("opiniones"):
                            continue
                        oj = sigla != "C"
                        dict_n += 1
                        if not c.get("todos") or not estado["inv"].get(i, {}).get("norma"):   # lo ya examinado para esta norma no se baja otra vez
                            estado["descartados"].pop(i, None)
                        if i not in estado["inv"]:
                            num = re.match(r"\d+", num.strip()).group(0) if oj else num.strip().replace(" ", "")
                            estado["inv"][i] = {"numero": f"{sigla}-{num.zfill(3)}-{fecha[-4:]}", "fecha": fecha, "consultante": cons.strip(),
                                                "institucion": inst.strip(), "consultas": [] if c.get("todos") else [c["q"]]}
                        elif not c.get("todos") and c["q"] not in estado["inv"][i]["consultas"]:
                            estado["inv"][i]["consultas"].append(c["q"])
                        if c.get("norma"):   # la consulta busca una norma: va a la carpeta del índice, pero el texto debe cumplir «exige»
                            estado["inv"][i]["norma"] = c["norma"]
                    completo = (f" · INCOMPLETO: SINALEVI anuncia {total_sinalevi}" if len(r) + sum(x[2].endswith(str(anio)) for x in SIN_TEXTO.values()) < (total_sinalevi or 0) else "") if c.get("todos") else f" · INCOMPLETO: llegó al tope de {TOPE}" if len(r) >= TOPE else ""
                    estado["busquedas"][clave] = f"{len(r)} resultados ({dict_n} dictámenes) en {paginas} página(s){completo}"
                print(f"«{c['q']}» {anio}: {estado['busquedas'].get(clave)}", flush=True)
                guardar(estado)
        # 2. Descarga
        exige = [re.compile(e, re.I) for e in dict.fromkeys(c["exige"] for c in pedido["consultas"])]
        tanda = 0
        presentes = ya_en_biblioteca()
        carpeta = os.path.join(PGR, pedido["carpeta"], "Por clasificar")   # la carpeta definitiva es el punto jurídico resuelto: se decide al leerlo
        os.makedirs(carpeta, exist_ok=True)
        c_ind = os.path.join(PGR, pedido.get("carpeta_indice") or pedido["carpeta"], "Por clasificar")
        os.makedirs(c_ind, exist_ok=True)
        for i, v in sorted(estado["inv"].items(), key=lambda kv: ("1" if kv[1].get("indice") else "0") + kv[1]["fecha"][-4:] + kv[1]["fecha"][3:5] + kv[1]["fecha"][:2], reverse=True):
            if not (exige or v.get("indice")) or i in estado["bajados"] or i in estado["descartados"] or not tiempo():
                continue
            if v["numero"] in presentes:
                estado["bajados"][i] = "ya estaba"
                continue
            try:
                url, c = texto(pg, i)
                time.sleep(3)
                if len(c) < 500:
                    raise RuntimeError("texto vacío")
            except Exception as ex:
                print(f"  {v['numero']}: {str(ex)[:120]}", flush=True)
                try:
                    nav.close()
                except Exception as ex2:
                    print(f"  cierre: {ex2}", flush=True)
                nav = pw.chromium.launch()
                pg = nav.new_page(locale="es-CR")
                continue
            if not v.get("indice") and not any(e.search(c) for e in exige):
                estado["descartados"][i] = "no cita la norma"
                if pedido.get("guardar_todo"):
                    general(estado, pedido, i, v, url, c)
                    tanda += 1
                    if tanda % 150 == 0:
                        publicar(tanda)
                guardar(estado)
                continue
            cuerpo = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t\u00a0]+\n", "\n", c))
            q = lambda s: str(s or "").replace('"', "'")
            clase = clase_de(v["numero"])
            fm = ["---", f'numero: "{v["numero"]}"', f'tipo: "{clase} de la Procuraduría General de la República"', f'fecha: "{iso(v["fecha"])}"',
                  f'consultante: "{q(v["consultante"])}"', f'institucion: "{q(v["institucion"])}"', f'materia: "{pedido.get("materia_indice") if v.get("indice") or v.get("norma") else pedido["materia"]}"',
                  f'temas: "{q("; ".join(v["consultas"] or [v.get("indice", "")]))}"', f'enlace: "{url}"', f'descargado: "{date.today().isoformat()}"', "---", ""]
            os.makedirs(c_ind if v.get("indice") or v.get("norma") else carpeta, exist_ok=True)   # al subir una tanda, Git quita la carpeta si quedó vacía
            open(os.path.join(c_ind if v.get("indice") or v.get("norma") else carpeta, f"{clase} {v['numero']}.md"), "w", encoding="utf-8").write("\n".join(fm) + f"# {clase} {v['numero']}\n\n" + cuerpo + "\n")
            estado["bajados"][i] = v["numero"]
            presentes.add(v["numero"])
            print(f"  bajado {v['numero']}", flush=True)
            guardar(estado)
            tanda += 1
            if tanda % 40 == 0:
                publicar(tanda)
        # 3. Acervo general: lo ya examinado que no cita la norma también se conserva, si el pedido lo dice
        for i in sorted(estado["descartados"], key=lambda i: "".join(reversed(estado["inv"][i]["fecha"].split("/"))), reverse=True) if pedido.get("guardar_todo") else []:
            v = estado["inv"][i]
            if i in estado.setdefault("generales", {}) or not tiempo():
                continue
            if v["numero"] in presentes:
                estado["generales"][i] = "ya estaba"
                continue
            try:
                url, c = texto(pg, i)
                time.sleep(3)
                if len(c) < 500:
                    raise RuntimeError("texto vacío")
            except Exception as ex:
                print(f"  {v['numero']}: {str(ex)[:120]}", flush=True)
                try:
                    nav.close()
                except Exception as ex2:
                    print(f"  cierre: {ex2}", flush=True)
                nav = pw.chromium.launch()
                pg = nav.new_page(locale="es-CR")
                continue
            general(estado, pedido, i, v, url, c)
            presentes.add(v["numero"])
            guardar(estado)
            tanda += 1
            if tanda % 150 == 0:
                publicar(tanda)
        nav.close()
    guardar(estado)
    faltan = [v["numero"] for i, v in estado["inv"].items() if i not in estado["bajados"] and i not in estado["descartados"]]
    sin = [k for k, v in estado["busquedas"].items() if v.startswith("sin respuesta") or "INCOMPLETO" in v]
    nuevos = sum(1 for v in estado["bajados"].values() if v != "ya estaba")
    open(INFORME, "w", encoding="utf-8").write(
        f"# Dictámenes de la PGR por norma · {date.today().isoformat()}\n\n"
        f"Inventario: {len(estado['inv'])} dictámenes. Bajados nuevos: {nuevos}. Ya estaban: {len(estado['bajados']) - nuevos}. "
        f"Descartados (no citan la norma): {len(estado['descartados'])}. Pendientes: {len(faltan)}.\n\n"
        + "## Búsquedas\n\n" + "\n".join(f"- {k}: {v}" for k, v in sorted(estado["busquedas"].items())) + "\n\n"
        + f"## Paginador de SINALEVI\n\n```\n{diag.get('paginador', '(no se leyó)')}\n```\n\n"
        + ("## Sin respuesta (se reintenta en la próxima corrida)\n\n" + "\n".join(f"- {k}" for k in sin) + "\n" if sin else ""))
    for k in sin:
        estado["busquedas"].pop(k)
    guardar(estado)
    print(f"Inventario {len(estado['inv'])}; bajados nuevos {nuevos}; pendientes {len(faltan)}", flush=True)


if __name__ == "__main__":
    main()
