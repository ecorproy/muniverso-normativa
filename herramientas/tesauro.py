#!/usr/bin/env python3
"""Tesauro municipal: para qué sirve una resolución o un dictamen, por el fondo.

Una resolución puede servir a varios temas. Se lee solo la parte que resuelve (considerandos y «Por tanto»; en los
dictámenes, el cuerpo después de la consulta) y se cuenta cuánto desarrolla cada tema. Cada tema del cuadro tiene sus
indicadores; los que superan el umbral quedan en el campo «fondo», ordenados de mayor a menor peso.

El cuadro es el mismo para las tres colecciones (PGR, TSE y TCA): las 24 materias de la PGR más 6 propias de la
materia electoral municipal.

Uso: tesauro.py               anota el campo «fondo» en todas las colecciones y rehace los índices temáticos
                              (el primer tema es el de la carpeta o serie donde el archivista guardó el documento)
     tesauro.py --solo TCA,SC     anota solo esas colecciones (las demás se leen para medir la rareza de cada tema)
     tesauro.py --exportar <archivo.json>  escribe el cuadro de temas para la app
     tesauro.py --muestra N   muestra N fichas al azar con sus temas, sin escribir
"""
import collections, pathlib, random, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
COLECCIONES = {
    "PGR": RAIZ / "Jurisprudencia administrativa (PGR)",
    "TSE": RAIZ / "Jurisprudencia electoral (TSE)",
    "TCA": RAIZ / "Jurisprudencia contencioso administrativa (TCA)",
    "SC": RAIZ / "Jurisprudencia constitucional (Sala Constitucional)" / "Paridad de género municipal",
}

