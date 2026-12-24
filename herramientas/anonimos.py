#!/usr/bin/env python3
"""Baja resoluciones públicas pedidas en herramientas/pedidos_anonimos.json y las guarda SIN nombres de particulares.

La sustitución ocurre en memoria, antes de escribir: el texto con nombres no toca el repositorio ni el registro de la corrida.
Los nombres no se anotan en ninguna lista: se deducen del encabezado de la propia resolución y de fórmulas como
«interpuesto por…», «la señora…, interpuso», «ante el Notario Público…».
Pedido de NexusPJ: {"origen": "nexus", "id" o "consultas", "numero": 488, "anno": 2022, "despacho": "Sala Primera", "carpeta", "ficha": {...}}
Pedido de PDF:     {"origen": "pdf", "enlaces": [...], "debe_decir": "...", "carpeta", "archivo", "titulo", "resumen", "ficha": {...}}
"""
import datetime, json, os, pathlib, re, subprocess, sys, tempfile, time, unicodedata, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = pathlib.Path(__file__).resolve().parent.parent
PEDIDOS = RAIZ / "herramientas" / "pedidos_anonimos.json"

M = r"[A-ZÁÉÍÓÚÜÑ]"
PAL = rf"{M}[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+"
NOMBRE = rf"{PAL}(?:\s+(?:(?:de|del|la|las|los|De|Del|La|DE|DEL|LA|LOS)\s+)*{PAL}){{1,5}}"
# Palabras que delatan que la secuencia es una institución, una empresa, un lugar o un cargo, no una persona.
NO_PERSONA = set("""sala corte suprema justicia tribunal juzgado contencioso administrativo hacienda civil penal primera segunda tercera
costa rica estado procuraduria general republica consejo transporte publico publica autoridad reguladora servicios publicos ministerio obras
transportes sociedad anonima limitada empresa autotransportes buses compania cooperativa municipalidad concejo contraloria division contratacion
proceso ordinario conocimiento circuito judicial cartago heredia alajuela guanacaste puntarenas limon goicoechea centro sistema integrado compras
licitacion mayor operador cuido desarrollo infantil palmares resolucion recurso apelacion codigo procesal ley reglamento registro nacional instituto
notario licenciado licenciada magistrado magistrada redacta resultando considerando exp res por tanto junta directiva banco caja seguro social
direccion ingenieria transito oficina area seccion sesion acuerdo articulo consorcio la el los las del rutas ruta grupo corporacion inversiones
ltda sa director directora ejecutivo ejecutiva gerente secretario secretaria presidente presidenta regulador reguladora ente organo carta
asociacion fundacion camara comision nacional regional tribunales anexo zona barrio distrito canton provincia finca partido""".split())
# Nombres de pila corrientes: sirven para hallar a las personas mencionadas en el cuerpo (testigos, peritos, representantes).
DE_PILA = set("""adrian alberto alejandra alejandro alexander alfonso alfredo allan alonso alvaro ana andrea andres angel antonio ariel armando arturo
beatriz bernardo carlos carmen carolina cecilia cesar christian claudia cristian cristina damaris daniel daniela david diana diego edgar eduardo edwin
elena elizabeth emilio enrique erick ernesto esteban eugenia fabian fabio federico felipe felix fernando flor francisco freddy gabriel gabriela
geovanni gerardo german gilbert gilberto giovanni gloria gonzalo grettel guillermo gustavo hector henry hernan hugo humberto ignacio irene isabel ivan
jaime javier jeffrey jesus jimmy joaquin johnny jorge jose juan julia julian julio karen karla katherine kattia laura leonardo leonel lidia ligia lilliam
luis luisa luz manuel marco marcela marcos margarita maria mariana mariela marina mario marlene marta martha martin mauricio mauren max melvin mercedes
miguel minor monica nelson nidia norma olga olman omar oscar pablo patricia paula pedro rafael ramiro ramon randall raul rebeca ricardo roberto rodolfo
rodrigo roger rolando ronald rosa roxana roy ruben ruth sandra santiago sergio silvia sofia sonia susana teresa tomas vera veronica victor victoria virginia
walter warner william wilberth xinia yolanda zaida""".split())
CALIDAD = r"(?:mayor|casad[oa]|solter[oa]|divorciad[oa]|viud[oa]|c[eé]dula|portador|abogad[oa]|vecin[oa]|empresari[oa]|ingenier[oa]|administrador|carn[eé]|de\s+calidades)"


