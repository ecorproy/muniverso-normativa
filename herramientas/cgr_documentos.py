"""Documentos de la Contraloría General de la República (CGR) para el acervo.

Fuente: el «Buscador de documentos | CGR» (cgrbuscador.cgr.go.cr), que es público y
ofrece la exportación de resultados en CSV. Los PDF se bajan del repositorio oficial
(cgrfiles.cgr.go.cr u objectstorage de la CGR) y se convierten a texto con pdftotext.

Dos corrientes, en este orden:
  1. Todos los «CRITERIOS Y PRONUNCIAMIENTOS» y demás documentos de criterio general.
  2. Los documentos útiles de cada municipalidad, concejo municipal de distrito,
     federación, comité cantonal, IFAM y UNGL que la CGR tenga en su buscador.

Reanudable: lleva la cuenta en herramientas/cgr_estado.json y se detiene al agotar
MINUTOS. No evade protecciones: si el sitio responde con una verificación antibots,
un 403 o un 429, se detiene y lo deja escrito en el reporte.
"""
import csv, datetime as dt, io, json, os, pathlib, re, subprocess, sys, tempfile, time, unicodedata
import urllib.parse, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BASE = RAIZ / "Criterios de la Contraloría (CGR)"
ESTADO = RAIZ / "herramientas" / "cgr_estado.json"
REPORTE = RAIZ / "herramientas" / "ultimo_cgr.md"
BUSCADOR = "https://cgrbuscador.cgr.go.cr/BuscadorWebCGR/"
MINUTOS = float(os.environ.get("MINUTOS", "50"))
MAXIMO = int(os.environ.get("MAXIMO", "800"))
PAUSA = 2.0
INICIO = time.time()
AGENTE = "Mozilla/5.0 (compatible; Muniverso-acervo/1.0; +https://github.com/ecorproy/muniverso-normativa)"

# Tipo documental (como lo escribe la CGR) -> carpeta del acervo. Lo que no está aquí no se baja.
CARPETA = {}
for t in ["CRITERIOS Y PRONUNCIAMIENTOS", "OFICIOS DE CARACTER PREVENTIVO", "OPINIONES Y SUGESTIONES",
          "OFICIO DE REMISION DE OPINIONES Y SUGESTIONES", "NORMATIVA PARA ENTES FISCALIZADOS", "GUIAS TECNICAS",
          "OFICIO DE ASESORIA DE LA HACIENDA PUBLICA", "DICTAMENES", "CRITERIOS SOBRE PROYECTOS DE LEY"]:
    CARPETA[t] = "Criterios y pronunciamientos"
for t in ["RESOLUCIONES DE RECURSOS DE APELACION", "RESOLUCIONES DE RECURSOS DE OBJECION AL CARTEL",
          "RESOLUCION DE ADICION Y ACLARACION", "RESOLUCIONES DE RECHAZO AL TRAMITE DE RECURSOS PRESENTADOS EN LA CGR",
          "RESOLUCION DE RECURSO DE REVOCATORIA", "RECURSOS DE RECONSIDERACION Y REVOCATORIA CON APELACION EN SUBSIDIO",
          "AUTORIZACIONES DE CONTRATACIÓN DIRECTA", "AUTORIZACIONES DE CONTRATACIÓN SIN CONTENIDO PRESUPUESTARIO",
          "PRORROGA DE AUTORIZACIONES DE CONTRATACIÓN DIRECTA", "AUTORIZACIONES VARIAS", "CONTRATOS Y/O ADDENDA",
          "LEVANTAMIENTOS DE PROHIBICION PARA PARTICIPAR COMO OFERENTES"]:
    CARPETA[t] = "Contratación pública"
for t in ["PRESUPUESTO INICIAL", "PRESUPUESTO INICIAL (CLASE INACTIVA)", "PRESUPUESTO EXTRAORDINARIO",
          "OTROS OFICIOS RELACIONADOS CON EXTRAORDINARIOS", "OTROS OFICIOS RELACIONADOS CON PRESUPUESTOS INICIALES",
          "AUTORIZACIONES Y APROBACIONES DE OTROS ASUNTOS PRESUPUESTARIOS",
          "OFICIO DE APROBACION DEL PRESUPUESTO DE BENEFICIOS PATRIMONIALES GRATUITOS Y SIN CONTRAPRESTACION A SUJETOS PRIVADOS"]:
    CARPETA[t] = "07 Presupuesto municipal"
