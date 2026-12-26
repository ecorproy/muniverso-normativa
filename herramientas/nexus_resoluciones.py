#!/usr/bin/env python3
"""Sentencias de NexusPJ (Poder Judicial) sobre recursos municipales, por tema.

Usa la misma interfaz pública que el buscador de nexuspj.poder-judicial.go.cr (búsqueda y documento), una petición
a la vez y con pausa. Solo sentencias completas («sen-…»); las marcadas como protegidas por el Poder Judicial no se bajan.
Si el sitio deja de responder con datos (por ejemplo, una verificación anti-robots), se detiene sin evadirla.
Reanudable: herramientas/nexus_estado.json guarda lo ya bajado y la página de cada consulta.

Uso: nexus_resoluciones.py [--max 300] [--pausa 3] [--paginas 20]
"""
import argparse, datetime, html, json, os, pathlib, re, sys, time, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archivista as A  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ESTADO = RAIZ / "herramientas" / "nexus_estado.json"
API = "https://nexuspj.poder-judicial.go.cr/api/"
AGENTE = "Muniverso/1.0 (normativa municipal de Costa Rica; github.com/ecorproy/muniverso-normativa)"

# Tema → consultas (sintaxis del buscador de Nexus). El orden importa: una sentencia queda en el primer tema que la halla.
TEMAS = {
    # Resoluciones sobre control de armas, derecho a la paz y límites de la potestad reglamentaria, por número. Pedido de
    # Edward Cortés García, 23-12-2026. Con «numeros» en FILTROS solo se guardan esas resoluciones, no las que las citan.
    "Armas, paz y potestad reglamentaria": [
        '"2008014193"', '"2008-014193"', '"2007016492"', '"2007-016492"',
        '"2007011155"', '"2007-011155"', '"2019009220"', '"2019-009220"',
        '"2013003472"', '"2013-003472"', '"2026023502"', '"2026-023502"',
        '"2024026872"', '"2024-026872"', '"2022019110"', '"2022-019110"',
        '"2001008239"', '"2001-008239"', '"2004009992"', '"2004-009992"',
        '"1995000031"', '"0031-95"', '"000393-F-S1-2024"', '"00393-2024"',
        '"14193-08"', '"14193-2008"', '"derecho a la paz" AND uranio', '"derecho a la paz" AND armas', '"16492-07"', '"16492-2007"',
        '"Reglamento a la Ley de Armas y Explosivos"', '"11155-07"', '"11155-2007"', '"interdicción de la arbitrariedad" AND "potestad reglamentaria"',
        '"23502-2026"', '"quemas agrícolas"', '"26872-2024"', '"8239-01"', '"8239-2001"', '"9992-04"', '"9992-2004"'],
    # Derecho de autor y artículo 47 constitucional, por número: votos citados en el dictamen C-276-2007 y en la línea sobre
    # autorización de repertorio musical para licencias municipales. Pedido de Edward Cortés García, 24-12-2026.
    "Propiedad intelectual": ['"4642-95"', '"172-95"', '"2000-09993"'],
    "Potestad disciplinaria en el empleo público": ['"2001-00192"', '"00192 - 2001"', '"2000-00391"', '"00391 - 2000"',
        '"1994004059"', '"4059-94"'],
    # Colegios profesionales: votos que cita el análisis del proyecto de ley 25.950 (tarifas mínimas, timbres, exámenes de
    # incorporación, reserva de ley). Pedido de Edward Cortés García, 18-12-2026. Solo Sala Constitucional.
    "Colegios profesionales": ['"tarifas mínimas" AND colegio', '"aranceles" AND "colegios profesionales"', '"honorarios mínimos" AND colegio',
                               '"colegiatura obligatoria"', '"examen de incorporación"', '"timbre" AND "colegio profesional"',
                               '"profesiones liberales" AND "reserva de ley"', '"Ley Orgánica del Colegio de Cirujanos Dentistas" AND tarifas',
     '"2022029474"', '"29474-2022"', '"2022-029474"', '"1995005561"', '"5561-95"', '"2005001819"', '"1819-2005"', '"1819-05"',
     '"arancel" AND "honorarios" AND "libre competencia"', '"tarifa mínima" AND "colegio profesional"', '"colegios profesionales" AND "corporaciones"'],
    # Reajuste de precios en contratación pública (pedido de la jefatura de la Asesoría Jurídica de Escazú, 9-12-2026, para un
    # módulo de cálculo de reajustes). Va primero por urgencia.
    "Reajuste de precios": ['"reajuste de precios"', '"reajustes de precios"', '"reajuste de precio"', '"revisión de precios" AND contrato',
                            '"fórmula de reajuste"', '"equilibrio económico" AND reajuste', '"equilibrio financiero" AND reajuste',
                            '"índices de precios" AND contrato AND reajuste'],
    # Sentencias en que es parte la Municipalidad de Escazú (pedido de la Asesoría Jurídica, 8-12-2026). Va primero para no esperar
    # a que se agoten los temas generales; las del TCA el archivista las reubica igual por serie.
    "Municipalidad de Escazú": ['"Municipalidad de Escazú"', '"Municipalidad del Cantón de Escazú"', '"Concejo Municipal de Escazú"',
                                '"Alcaldía de Escazú"', '"Alcalde de Escazú"'],
    "Paridad de género municipal": ['"paridad" AND "concejo municipal"', '"paridad de género" AND municipalidad', '"paridad" AND regidora',
                                    '"paridad" AND alcaldía', '"paridad" AND vicealcaldía', '"alternancia" AND "concejo municipal"',
                                    '"paridad" AND sindicatura', '"paridad" AND "concejo de distrito"'],
    "Apelación por inadmisión": ['"apelación por inadmisión" AND municipal', '"apelación por inadmisión" AND "acuerdo municipal"',
                                 '"apelación por inadmisión" AND alcalde', '"apelación por inadmisión" AND concejo',
                                 '"por inadmisión" AND "jerarca impropio"'],
    "Apelación contra actos de funcionarios municipales": ['"recurso de apelación" AND "servidor municipal"', '"recurso de apelación" AND "funcionario municipal"',
                                                           '"recurso de apelación" AND "trabajador municipal"', '"jerarca impropio" AND "funcionario municipal"'],
    "Veto municipal": ['"veto" AND alcalde AND acuerdo', '"veto" AND alcaldía', '"veto" AND "acuerdo municipal"', '"veto" AND "concejo municipal"'],
    "Apelación contra acuerdos del Concejo": ['"recurso de apelación" AND "acuerdo municipal"', '"apelación" AND "acuerdo del concejo"',
                                              '"jerárquico impropio" AND "concejo municipal"'],
    "Apelación contra actos del alcalde": ['"recurso de apelación" AND "alcalde municipal"', '"jerarquía impropia" AND alcalde',
                                           '"jerárquico impropio" AND alcaldía'],
    "Jerarquía impropia municipal": ['"jerarca impropio municipal"', '"jerarquía impropia municipal"', '"jerarca impropio" AND municipal',
                                     '"jerarca impropio" AND municipalidad', '"jerarquía impropia" AND municipalidad', '"jerárquico impropio" AND municipal'],
    # ——— Temas del Examen de Excelencia del Colegio de Abogados, para los «Mapas del Derecho» de Lexcelencia (pedido de
    # Edward Cortés García, 19-12-2026). Van al final: las prioridades municipales de arriba corren primero cada tanda.
    # El despacho de cada materia se fija en FILTROS; las sentencias de Sala Tercera y Sala Segunda caen en «Jurisprudencia judicial (NexusPJ)».
    "Penal - concurso ideal": ['"concurso ideal"', '"concurso ideal" AND "una sola acción"', '"unidad de acción" AND "varios delitos"'],
    "Penal - concurso material": ['"concurso material" AND penas', '"concurso real" AND delitos'],
    "Penal - ne bis in idem": ['"ne bis in idem"', '"non bis in idem"', '"doble persecución"'],
    "Penal - prescripción de la acción": ['"prescripción de la acción penal"', '"prescripción" AND "acción penal" AND plazo'],
    "Penal - prisión preventiva": ['"prisión preventiva" AND "peligro de fuga"', '"prisión preventiva" AND proporcionalidad', '"prisión preventiva" AND "peligro procesal"'],
    "Penal - error de tipo": ['"error de tipo"', '"error de prohibición"'],
    "Penal - dolo eventual": ['"dolo eventual"', '"dolo eventual" AND homicidio'],
    "Penal - comunicabilidad de circunstancias": ['"comunicabilidad de las circunstancias"', '"comunicabilidad" AND partícipe'],
    "Penal - suspensión del proceso a prueba": ['"suspensión del proceso a prueba"'],
    "Penal - desistimiento de la querella": ['"desistimiento" AND querella', '"desistimiento tácito" AND querella'],
    "Laboral - convención colectiva": ['"convención colectiva" AND "sector público"', '"convención colectiva" AND nulidad', '"convención colectiva" AND "fondos públicos"'],
    "Laboral - huelga": ['"huelga" AND "servicios esenciales"', '"huelga" AND legalidad AND trabajo'],
    "Laboral - abandono de trabajo": ['"abandono de trabajo"', '"abandono del trabajo" AND despido'],
    "Laboral - irrenunciabilidad": ['"irrenunciabilidad" AND "derechos laborales"', '"principio de irrenunciabilidad"'],
    "Familia - unión de hecho": ['"unión de hecho" AND reconocimiento', '"unión de hecho" AND requisitos', '"unión de hecho" AND patrimonio'],
    "Familia - violencia doméstica": ['"violencia doméstica" AND "medidas de protección"', '"Ley contra la Violencia Doméstica"'],
    "Familia - pensión alimentaria": ['"pensión alimentaria" AND "capacidad económica"', '"obligación alimentaria" AND cónyuge', '"pensión alimentaria" AND "mínimo vital"'],
    "Civil - accesión": ['"accesión" AND "buena fe"', '"accesión industrial"', '"accesión" AND edificación AND "terreno ajeno"'],
    "Civil - medianería": ['"medianería"', '"pared medianera"'],
    "Civil - prescripción (renuncia)": ['"renuncia" AND "prescripción" AND civil', '"prescripción negativa" AND renuncia'],
    "Civil - posesión de mala fe": ['"poseedor de mala fe"', '"posesión de mala fe" AND frutos'],
    "Comercial - letra de cambio": ['"letra de cambio" AND requisitos', '"letra de cambio" AND aval', '"título valor" AND "letra de cambio"'],
    "Comercial - actos de comercio": ['"actos de comercio"', '"acto de comercio" AND mercantil'],
    "Procesal Civil - proceso monitorio": ['"proceso monitorio"', '"monitorio dinerario"', '"proceso monitorio" AND oposición'],
    "Procesal Civil - recurso de hecho": ['"recurso de hecho" AND civil', '"apelación denegada" AND civil'],
}