def plano(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def es_persona(n):
    ps = plano(n).split()
    return 2 <= len([p for p in ps if p not in ("de", "del", "la", "los", "las", "y")]) <= 6 and ps[0] not in ("san", "santa") and not any(p in NO_PERSONA for p in ps)


def flexible(s):
    """Patrón que ignora mayúsculas, tildes y saltos de línea."""
    g = {"a": "[aáàä]", "e": "[eéè]", "i": "[iíï]", "o": "[oóö]", "u": "[uúü]", "n": "[nñ]"}
    return r"\s+".join("".join(g.get(c, re.escape(c)) for c in plano(p)) for p in s.split())


def personas(t, solo_formulas=False):
    corte = re.search(r"\b(RESULTANDO|Resultando|CONSIDERANDO|Considerando)\b", t)
    cab = t[:corte.start()] if corte else t[:3000]
    ini = re.search(r"(?i)(proceso|recurso|incidente)[^.]{0,200}?\b(interpuesto|establecido|promovido|formulado|planteado|incoado|contra|por)\b", cab)
    cab = cab[ini.start():] if ini else cab
    cab = re.split(r"(?i)\bredacta\b", cab)[0]
    hallados = [] if solo_formulas else [m.group(0) for m in re.finditer(NOMBRE, cab)]
    for pat in (rf"(?i:interpuesto por|incoado por|promovido por|establecido por)\s+({NOMBRE})",
                rf"\b(?i:se[ñn]ora?|sr\.|sra\.)\s+({NOMBRE})\s*,\s*(?i:interpuso|present[oó]|formul[oó])",
                rf"(?i:notario p[uú]blico|ingenier[oa]|perit[oa]|testigo)\s+({NOMBRE})",
                rf"({NOMBRE})\s*,\s*{CALIDAD}\b"):
        hallados += [m.group(1) for m in re.finditer(pat, t)]
    if not solo_formulas:
        fin = t.rfind("POR TANTO")
        for m in re.finditer(NOMBRE, t[:fin] if fin > 0 else t):
            antes = plano(t[max(0, m.start() - 30):m.start()])
            if re.search(r"\b(jueces|juezas|integrad[oa] por)\b[^.;]*$", plano(t[max(0, m.start() - 160):m.start()])):
                continue   # integración de un tribunal
            if plano(m.group(0)).split()[0] in DE_PILA and not re.search(r"(magistrad[oa]|juez|jueza|jueces|redacta)\W*$", antes):
                hallados.append(m.group(0))
    lista = []
    for h in hallados:
        h = re.sub(r"\s+", " ", h).strip()
        h = re.sub(r"^(?:El|La|Lic|Licda|Licenciad[oa]|Dr|Dra|Ing|Don|Do[ñn]a|Se[ñn]ora?|Notario|P[uú]blico|Actor|Contra)\s+", "", h, flags=re.I)
        if es_persona(h) and plano(h) not in [plano(x) for x in lista]:
            lista.append(h)
    return lista


def anonimizar(t, solo_formulas=False):
    ps = personas(t, solo_formulas)
    claves = []   # (texto que se busca, etiqueta)
    for i, n in enumerate(ps, 1):
        ws = [w for w in n.split()]
        et = f"[Nombre{i}]"
        claves.append((n, et))
        if len(ws) >= 3:
            claves += [(" ".join(ws[-2:]), et), (" ".join(ws[:-1]), et)]
            if len(ws) == 3:
                claves.append((ws[0] + " " + ws[1], et))
            else:
                claves += [(" ".join(ws[:2]), et), (ws[0] + " " + ws[-2] + " " + ws[-1], et), (ws[0] + " " + ws[-2], et)]
    vistos = {}
    for k, et in claves:
        vistos.setdefault(plano(k), (k, et))
    for k, et in sorted(vistos.values(), key=lambda x: -len(x[0])):
        # se exige mayúscula inicial en lo hallado para no tocar palabras comunes
        t = re.sub(rf"(?i)\b{flexible(k)}\b", lambda m: et if m.group(0)[0].isupper() else m.group(0), t)
    # apellido suelto tras «señor/señora»
    for i, n in enumerate(ps, 1):
        ws = n.split()
        for w in {ws[-2], ws[-1]} if len(ws) > 2 else {ws[-1]}:
            t = re.sub(rf"(?i)\b(se[ñn]ora?|don|do[ñn]a)\s+{flexible(w)}\b", rf"\1 [Nombre{i}]", t)
    t = re.sub(rf"\b({PAL})\s+(\[Nombre\d+\])", lambda m: m.group(2) if plano(m.group(1)) in DE_PILA else m.group(0), t)
    num = r"(?:\w+cient[oa]s|quinient[oa]s|cero|un[oa]?(?!\\s+vez)|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|dieci\w+|once|doce|trece|catorce|quince|veint\w*|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien(?:to)?|mil|y|raya|gui[oó]n)\b"
    t = re.sub(rf"(?i)(c[eé]dula(?:\s+de\s+(?:identidad|residencia))?(?:\s+(?:jur[ií]dica))?(?:\s+n[uú]mero|\s+n[°º.]*)?)[\s:]+(?:\d[\d\s-]{{6,}}\d|{num}(?:[\s-]+{num}){{2,}})", r"\1 [Cédula]", t)
    t = re.sub(rf"(?i)(matr[ií]cula(?:\s+de\s+folio\s+real)?(?:\s+n[uú]mero)?)[\s:]+(?:\d[\d.-]{{3,}}|{num}(?:[\s-]+{num}){{2,}})", r"\1 [Matrícula]", t)
    t = re.sub(r"\b\d{2}-\d{6}-\d{4}-(?:FA|VD|PA|NA)\b", "[Expediente]", t)
    t = re.sub(r"(?i)\b(placas?(?:\s+n[uú]mero)?)\s+[A-Z]{0,4}[\s-]?\d{2,6}\b", r"\1 [Placa]", t)
    return t, ps


def control(t, ps):
    """Última barrera: si el texto viene partido o queda rastro de un nombre o una cédula, no se guarda."""
    if len(re.findall(r"[a-zñ] [áéíóúñü] [a-zñ]", t)) > 3:
        raise RuntimeError("palabras partidas en las tildes")
    if not ps:
        raise RuntimeError("no se reconoció a ninguna persona")
    llano = plano(t)
    for n in ps:
        ws = plano(n).split()
        if len(ws) > 2 and re.search(rf"\b{re.escape(ws[-2])}\s+{re.escape(ws[-1])}\b", llano):
            raise RuntimeError("quedó un nombre sin sustituir")
    if re.search(r"(?i)c[eé]dula de identidad(?: n[uú]mero)?\s+(?!\[)(?:\w+-|\d)", t) or re.search(r"CPF-\d", t):
        raise RuntimeError("quedó una cédula sin sustituir")


def sicop(t):
    """Del formulario de SICOP deja el resultando, el considerando y las firmas, sin sellos de página ni datos del certificado."""
    firmas = re.findall(r"Encargado\s+([A-ZÁÉÍÓÚÑ]{2,}(?: [A-ZÁÉÍÓÚÑ]{2,})+)", re.sub(r"[ \t]+", " ", t))
    t = re.sub(r"(?m)^.*(?:Emitir resolución de recursos|https?://www\.sicop\.go\.cr\S*.*)$", "", t)
    t = re.sub(r"\n\s*\f?\s*\n(?=\s*[a-záéíóúñ])", "\n", t.replace("\f", "\n"))
    a, b = t.find("Resultando"), re.search(r"(?m)^\s*5\.\s*Aprobaciones", t)
    t = t[a:b.start() if b else None] if a >= 0 else t
    t = re.sub(r"(?m)^\s*\d(?:\.\d)?\.?\s*(?:-\s*|\*\s*)", "\n", t)
    return t + ("\n\nFirman: " + ", ".join(f.title() for f in dict.fromkeys(firmas)) + "." if firmas else "")


def yaml(d):
    return "---\n" + "\n".join(f'{k}: "{str(v).replace(chr(34), chr(39))}"' for k, v in d.items()) + "\n---\n"


def de_nexus(p):
    import nexus_resoluciones as N
    ids = [p["id"]] if p.get("id") else []
    for c in p.get("consultas", []):
        r = N.pedir("search", {"q": c, "nq": "", "advanced": False, "facets": "", "size": 50, "page": 1, "exp": ""})
        for h in r.get("hits") or []:
            i = h.get("idDocument")
            if i and str(i).startswith("sen-") and p["despacho"].lower() in str(h.get("despacho", "")).lower() and i not in ids:
                ids.append(i)
        time.sleep(8)
    for i in ids[:40]:
        doc = N.pedir("document", {"id": i}).get("hits") or {}
        time.sleep(8)
        n, a = str(doc.get("numeroDocumento") or "").strip(), N.anno_de(doc)
        print(f"  {i}: número {n or '?'}, año {doc.get('anno') or a or '?'}, protegida {doc.get('esProtegida')}, {len(doc.get('html') or '')} caracteres", flush=True)
        if not doc.get("html") or (str(doc.get("esProtegida", "0")) == "1" and not p.get("incluir_protegida")) or not n.isdigit() or (int(n), int(doc.get("anno") or a or 0)) != (p["numero"], p["anno"]):
            continue
        h = re.sub(r"(?i)</?(?:span|font|b|i|u|em|strong|a|sup|sub|small|big|o:p|st1:\w+)(?:\s[^>]*)?/?>", "", doc["html"])
        t, ps = anonimizar(N.texto_de(h))
        control(t, ps)
        ls = sorted(len(l) for l in t.split("\n") if l.strip())
        if ls and ls[len(ls) * 3 // 4] < 110:   # texto cortado a un ancho fijo: se unen los renglones de cada párrafo
            t = re.sub(r"(?<=\S)[ \t]*\n[ \t]*(?=\S)", " ", t)
        f = {"numero": f'{p["anno"]}-{p["numero"]:06d}', "nombre": f'Sala Primera de la Corte, N.° {p["numero"]}-{p["anno"]}', "ente_emisor": doc.get("despacho", ""), "tipo": "Sentencia",
             "fecha": doc.get("fecha", ""), "hora": doc.get("hora", ""), "expediente": doc.get("expediente", ""), "redactor": doc.get("redactor", ""), **p["ficha"],
             "enlace": f"https://nexuspj.poder-judicial.go.cr/document/{i}", "descargado": datetime.date.today().isoformat(),
             "fuente": "NexusPJ (Poder Judicial); nombres de particulares sustituidos"}
        ruta = RAIZ / p["carpeta"] / f'Sentencia Sala Primera {p["anno"]}-{p["numero"]:06d}.md'
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(yaml(f) + f'# Resolución N.° {p["numero"]}-{p["anno"]} — Sala Primera de la Corte\n\n{t}\n', encoding="utf-8")
        return f"guardada ({len(ps)} nombres sustituidos)"
    return None


def parrafos(t):
    """Une los renglones cortados del PDF; separa por línea en blanco o por numeral."""
    out = []
    for b in re.split(r"\n\s*\n|\f", t):
        ls = [re.sub(r"\s+", " ", l).strip() for l in b.split("\n") if l.strip()]
        act = ""
        for l in ls:
            if act and re.match(r"(?:[IVX]+\.\s?-|\d{1,2}\)|[A-Z]\.\s)", l):
                out.append(act); act = l
            else:
                act = f"{act} {l}".strip()
        if act:
            out.append(act)
    return "\n\n".join(out)


def de_pdf(p):
    for u in p["enlaces"]:
        try:
            datos = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Muniverso/1.0 (normativa municipal de Costa Rica; github.com/ecorproy/muniverso-normativa)"}), timeout=90).read()
        except Exception as e:
            print(f"  {u.split('/')[2]}: {str(e)[:80]}"); continue
        if not datos.startswith(b"%PDF"):
            print(f"  {u.split('/')[2]}: no es un PDF"); continue
        with tempfile.TemporaryDirectory() as d:
            q = pathlib.Path(d) / "a.pdf"; q.write_bytes(datos)
            t = subprocess.run(["pdftotext", "-layout", str(q), "-"], capture_output=True, text=True).stdout
        if p["debe_decir"] not in re.sub(r"\s+", " ", t):
            print("  el PDF no es la resolución pedida"); continue
        t, ps = anonimizar(parrafos(sicop(t)), solo_formulas=True)
        control(t, ps)
        f = {**p["ficha"], "enlace": u, "descargado": datetime.date.today().isoformat(), "nota": "Nombres de particulares sustituidos"}
        ruta = RAIZ / p["carpeta"] / p["archivo"]
        ruta.write_text(yaml(f) + f'# {p["titulo"]}\n\n{p["resumen"]}\n\n{t}\n', encoding="utf-8")
        return f"guardada ({len(ps)} nombres sustituidos)"
    return None


def main():
    pedidos = json.loads(PEDIDOS.read_text(encoding="utf-8")) if PEDIDOS.exists() else []
    quedan = []
    for p in pedidos:
        et = p.get("archivo") or f'{p["numero"]}-{p["anno"]}'
        try:
            r = de_nexus(p) if p["origen"] == "nexus" else de_pdf(p)
        except Exception as e:
            r = None; print(f"  error: {type(e).__name__}: {e if isinstance(e, RuntimeError) else ''}")
        print(f"- {et}: {r or 'PENDIENTE'}", flush=True)
        if not r:
            quedan.append(p)
    PEDIDOS.write_text(json.dumps(quedan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