# Tema → indicadores (expresiones regulares, sin distinguir mayúsculas). Un indicador cuenta cada vez que aparece.
CUADRO = {
    "Autonomía y régimen municipal": r"autonom[ií]a municipal|r[ée]gimen municipal|gobierno local|art[ií]culo 170 de la constituci|intereses y servicios locales|competencia municipal",
    "Concejo Municipal": r"concejo municipal|regidor|acuerdo municipal|acuerdos del concejo|sesi[oó]n (?:ordinaria|extraordinaria)|presidencia del concejo|qu[oó]rum|comisi[oó]n(?:es)? (?:permanente|especial)|tr[áa]mite de comisi[oó]n|dispensa de tr[áa]mite",
    "Alcaldía": r"alcald(?:e|esa|[ií]a)(?! suplente)|vicealcald|plan de gobierno|administrador general",
    "Veto y recursos contra acuerdos": r"\bveto\b|vetad|jerarca impropio|jerarqu[ií]a impropia|recurso de apelaci[oó]n contra (?:el|los) acuerdo|recurso extraordinario de revisi[oó]n|art[ií]culos? 15[3-9]|art[ií]culo 16[0-2]",
    "Organización administrativa": r"estructura organizativa|organigrama|[óo]rgano desconcentrado|desconcentraci|delegaci[oó]n de competencias|auditor[ií]a interna|secretar[ií]a del concejo",
    "Legalidad, reglamentos y procedimiento": r"principio de legalidad|potestad reglamentaria|reglamento municipal|procedimiento administrativo|debido proceso|nulidad absoluta|acto administrativo|notificaci[oó]n|silencio positivo",
    "Planificación y participación ciudadana": r"plan(?:es)? de desarrollo|plan estrat[ée]gico|participaci[oó]n ciudadana|plebiscito|refer[ée]ndum|cabildo|consulta popular|presupuesto participativo",
    "Presupuesto municipal": r"presupuesto (?:municipal|ordinario|extraordinario)|modificaci[oó]n presupuestaria|liquidaci[oó]n presupuestaria|superávit|d[eé]ficit|transferencias? (?:del gobierno central|de ley)",
    "Tributación municipal": r"impuesto (?:sobre bienes inmuebles|de patente|municipal)|patente(?:s)? (?:comercial|municipal)|tasa(?:s)? (?:municipal|por servicio)|tributo|cobro (?:judicial|administrativo)|exoneraci[oó]n|prescripci[oó]n de (?:la deuda|tributos)",
    "Contabilidad, tesorería y patrimonio": r"tesorer[ií]a|contabilidad|patrimonio municipal|bienes (?:de dominio p[uú]blico|demaniales|municipales)|donaci[oó]n de (?:bienes|terrenos)|inventario de bienes",
    "Contratación pública": r"contrataci[oó]n (?:p[uú]blica|administrativa|directa)|licitaci[oó]n|ley general de contrataci[oó]n|refrendo|adjudicaci[oó]n|cartel\b|sicop",
    "Empleo público municipal": r"servidor(?:es)? municipal|funcionari[oa]s? municipal|carrera administrativa municipal|manual de puestos|r[ée]gimen de empleo|nombramiento|despido|r[ée]gimen disciplinario|plaza(?:s)? vacante|concurso (?:interno|externo)",
    "Empleo público (Ley Marco y Ley de Salarios)": r"ley marco de empleo p[uú]blico|ley 10159|salario global|ley de salarios de la administraci[oó]n p[uú]blica|ley 2166|anualidad|dedicaci[oó]n exclusiva|prohibici[oó]n (?:salarial|para el ejercicio)",
    "Código de Trabajo": r"c[oó]digo de trabajo|relaci[oó]n laboral|contrato de trabajo|preaviso|cesant[ií]a|vacaciones|aguinaldo|fuero (?:sindical|de protecci[oó]n)|discriminaci[oó]n laboral|convenci[oó]n colectiva",
    "Servicios municipales": r"recolecci[oó]n de (?:basura|residuos)|servicio de (?:aseo|limpieza|agua|acueducto|cementerio|alumbrado)|acueducto municipal|cementerio|mercado municipal|servicios? municipal(?:es)?",
    "Gestión ambiental": r"ambiente sano|ambiental|residuos s[oó]lidos|gesti[oó]n integral de residuos|zona protegida|recurso h[ií]drico|tala|setena|contaminaci[oó]n",
    "Ordenamiento territorial y urbanismo": r"plan regulador|uso de suelo|ordenamiento territorial|licencia de construcci[oó]n|permiso de construcci[oó]n|fraccionamiento|urbanizaci[oó]n|visado|zona mar[ií]timo terrestre|ley de planificaci[oó]n urbana",
    "Infraestructura vial y obra pública": r"red vial cantonal|caminos? (?:p[uú]blicos?|vecinal)|junta vial|ley 8114|ley 9329|obra p[uú]blica|aceras|calle p[uú]blica|derecho de v[ií]a",
    "Catastro, valoración y bienes inmuebles": r"catastro|valoraci[oó]n|aval[uú]o|bienes inmuebles|registro (?:inmobiliario|nacional)|plano catastrado|declaraci[oó]n de bienes",
    "Licencias comerciales y desarrollo económico": r"licencia (?:comercial|de licores|para el expendio)|ley de licores|ley 9047|patente de licores|actividad comercial|ventas ambulantes|desarrollo econ[oó]mico local",
    "Seguridad y gestión del riesgo": r"polic[ií]a municipal|seguridad (?:ciudadana|cantonal)|gesti[oó]n del riesgo|emergencia|comit[ée] municipal de emergencia|cne\b",
    "Desarrollo social, cultura y deporte": r"comit[ée] cantonal de deportes|deporte|cultura|desarrollo social|oficina de la mujer|persona(?:s)? adulta(?:s)? mayor|ni[ñn]ez|discapacidad|becas",
    "Control interno, probidad y transparencia": r"control interno|deber de probidad|ley contra la corrupci[oó]n|enriquecimiento il[ií]cito|hacienda p[uú]blica|contralor[ií]a general|procuradur[ií]a de la [ée]tica|transparencia|conflicto de inter[ée]s|declaraci[oó]n jurada de bienes",
    "Gobierno digital y gestión documental": r"gobierno digital|firma digital|expediente electr[oó]nico|gesti[oó]n documental|archivo (?:central|municipal)|ley del sistema nacional de archivos|datos personales",
    "Ley 7789 (ESPH)": r"ley 7789|empresa de servicios p[uú]blicos de heredia|\besph\b",
    # Materia electoral municipal
    "Credenciales y cargos de elección popular": r"credencial|cancelaci[oó]n de (?:la )?credencial|p[ée]rdida de (?:la )?credencial|sustituci[oó]n de (?:regidor|s[ií]ndic|alcald|concejal)|vacante|cargos? de elecci[oó]n popular",
    "Paridad y participación política": r"paridad|alternancia|encabezamiento|participaci[oó]n pol[ií]tica de las mujeres|cuota de g[ée]nero",
    "Violencia política": r"violencia pol[ií]tica|violencia contra las mujeres en la pol[ií]tica|ley 10235|ley n\.?[°º]? ?10\.?235",
    "Veda publicitaria y beligerancia": r"veda publicitaria|art[ií]culo 142 del c[oó]digo electoral|beligerancia pol[ií]tica|propaganda electoral|neutralidad pol[ií]tica",
    "Partidos y procesos internos": r"partido pol[ií]tico|asamblea (?:superior|cantonal|provincial|nacional)|renovaci[oó]n de estructuras|estatuto partidario|autorregulaci[oó]n partidaria|inscripci[oó]n de candidaturas",
    "Amparo electoral y derechos políticos": r"amparo electoral|derecho (?:fundamental )?(?:de|a la) participaci[oó]n pol[ií]tica|derecho a desempe[ñn]ar el cargo|derechos pol[ií]ticos",
}
PATRONES = {t: re.compile(p, re.I) for t, p in CUADRO.items()}
UMBRAL = 4          # menciones mínimas en el fondo para que un tema secundario cuente
MAXIMO = 5          # temas por documento, como mucho