# Filtros por tema: año mínimo, despachos admitidos (por fragmento del nombre) y páginas por consulta.
FILTROS = {
    "Armas, paz y potestad reglamentaria": {"desde": 1990, "paginas": 1, "despachos": ["Sala Constitucional", "Sala Primera"],
        "numeros": {(14193, 2008), (16492, 2007), (11155, 2007), (9220, 2019), (3472, 2013), (23502, 2026), (26872, 2024), (19110, 2022), (8239, 2001), (9992, 2004), (31, 1995), (393, 2024)}},
    "Propiedad intelectual": {"desde": 1990, "paginas": 1, "despachos": ["Sala Constitucional"],
        "numeros": {(4642, 1995), (172, 1995), (9993, 2000)}},
    "Potestad disciplinaria en el empleo público": {"desde": 1990, "paginas": 1, "despachos": ["Sala Segunda", "Sala Constitucional"],
        "numeros": {(192, 2001), (391, 2000), (4059, 1994)}},
    "Colegios profesionales": {"desde": 1990, "paginas": 4, "despachos": ["Sala Constitucional"]},
    "Reajuste de precios": {"desde": 1990, "paginas": 40,
                            "despachos": ["Sala Primera", "Contencioso", "Sala Constitucional", "Tribunal de Apelación", "Sala Segunda", "Civil de Hacienda"]},
    "Municipalidad de Escazú": {"desde": 2020, "paginas": 60, "municipalidad": "Escazú",
                                "despachos": ["Sala Constitucional", "Contencioso", "Sala Primera", "Sala Segunda", "Trabajo"]},
    # Examen de Excelencia: despacho de casación de cada materia. Penal → Sala Tercera y Apelación de Sentencia Penal;
    # Laboral y Familia → Sala Segunda; Civil, Comercial y Procesal Civil → Sala Primera. Desde 2000, pocas páginas por consulta.
    **{t: {"desde": 2000, "paginas": 1, "despachos": ["Sala Tercera", "Apelación de Sentencia Penal", "Tribunal de Apelación"]}
       for t in ("Penal - concurso ideal", "Penal - concurso material", "Penal - ne bis in idem", "Penal - prescripción de la acción",
                 "Penal - prisión preventiva", "Penal - error de tipo", "Penal - dolo eventual", "Penal - comunicabilidad de circunstancias",
                 "Penal - suspensión del proceso a prueba", "Penal - desistimiento de la querella")},
    **{t: {"desde": 2000, "paginas": 1, "despachos": ["Sala Segunda", "Trabajo", "Familia"]}
       for t in ("Laboral - convención colectiva", "Laboral - huelga", "Laboral - abandono de trabajo", "Laboral - irrenunciabilidad",
                 "Familia - unión de hecho", "Familia - violencia doméstica", "Familia - pensión alimentaria")},
    **{t: {"desde": 2000, "paginas": 1, "despachos": ["Sala Primera", "Civil", "Comercial"]}
       for t in ("Civil - accesión", "Civil - medianería", "Civil - prescripción (renuncia)", "Civil - posesión de mala fe",
                 "Comercial - letra de cambio", "Comercial - actos de comercio",
                 "Procesal Civil - proceso monitorio", "Procesal Civil - recurso de hecho")},
}