for t in ["INFORME U OFICIO SOBRE PROCESO DE NOMBRAMIENTO DEL AUDITOR Y SUBAUDITOR INTERNO",
          "INFORME U OFICIO SOBRE NOMBRAMIENTO INTERINO DEL AUDITOR O SUBAUDITOR INTENO",
          "INFORME U OFICIO SOBRE REGLAMENTOS DE ORGANIZACIÓN Y FUNCIONAMIENTO DE LAS AUDITORÍAS",
          "REGLAMENTO DE ORGANIZACION Y FUNCIONAMIENTO DE LAS AUDITORIAS INTERNAS",
          "INFORME, OFICIO O DICTAMEN SOBRE SUSPENCIÓN O DESTITUCIÓN DEL AUDITOR O SUBAUDITOR (ART. 15 LOCGR)",
          "OFICIO DE ATENCION DE CONFLICTO"]:
    CARPETA[t] = "Auditoría interna"
for t in ["INFORMES DE AUDITORIA", "INFORMES DE FISCALIZACIONES", "INFORMES DE SEGUIMIENTO DE LA GESTION PUBLICA",
          "OFICIO DE REMISION DE INFORME DE AUDITORIA", "OFICIO DE REMISION DE INFORMES", "OFICIO DE REMISION DE REPORTE DE AUDITORIA",
          "OFICIO DE REMISION DE REPORTE DE FISCALIZACION", "REPORTE DE AUDITORIA", "REPORTE DE FISCALIZACION",
          "OFICIO CON ORDEN", "OFICIO CON ADVERTENCIA", "RELACION DE HECHOS", "OFICIO TRASLADO A LA ADMINISTRACION",
          "OFICIO TRASALADO A LA ADMINISTRACION", "LEVANTAMIENTO DE INCOMPATIBILIDAD (LEY 8422 LCCEI)", "CANONES"]:
    CARPETA[t] = "Fiscalización e informes"

GENERALES = ["CRITERIOS Y PRONUNCIAMIENTOS", "OFICIOS DE CARACTER PREVENTIVO", "OPINIONES Y SUGESTIONES",
             "NORMATIVA PARA ENTES FISCALIZADOS", "GUIAS TECNICAS", "OFICIO DE ASESORIA DE LA HACIENDA PUBLICA", "DICTAMENES"]
MUNICIPAL = re.compile(r"MUNICIPALIDAD|CONCEJO MUNICIPAL|FEDERACION|GOBIERNOS LOCALES|COMITE CANTONAL|"
                       r"FOMENTO Y ASESORIA MUNICIPAL|INTERMUNICIPAL|LIGA DE MUNICIPALIDADES|CONFEDERACION")


class Bloqueo(Exception):
    pass


class SinRespuesta(Exception):
    pass