# Tema de partida según dónde ya lo ubicó el archivista (carpeta de materia o serie): siempre va primero.
BASE = {
    "Cancelación de credenciales": "Credenciales y cargos de elección popular",
    "Recursos de amparo electoral": "Amparo electoral y derechos políticos",
    "Paridad de género": "Paridad y participación política",
    "Violencia política": "Violencia política",
    "Recursos de apelación electoral": "Partidos y procesos internos",
    "Veto municipal": "Veto y recursos contra acuerdos",
    "Apelación contra acuerdos del Concejo": "Veto y recursos contra acuerdos",
    "Apelación contra actos del alcalde": "Veto y recursos contra acuerdos",
    "Jerarquía impropia municipal": "Veto y recursos contra acuerdos",
    "Apelación por inadmisión": "Veto y recursos contra acuerdos",
    "Apelación contra actos de funcionarios municipales": "Veto y recursos contra acuerdos",
    "Paridad de género municipal": "Paridad y participación política",
    "Código de Trabajo (fuentes, contrato, disciplina y procesos)": "Código de Trabajo",
    "Ley 7789 (Empresa de Servicios Públicos de Heredia)": "Ley 7789 (ESPH)",
}


def base_de(p, carpeta):
    if carpeta == COLECCIONES["TSE"]:   # las carpetas del TSE son ratios decidendi: el tipo de asunto está en la ficha
        return BASE.get(campo(leer(p)[0], "temas").split(", ")[0])
    if carpeta.name in BASE:
        return BASE[carpeta.name]
    for parte in p.relative_to(carpeta).parts[:-1]:
        nombre = re.sub(r"^\d+\s+", "", parte)
        if nombre in BASE:
            return BASE[nombre]
        if nombre in CUADRO:
            return nombre
    return None