def anno_de(x):
    """Año de un resultado o documento de Nexus, si lo trae (campo «anno» o fecha con año de cuatro cifras)."""
    for v in (x.get("anno"), x.get("fecha"), x.get("fechaDocumento")):
        m = re.search(r"(19|20)\d{2}", str(v or ""))
        if m:
            return int(m.group(0))
    return None


def admitido(tema, x):
    f = FILTROS.get(tema)
    if not f:
        return True
    despacho = str(x.get("despacho", "")).lower()
    if despacho and not any(d.lower() in despacho for d in f["despachos"]):
        return False
    a = anno_de(x)
    if f.get("numeros"):   # pedido por número: se descarta lo que con certeza es otra resolución
        n = str(x.get("numeroDocumento") or "").strip()
        if n.isdigit() and int(n) not in {k[0] for k in f["numeros"]}:
            return False
        if n.isdigit() and a is not None and (int(n), a) not in f["numeros"]:
            return False
    return a is None or a >= f["desde"]

# Temas que solo se buscan en un despacho: los resultados de otros despachos se ignoran.
SOLO = {"Paridad de género municipal": "Sala Constitucional"}

# Despacho → carpeta raíz del repositorio (las que ya existen); el resto va a una carpeta común.
RAICES = [
    ("Contencioso Administrativo", "Jurisprudencia contencioso administrativa (TCA)"),
    ("Sala Constitucional", "Jurisprudencia constitucional (Sala Constitucional)"),
    ("Sala Primera", "Jurisprudencia de casación (Sala Primera)"),
]
OTROS = "Jurisprudencia judicial (NexusPJ)"