def pedir(url, binario=False, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            with urllib.request.urlopen(req, timeout=90) as r:
                datos = r.read()
            if not binario:
                texto = datos.decode("utf-8", "replace")
                if re.search(r"(?i)captcha|cf-chl|are you a robot|verifica que eres humano", texto[:5000]):
                    raise Bloqueo(f"verificación antibots en {url[:90]}")
                return texto
            return datos
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                raise Bloqueo(f"HTTP {e.code} en {url[:90]}")
            if i == intentos - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if i == intentos - 1:
                raise
        time.sleep(5 * (i + 1))


def consulta(faceta, pagina=1, csv_=True):
    q = {"searchFacet": "", "searchFacetString": faceta, "tipoFacet": "", "searchText": "", "searchText1": "",
         "searchText2": "", "select1": " ", "select2": " ", "fInicio": "", "fFinal": "", "recurrido": "",
         "searchEsp": "", "pageAct": str(pagina)}
    return BUSCADOR + ("testcsv?" if csv_ else "queryGET?") + urllib.parse.urlencode(q)


def listar(faceta):
    """Todas las filas de una faceta. La exportación CSV de la CGR entrega solo las 2000 más
    recientes y no pagina, así que si hay más se parte por año (faceta «anno»)."""
    def una(f):
        texto = pedir(consulta(f))
        m = re.search(r"Cantidad Documentos;\s*(\d+)", texto)
        total = int(m.group(1)) if m else 0
        filas = []
        for linea in texto.splitlines():
            if not re.match(r"\d+;https?://", linea):
                continue
            c = [x.strip() for x in linea.split(";")]
            c += [""] * (9 - len(c))
            filas.append({"url": c[1], "fecha": c[2], "publicacion": c[3], "institucion": c[4], "emite": c[5],
                          "tipo": c[6], "proceso": c[7], "asunto": ";".join(c[8:]).strip(" ;")})
        return filas, total
    filas, total = una(faceta)
    if total > len(filas):
        filas = []
        for anno in range(2000, dt.date.today().year + 1):
            time.sleep(PAUSA)
            parte, n = una(f"{faceta}anno:{anno}|")
            filas += parte
    vistos, unicas = set(), []
    for f in filas:
        s = sigyd(f["url"])
        if s not in vistos:
            vistos.add(s)
            unicas.append(f)
    return unicas, total


def facetas_municipales():
    html = pedir(BUSCADOR + "buscar")
    vistas = re.findall(r'queryGET\?searchFacet=institucion%3a([^&"]+)&', html)
    nombres = sorted({urllib.parse.unquote_plus(v) for v in vistas})
    return [n for n in nombres if MUNICIPAL.search(n)]


def alternativas(url):
    """El buscador da a veces http:// o rutas viejas; se prueban las equivalentes oficiales."""
    u = url.replace("http://", "https://")
    out = []
    m = re.search(r"docs_cgr/(\d{4})/(?:SIGYD_D/)?(SIGYD_D_\d+)\.pdf", u) or re.search(r"/o/(\d{4})/(?:SIGYD_D/)?(SIGYD_D_\d+)\.pdf", u)
    if m:
        a, s = m.groups()
        out += [f"https://objectstorage.us-ashburn-1.oraclecloud.com/n/idgw2meh0jqi/b/cgr_docs_pub_pro/o/{a}/SIGYD_D/{s}.pdf",
                f"https://cgrfiles.cgr.go.cr/publico/docs_cgr/{a}/{s}.pdf",
                f"https://cgrfiles.cgr.go.cr/publico/docs_cgr/{a}/SIGYD_D/{s}.pdf"]
    out.append(u)
    return list(dict.fromkeys(out))


def bajar_pdf(fila):
    ultimo = None
    for u in alternativas(fila["url"]):
        try:
            datos = pedir(u, binario=True, intentos=2)
            if datos[:4] == b"%PDF":
                fila["url"] = u
                return datos
        except Bloqueo:
            raise
        except Exception as e:
            ultimo = e
    raise ultimo or RuntimeError("sin PDF")


def sigyd(url):
    m = re.search(r"(SIGYD_D_\d+)", url)
    return m.group(1) if m else url.rsplit("/", 1)[-1].replace(".pdf", "")


def ya_en_acervo():
    vistos = set()
    for p in BASE.rglob("*.md"):
        cab = p.read_text(encoding="utf-8", errors="ignore")[:1500]
        for m in re.finditer(r"SIGYD_D_\d+", cab):
            vistos.add(m.group(0))
    return vistos


PIE = re.compile(r"(?m)^(?:- ?\d{1,3} ?)?Contraloría General de la República\n"
                 r"T: \(506\) 2501-8000[,.]?(?: F: \(506\) 2501-8100)? ?C: contraloria\.general@cgr(?:cr)?\.go\.cr\n"
                 r"(?:http://www\.cgr\.go\.cr/ )?Apdo\. 1179-1000, San José, ?Costa Ricaé?(?:\n|\Z)")


def a_texto(pdf):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(pdf)
        f.flush()
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", f.name, "-"], capture_output=True, timeout=180)
    t = r.stdout.decode("utf-8", "replace")
    t = re.sub(r"[\u200b\u200c\u200d\ufeff\u00ad\u202a-\u202e]", "", t)
    t = t.replace("\x0c", "")   # salto de página de pdftotext
    t = re.sub(r"[ \t]+\n", "\n", t)
    # Pie de página que la CGR repite en cada hoja (con o sin número de fax; a veces pegado al número de página).
    t = PIE.sub("", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    # Cédulas de identidad o jurídicas sueltas en el texto: se omiten.
    t = re.sub(r"\b\d-\d{3,4}-\d{3,4}\b", "[cédula omitida]", t)
    return t.strip()


def numero(fila, texto):
    asunto = fila["asunto"]
    m = re.search(r"\bR-[A-Z]{2,5}(?:-SICOP)?-\d{3,5}-\d{4}\b", asunto + " " + texto[:500])
    if m:
        return m.group(0)
    anno = fila["fecha"][-4:] if re.search(r"\d{4}$", fila["fecha"]) else ""
    cab = texto[:2500]
    of = re.search(r"(?:oficio|OFICIO)\s*N[º°o.]*\s*\n*\s*(\d{3,6})", cab) or re.search(r"\n\s*(\d{4,6})\s*\n", cab)
    cod = re.search(r"\b((?:DFOE|DJ|DCA|DCP|DC|DGA|DFOE-[A-Z]{2,4})(?:-[A-Z]{2,5})?-\d{3,5})\b", cab)
    if cod and of:
        return f"{cod.group(1)} ({of.group(1)})-{anno}"
    if cod:
        return f"{cod.group(1)}-{anno}"
    if of:
        return f"Oficio {of.group(1)}-{anno}"
    return sigyd(fila["url"])


def limpio(nombre):
    return re.sub(r'[\\/:*?"<>|]+', "-", nombre).strip()[:150]


def titulo(s):
    return s[:1] + s[1:].lower() if s.isupper() else s


def fecha_iso(f):
    """DD/MM/AAAA → AAAA-MM-DD, el formato del campo «fecha» en todo el acervo."""
    return "-".join(reversed(f.split("/"))) if re.fullmatch(r"\d{2}/\d{2}/\d{4}", f) else f


# Clase de los «Criterios y pronunciamientos» (reglas explicadas en el README de la carpeta).
def _plano(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


_ASUNTO = re.compile(r"\brechaz|\bprevenci|\bpreviene|\binadmis|archivo (?:sin|de la (?:consulta|gestion|solicitud))|se archiva (?:la )?(?:consulta|gestion|solicitud)")
_PROYECTO = re.compile(r"proyecto de ley|expediente (?:legislativo )?n? ?\d\d \d{3}\b")
_ALGUNA = re.compile(r"\brechaz|\bprevien|\bprevenci|archivo sin mas tramite|se archiva")


def clase(fila, texto):
    a, t = _plano(fila["asunto"]), _plano(texto)
    if _plano(fila["proceso"]) == "atencion de proyectos de ley" or _PROYECTO.search(a):
        return "opinión sobre proyecto de ley"
    m = re.search(r"\basunto (.{0,260})", t[:3000])
    encabezado = re.split(r"\bse refiere\b|\bnos referimos\b|\ben atencion\b|\bme refiero\b", m.group(1))[0] if m else ""
    if _ASUNTO.search(a) or _ASUNTO.search(encabezado):
        return "rechazo o prevención"
    return "por revisar" if _ALGUNA.search(t) else "criterio"


def guardar(fila, texto, corriente):
    carpeta = CARPETA[fila["tipo"]]
    num = numero(fila, texto)
    destino = BASE / carpeta / f"CGR {limpio(num)}.md"
    if destino.exists() and sigyd(fila["url"]) not in destino.read_text(encoding="utf-8", errors="ignore")[:1500]:
        previo = destino.read_text(encoding="utf-8", errors="ignore").partition("\n---\n")[2]
        if re.sub(r"\W+", "", previo.split("\n", 1)[-1]) == re.sub(r"\W+", "", texto):
            return destino   # mismo número y mismo texto: la CGR lo publica con dos códigos; no se duplica
        destino = BASE / carpeta / f"CGR {limpio(num)} {sigyd(fila['url'])}.md"
    esc = lambda s: s.replace("\\", "/").replace('"', "'")
    ficha = [
        "---",
        f'numero: "{esc(num)}"',
        f'tipo: "{esc(titulo(fila["tipo"]))}"',
        f'fecha: "{fecha_iso(fila["fecha"])}"',
        f'publicacion: "{fila["publicacion"]}"',
        f'emisor: "Contraloría General de la República, {esc(fila["emite"])}"',
        f'institucion: "{esc(fila["institucion"])}"',
        f'proceso: "{esc(titulo(fila["proceso"]))}"',
        f'asunto: "{esc(fila["asunto"])[:900]}"',
        f'enlace: "{fila["url"]}"',
        f'sigyd: "{sigyd(fila["url"])}"',
        f'corriente: "{corriente}"',
        *([f'clase: "{clase(fila, texto)}"'] if carpeta == "Criterios y pronunciamientos" else []),
        f'descargado: "{dt.date.today().isoformat()}"',
        "---",
        f"# {titulo(fila['tipo'])} {num} de la Contraloría General de la República",
        "",
        texto,
        "",
    ]
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("\n".join(ficha), encoding="utf-8")
    return destino


def guardar_estado(estado, hechos, sin_texto):
    estado["hechos"] = sorted(hechos)
    estado["sin_texto"] = sorted(sin_texto)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=0), encoding="utf-8")


def main():
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {"hechos": [], "sin_texto": [], "fallas": {}}
    hechos = set(estado["hechos"]) | ya_en_acervo()
    sin_texto = set(estado.get("sin_texto", []))
    log, nuevos, alto = [], [], None
    fallas_seguidas = 0
    try:
        tareas = [(f"tipodocumento:{t}|", "criterio general", None) for t in GENERALES]
        munis = facetas_municipales()
        tareas += [(f"institucion:{n}|", "municipal", n) for n in munis]
        log.append(f"Facetas municipales en el buscador: {len(munis)}")
        for faceta, corriente, inst in tareas:
            if time.time() - INICIO > MINUTOS * 60 or len(nuevos) >= MAXIMO:
                break
            try:
                filas, total = listar(faceta)
            except Bloqueo:
                raise
            except Exception as e:
                log.append(f"- {faceta.rstrip('|')}: no se pudo listar ({str(e)[:80]})")
                fallas_seguidas += 1
                if fallas_seguidas >= 3:
                    raise SinRespuesta("el buscador de la CGR dejó de responder")
                continue
            fallas_seguidas = 0
            utiles = [f for f in filas if f["tipo"] in CARPETA and sigyd(f["url"]) not in hechos and sigyd(f["url"]) not in sin_texto]
            if corriente == "criterio general":
                utiles = [f for f in utiles if f["tipo"] != "CRITERIOS SOBRE PROYECTOS DE LEY"]
            log.append(f"- {faceta.rstrip('|')}: {total} en el buscador, {len(utiles)} por bajar")
            print(log[-1], flush=True)
            for f in utiles:
                if time.time() - INICIO > MINUTOS * 60 or len(nuevos) >= MAXIMO:
                    break
                sid = sigyd(f["url"])
                try:
                    pdf = bajar_pdf(f)
                    texto = a_texto(pdf)
                    fallas_seguidas = 0
                except Bloqueo:
                    raise
                except Exception as e:
                    estado["fallas"][sid] = str(e)[:200]
                    fallas_seguidas += 1
                    if fallas_seguidas >= 5:
                        raise SinRespuesta("el repositorio de PDF de la CGR dejó de responder")
                    continue
                if len(re.sub(r"\s", "", texto)) < 200:
                    sin_texto.add(sid)
                    continue
                destino = guardar(f, texto, corriente)
                hechos.add(sid)
                nuevos.append(str(destino.relative_to(RAIZ)))
                if len(nuevos) % 25 == 0:
                    guardar_estado(estado, hechos, sin_texto)
                    print(f"  {len(nuevos)} bajados", flush=True)
                time.sleep(PAUSA)
    except (Bloqueo, SinRespuesta) as b:
        alto = str(b)
    except Exception as e:
        alto = f"error inesperado: {str(e)[:200]}"
    guardar_estado(estado, hechos, sin_texto)
    hoy = dt.date.today().isoformat()
    cab = [f"# Documentos de la CGR · {hoy}", "",
           "Origen: Buscador de documentos de la CGR (https://cgrbuscador.cgr.go.cr/BuscadorWebCGR/buscar), exportación CSV.", "",
           f"Bajados nuevos: {len(nuevos)}. Total en el acervo (por SIGYD): {len(hechos)}. Sin texto (escaneados): {len(sin_texto)}. Fallas: {len(estado['fallas'])}."]
    if alto:
        cab += ["", f"DETENIDO: {alto}. No se insistió; sigue en la próxima corrida."]
    REPORTE.write_text("\n".join(cab + ["", "## Búsquedas", ""] + log + ["", "## Nuevos", ""] + [f"- {n}" for n in nuevos[:500]]) + "\n", encoding="utf-8")
    print("\n".join(cab))


if __name__ == "__main__":
    main()