def fondo_de(cuerpo, coleccion):
    """La parte que resuelve: considerandos y «Por tanto» (resoluciones); el cuerpo tras la consulta (dictámenes)."""
    if coleccion == "PGR":
        m = re.search(r"(?i)\b(?:criterio de (?:la|esta) procuradur[ií]a|sobre el fondo|an[áa]lisis del caso|consideraciones)\b", cuerpo)
        return cuerpo[m.start():] if m else cuerpo[len(cuerpo) // 5:]
    m = re.search(r"(?i)\bconsiderando\b", cuerpo)
    return cuerpo[m.start():] if m else cuerpo


def conteos(cuerpo, coleccion, asunto=""):
    """Menciones de cada tema en el fondo; lo que se pide (asunto) y lo que se decide («Por tanto») pesan más."""
    f = fondo_de(cuerpo, coleccion)
    pt = re.split(r"(?i)\bpor\s+tanto\b", f)[-1][:1500] if coleccion != "PGR" else f[-2500:]
    c = {t: len(p.findall(f)) + 2 * len(p.findall(asunto)) + len(p.findall(pt)) for t, p in PATRONES.items()}
    return c, max(len(f), 1)


def elegir(c, largo, idf, base):
    """El tema de partida y los que el documento desarrolla con peso propio (densidad × rareza del tema)."""
    puntaje = {t: n / largo * 10000 * idf[t] for t, n in c.items() if n >= UMBRAL}
    orden = sorted(puntaje, key=lambda t: -puntaje[t])
    if orden:
        orden = [t for t in orden if puntaje[t] * 4 >= puntaje[orden[0]]]   # menos de un cuarto del principal: de paso
    if base:
        orden = [base] + [t for t in orden if t != base]
    elif not orden:
        mejor = max(c, key=lambda t: c[t])
        orden = [mejor] if c[mejor] else []
    return orden[:MAXIMO]


def campo(cab, nombre):
    m = re.search(r'^%s:\s*"(.*)"\s*$' % nombre, cab, re.M)
    return m.group(1) if m else ""


def leer(p):
    t = p.read_text(encoding="utf-8")
    if not t.startswith("---"):
        return None
    cab, _, cuerpo = t[3:].partition("\n---\n")
    return cab, cuerpo


def escribir(p, cab, cuerpo, ts):
    linea = f'fondo: "{"; ".join(ts)}"'
    if re.search(r"^fondo:", cab, re.M):
        cab2 = re.sub(r"^fondo:.*$", lambda m: linea, cab, count=1, flags=re.M)
    else:
        cab2 = cab.rstrip("\n") + "\n" + linea + "\n"
    if cab2 != cab:
        p.write_text("---" + cab2 + "\n---\n" + cuerpo, encoding="utf-8")


def documentos(coleccion, carpeta):
    for p in sorted(carpeta.rglob("*.md")):
        if p.name == "README.md" or p.name.startswith("Índice "):
            continue
        if coleccion in ("TCA", "SC") and "NexusPJ (Poder Judicial)" not in p.read_text(encoding="utf-8")[:3000]:
            continue
        yield p


def analizar():
    """Primera pasada: conteos de todos los documentos y rareza (idf) de cada tema en el conjunto."""
    import math
    datos = []
    for col, carpeta in COLECCIONES.items():
        for p in documentos(col, carpeta):
            r = leer(p)
            if not r:
                continue
            cab, cuerpo = r
            c, largo = conteos(cuerpo, col, campo(cab, "nombre").split("—", 1)[-1])
            datos.append((col, carpeta, p, cab, cuerpo, c, largo))
    n = len(datos)
    df = {t: sum(1 for d in datos if d[5][t] >= UMBRAL) for t in CUADRO}
    idf = {t: math.log((n + 1) / (df[t] + 1)) + 0.1 for t in CUADRO}
    return datos, idf


def indice(coleccion, carpeta, fichas):
    """Índice temático: cada documento aparece en todos los temas a los que sirve."""
    por_tema = collections.defaultdict(list)
    for p, ts in fichas:
        for t in ts:
            por_tema[t].append(p)
    out = [f"# Índice temático: {carpeta.name}", "",
           "Cada documento aparece en todos los temas a los que sirve por el fondo (lo que desarrollan sus considerandos y lo que",
           "decide), no solo en la carpeta donde está guardado. El primer tema de cada ficha es el principal.", "",
           "| Tema | Documentos |", "|---|---|"]
    out += [f"| {t} | {len(v)} |" for t, v in sorted(por_tema.items(), key=lambda x: -len(x[1]))] + [""]
    for t, docs in sorted(por_tema.items(), key=lambda x: -len(x[1])):
        out += [f"## {t} ({len(docs)})", ""]
        for p in sorted(docs, key=lambda x: x.stem, reverse=True):
            out.append(f"- [{p.stem}]({p.relative_to(carpeta).as_posix().replace(' ', '%20')})")
        out.append("")
    (carpeta / "Índice temático.md").write_text("\n".join(out), encoding="utf-8")
    return por_tema


def main():
    if "--exportar" in sys.argv:   # el cuadro de temas, para que la app clasifique las preguntas igual que el archivista
        import json
        destino = pathlib.Path(sys.argv[sys.argv.index("--exportar") + 1])
        destino.write_text(json.dumps({"temas": CUADRO, "base": BASE}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(CUADRO)} temas → {destino}")
        return
    datos, idf = analizar()
    if "--muestra" in sys.argv:
        k = int(sys.argv[sys.argv.index("--muestra") + 1])
        for col in COLECCIONES:
            sub = [d for d in datos if d[0] == col]
            for d in random.Random(7).sample(sub, min(k, len(sub))):
                print(f"{col} {d[2].stem[:34]:34} | {d[2].parent.name[:26]:26} | {'; '.join(elegir(d[5], d[6], idf, base_de(d[2], d[1])))}")
        print({t: round(v, 2) for t, v in sorted(idf.items(), key=lambda x: x[1])[:8]})
        return
    solo = set(sys.argv[sys.argv.index("--solo") + 1].split(",")) if "--solo" in sys.argv else set(COLECCIONES)
    for col, carpeta in COLECCIONES.items():
        if not carpeta.exists() or col not in solo:   # la rareza de cada tema se mide con todo; solo se escribe lo pedido
            continue
        fichas = []
        for c0, carp, p, cab, cuerpo, c, largo in datos:
            if c0 != col:
                continue
            ts = elegir(c, largo, idf, base_de(p, carp))
            escribir(p, cab, cuerpo, ts)
            fichas.append((p, ts))
        por_tema = indice(col, carpeta, fichas)
        multi = sum(1 for _, ts in fichas if len(ts) > 1)
        print(f"{col}: {len(fichas)} documentos · {multi} sirven a más de un tema · {len(por_tema)} temas")


if __name__ == "__main__":
    main()