class Detener(Exception):
    pass


def pedir(ruta, cuerpo):
    """Una petición. Si el sitio corta la conexión, espera 2 minutos y reintenta una vez; en toda la tanda, a lo sumo 6 esperas."""
    global ESPERAS
    try:
        return _pedir(ruta, cuerpo)
    except Detener as e:
        if "sin conexión" not in str(e) or ESPERAS >= 6:
            raise
        ESPERAS += 1
        print(f"(pausa de 2 minutos: {e})", flush=True)
        time.sleep(120)
        return _pedir(ruta, cuerpo)


ESPERAS = 0


def _pedir(ruta, cuerpo):
    req = urllib.request.Request(API + ruta, data=json.dumps(cuerpo).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": AGENTE})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = r.read()
            if r.status != 200:
                raise Detener(f"{ruta}: respondió {r.status}")
    except urllib.error.HTTPError as e:
        raise Detener(f"{ruta}: respondió {e.code}")
    except urllib.error.URLError as e:
        raise Detener(f"{ruta}: sin conexión ({e.reason})")
    try:
        return json.loads(datos)
    except ValueError:
        raise Detener(f"{ruta}: no devolvió datos (posible verificación del sitio)")


def texto_de(h):
    h = re.sub(r"(?is)<(head|style|script)\b.*?</\1>|<!--.*?-->", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h\d>|</li>|</tr>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
    lineas = [re.sub(r"[ \t\r\f\v]+", " ", l).strip() for l in t.split("\n")]
    # Restos del sistema de gestión judicial (ruta del machote, símbolos sin texto).
    lineas = [l for l in lineas if not l.startswith("EV Generación de Machote") and not re.fullmatch(r"[?\s]+", l or "x")]
    salida = []
    for l in lineas:
        if l or (salida and salida[-1]):
            salida.append(l)
    return "\n".join(salida).strip()


def raiz(despacho):
    return next((r for clave, r in RAICES if clave.lower() in despacho.lower()), OTROS)


def corto(despacho):
    d = despacho.replace("Tribunal Contencioso Administrativo", "TCA").replace("Sala Constitucional", "Sala Constitucional")
    return re.sub(r"\s+", " ", d).strip()


def q(s):
    return str(s or "").replace('"', "'").replace("\n", " ").strip()


RAMAS = ("Penal", "Laboral", "Familia", "Civil", "Comercial", "Procesal Civil")


def materia_de(tema):
    """Materia de la ficha según el tema de la búsqueda: no todo lo que se baja es municipal."""
    if tema == "Reajuste de precios":
        return "Contratación pública (Reajuste de precios)"
    if tema == "Colegios profesionales":
        return tema
    if tema == "Propiedad intelectual":
        return "Constitucional (propiedad intelectual)"
    rama, sep, resto = tema.partition(" - ")
    if sep and rama in RAMAS:
        return f"{rama} ({resto})"
    return f"Municipal ({tema})"


_YA = None


def _exp(e):
    return re.sub(r"[^0-9A-Za-z]", "", e or "").upper()


def ya_guardada(numero, expediente):
    """Ruta de la misma resolución (mismo número y mismo expediente) si ya está en otra serie del acervo."""
    global _YA
    if _YA is None:
        _YA = {}
        for base in [r for _, r in RAICES] + [OTROS]:
            for p in (RAIZ / base).rglob("*.md"):
                if p.name == "README.md" or p.name.startswith("Índice "):
                    continue
                cab = p.read_text(encoding="utf-8")[:2500].split("\n---\n", 1)[0]
                num, exp = ((re.search(rf'^{c}: "(.*)"', cab, re.M) or [None, ""])[1] for c in ("numero", "expediente"))
                if num and len(_exp(exp)) >= 10 and set(_exp(exp)) != {"0"}:
                    _YA.setdefault((num, _exp(exp)), p)
    return _YA.get((numero, _exp(expediente)))


def anotar_serie(ruta, serie):
    """Agrega la serie al campo «otras_series» de una ficha que ya existe, sin escribir un segundo archivo."""
    t = ruta.read_text(encoding="utf-8")
    cab, sep, cuerpo = t.partition("\n---\n")
    m = re.search(r'^otras_series: "(.*)"$', cab, re.M)
    if m:
        if serie in m.group(1).split("; "):
            return
        cab = cab.replace(m.group(0), f'otras_series: "{m.group(1)}; {q(serie)}"')
    else:
        cab += f'\notras_series: "{q(serie)}"'
    ruta.write_text(cab + sep + cuerpo, encoding="utf-8")


# Temas ya ordenados por ratio decidendi: la búsqueda no decide la carpeta. Lo nuevo entra a «Por clasificar» y se
# ubica después de leerlo (ver «clasificacion» en la ficha).
POR_CLASIFICAR = "Por clasificar"
POR_RATIO = {("Jurisprudencia constitucional (Sala Constitucional)", t) for t in (
    "Reajuste de precios", "Apelación contra actos de funcionarios municipales", "Apelación contra actos del alcalde",
    "Apelación contra acuerdos del Concejo", "Apelación por inadmisión", "Veto municipal", "Jerarquía impropia municipal",
    "Municipalidad de Escazú", "Paridad de género municipal", "Colegios profesionales",
    "Armas, paz y potestad reglamentaria", "Potestad disciplinaria en el empleo público")}
POR_RATIO |= {("Jurisprudencia de casación (Sala Primera)", t) for t in (
    "Reajuste de precios", "Apelación contra actos de funcionarios municipales", "Apelación contra actos del alcalde",
    "Apelación contra acuerdos del Concejo", "Apelación por inadmisión", "Veto municipal", "Jerarquía impropia municipal",
    "Municipalidad de Escazú", "Procedimiento administrativo sancionador", "Cesión de créditos", "Contratación pública",
    "Laterales", "Municipal")}
POR_RATIO |= {("Jurisprudencia judicial (NexusPJ)", t) for t in (
    "Apelación contra actos de funcionarios municipales", "Apelación contra actos del alcalde",
    "Apelación contra acuerdos del Concejo", "Veto municipal", "Municipalidad de Escazú",
    "Apelación por inadmisión", "Reajuste de precios", "Cesión de créditos", "Casación laboral",
    "Laboral - abandono de trabajo", "Laboral - convención colectiva", "Laboral - huelga", "Laboral - irrenunciabilidad",
    "Penal - comunicabilidad de circunstancias", "Penal - concurso ideal", "Penal - concurso material",
    "Penal - desistimiento de la querella", "Penal - dolo eventual", "Penal - error de tipo",
    "Penal - ne bis in idem", "Penal - prescripción de la acción", "Penal - prisión preventiva",
    "Penal - suspensión del proceso a prueba", "Potestad disciplinaria en el empleo público",
    "Relación laboral y servicios profesionales")}


def carpeta_de(base, tema):
    return POR_CLASIFICAR if (base, tema) in POR_RATIO else tema


def guardar(doc, tema):
    despacho = doc.get("despacho", "")
    numero, anno = str(doc.get("numeroDocumento", "")).lstrip("0") or "0", str(doc.get("anno", ""))
    nombre_archivo = re.sub(r'[\\/:*?"<>|]', "-", f"{corto(despacho)} {numero}-{anno}.md")
    destino = carpeta_de(raiz(despacho), tema)
    carpeta = RAIZ / raiz(despacho) / destino
    carpeta.mkdir(parents=True, exist_ok=True)
    cuerpo = A.unir_tildes(texto_de(doc.get("html", "")))   # «San Jos é» → «San José», solo si la palabra unida existe
    if len(cuerpo) < 400:
        return None
    numero_ficha = f'{anno}-{str(doc.get("numeroDocumento", "")).zfill(6)}'
    previa = ya_guardada(numero_ficha, q(doc.get("expediente")))
    if previa is not None and previa.exists() and previa.parent.name != destino:
        anotar_serie(previa, tema)   # la misma resolución salió en otra búsqueda: se anota la serie, no se duplica
        return None
    if previa is not None and previa.exists() and "aportad" in previa.read_text(encoding="utf-8")[:3000].split("\n---\n", 1)[0].lower():
        return None   # aportada a mano, con ficha revisada: la descarga automática no la pisa
    descriptores = []
    for c in doc.get("contenidosInteres") or []:
        d = (c.get("doc") or {}).get("descriptores")
        descriptores += d if isinstance(d, list) else [x.strip() for x in str(d or "").split(",") if x.strip()]
    md = "\n".join([
        "---",
        f'numero: "{anno}-{str(doc.get("numeroDocumento", "")).zfill(6)}"',
        f'nombre: "{q(despacho)}, N.° {numero}-{anno}"',
        f'ente_emisor: "{q(despacho)}"',
        'tipo: "Sentencia"',
        f'fecha: "{q(doc.get("fecha"))}"',
        f'hora: "{q(doc.get("hora"))}"',
        f'expediente: "{q(doc.get("expediente"))}"',
        f'clase: "{q(doc.get("claseAsunto"))}"',
        f'resultado: "{q(doc.get("tipoResolucion"))}"',
        f'redactor: "{q(doc.get("redactor"))}"',
        f'materia: "{materia_de(tema) if destino == tema else f"Por clasificar (búsqueda: {tema})"}"',
        *([f'municipalidad: "{FILTROS[tema]["municipalidad"]}"'] if FILTROS.get(tema, {}).get("municipalidad") else []),
        f'descriptores: "{q(", ".join(dict.fromkeys(descriptores)))}"',
        f'enlace: "https://nexuspj.poder-judicial.go.cr/document/{doc.get("id")}"',
        f'descargado: "{datetime.date.today().isoformat()}"',
        'fuente: "NexusPJ (Poder Judicial)"',
        "---",
        f"# Resolución N.° {numero}-{anno} — {despacho}",
        "",
        cuerpo,
        "",
    ])
    # Nexus tiene a veces dos copias de la misma sentencia, una anonimizada y otra con los nombres: no se pisa la anonimizada.
    previo = carpeta / nombre_archivo
    if previo.exists() and re.search(r"\[?Nombre\s?\d", previo.read_text(encoding="utf-8")) and not re.search(r"\[?Nombre\s?\d", cuerpo):
        return None
    (carpeta / nombre_archivo).write_text(md, encoding="utf-8")
    if raiz(despacho).startswith("Jurisprudencia contencioso"):   # el archivista la pone en su serie con su ficha
        return A.archivar_tca(carpeta / nombre_archivo).relative_to(RAIZ)
    return (carpeta / nombre_archivo).relative_to(RAIZ)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=300)
    ap.add_argument("--pausa", type=float, default=3)
    ap.add_argument("--paginas", type=int, default=20)
    a = ap.parse_args()
    fin = time.time() + float(os.environ.get("MINUTOS", "60")) * 60
    # Estado propio opcional (ESTADO_ARCHIVO) y subconjunto opcional de temas (SOLO_TEMAS, por prefijo), para una segunda
    # cola (p. ej. los temas del examen) que no compita con la municipal. Sin esas variables, el comportamiento es el de siempre.
    estado_path = pathlib.Path(os.environ["ESTADO_ARCHIVO"]) if os.environ.get("ESTADO_ARCHIVO") else ESTADO
    if not estado_path.is_absolute():
        estado_path = RAIZ / estado_path
    estado = json.loads(estado_path.read_text()) if estado_path.exists() else {"hechos": [], "paginas": {}}
    hechos = set(estado["hechos"])
    solo_pref = [s.strip() for s in os.environ.get("SOLO_TEMAS", "").split(",") if s.strip()]
    temas_iter = [(t, c) for t, c in TEMAS.items() if not solo_pref or any(t.startswith(p) for p in solo_pref)]
    nuevas, motivo = [], "terminó"
    fallos = 0   # fallos de red seguidos: si el sitio rechaza varias consultas al hilo, se corta con cortesía
    try:
        for tema, consultas in temas_iter:
            for consulta in consultas:
                pagina = estado["paginas"].get(consulta, 1)
                tope = FILTROS.get(tema, {}).get("paginas", a.paginas)
                while pagina <= tope:
                    if len(nuevas) >= a.max or time.time() > fin:
                        raise Detener("límite de la tanda")
                    try:
                        r = pedir("search", {"q": consulta, "nq": "", "advanced": False, "facets": "", "size": 50, "page": pagina, "exp": ""})
                    except Detener as e:
                        if "límite de la tanda" in str(e):
                            raise
                        # fallo de red o muro en esta consulta: se salta a la siguiente sin abortar la tanda
                        print(f"(salto «{consulta}» por: {e})")
                        fallos += 1
                        if fallos >= 8:
                            raise Detener(f"el sitio no responde tras varios intentos: {e}")
                        break
                    fallos = 0
                    time.sleep(a.pausa)
                    hits = r.get("hits") or []
                    ids = []
                    for h in hits:
                        if tema in SOLO and SOLO[tema].lower() not in str(h.get("despacho", "")).lower():
                            continue
                        if not admitido(tema, h):
                            continue
                        for i in (h.get("idDocument"), h.get("numeroDocumentoPadre")):
                            if i and str(i).startswith("sen-") and i not in hechos and i not in ids:
                                ids.append(i)
                    corte = False   # fallo de red bajando un documento: corta la consulta sin marcar visto ese id
                    for i in ids:
                        if len(nuevas) >= a.max or time.time() > fin:
                            raise Detener("límite de la tanda")
                        try:
                            doc = pedir("document", {"id": i}).get("hits") or {}
                        except Detener as e:
                            if "límite de la tanda" in str(e):
                                raise
                            if "respondió 404" in str(e):
                                doc = {}   # el documento ya no existe en Nexus: se marca visto y se salta
                            else:
                                corte = True   # fallo de red: se corta la consulta, el id queda para la próxima tanda
                                break
                        time.sleep(a.pausa)
                        if FILTROS.get(tema, {}).get("numeros") and doc and not admitido(tema, doc):
                            continue   # no es la pedida: no se marca vista, para que otro tema pueda guardarla
                        hechos.add(i)
                        if str(doc.get("esProtegida", "0")) == "1" or not doc.get("html") or not admitido(tema, doc):
                            continue
                        ruta = guardar(doc, tema)
                        if ruta:
                            nuevas.append(str(ruta))
                            print(f"- {ruta}")
                    if corte:
                        print(f"(salto «{consulta}» por fallo de red bajando documento)")
                        fallos += 1
                        if fallos >= 8:
                            raise Detener("el sitio no responde tras varios intentos")
                        break   # pasa a la siguiente consulta; esta página no se marca avanzada, se reintenta luego
                    estado["paginas"][consulta] = pagina + 1
                    if len(hits) < 50:
                        break
                    pagina += 1
    except Detener as e:
        motivo = str(e)
    finally:
        estado["hechos"] = sorted(hechos)
        estado_path.write_text(json.dumps(estado, ensure_ascii=False, indent=1))
    if nuevas:
        A.catalogo_tca()
    print(f"\nSentencias nuevas: {len(nuevas)}")
    print(f"Fin: {motivo}")


if __name__ == "__main__":
    main()
