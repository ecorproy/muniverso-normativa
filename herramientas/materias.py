"""Política única para decidir la materia (carpeta) de una ley o decreto nacional.

La usan gaceta_diaria.py, descargar_pedidos.py y reordenar_materias.py. Decide por el nombre, con reglas en orden de
especificidad: lo que el nombre dice de forma inequívoca (tratado, parque nacional, Código Municipal) va primero; lo genérico
(«ley de», «reforma») no decide. Si el nombre no alcanza, cuenta términos en el texto. Sin red y sin modelos: es instantáneo.
"""
import re, unicodedata


def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9ñ ]", " ", s)).strip()


# (materia, patrón sobre el nombre normalizado). El orden importa: la primera que calza decide.
REGLAS = [
    ("Internacional", r"\b(convenio|convencion|tratado|protocolo|estatuto de la comision|acuerdo (entre|de cooperacion|marco|sobre)|carta (de la|internacional)|aprobacion del (convenio|tratado|acuerdo|protocolo))"),
    ("Constitucional", r"constitucion politica|jurisdiccion constitucional|reglamento de la asamblea|defensoria de los habitantes|simbolos nacionales|pabellon|uso de la bandera|himno nacional|escudo nacional"),
    ("Comercial", r"patentes de invencion|propiedad intelectual|marcas y otros signos|derechos de autor"),
    ("Electoral", r"violencia contra las mujeres en la politica|electoral|partidos politicos|tribunal supremo de elecciones|registro civil|eleccion"),
    ("Municipal", r"municip|gobiernos locales|cantonal|canton|concejo|alcald|regidor|distrit|patentes?\b|contenido alcoholico|bienes inmuebles|planificacion urbana|ley de construcciones|zona maritimo|transferencia de competencias|cementerio|mercado municipal|red vial cantonal|aceras"),
    ("Laboral", r"trabaj|laboral|salari|empleo publico|servicio civil|estatuto de servicio|aguinaldo|sindica|teletrabajo|vacaciones|policia penitenciaria"),
    ("Seguridad social", r"seguro social|caja costarricense|pension|jubilacion|regimen de invalidez|riesgos del trabajo"),
    ("Tributario", r"impuest|tribut|timbre|\brenta\b|aduan|codigo de normas y procedimientos"),
    ("Hacienda pública", r"presupuest|hacienda|deuda|credito publico|administracion financiera|contratacion (administrativa|publica)|contraloria|regla fiscal|finanzas publicas"),
    ("Ambiental", r"ambient|forestal|parque nacional|refugio|reserva biologica|humedal|vida silvestre|biodivers|cuenca|\baguas?\b|agua potable|residu|mineri|fauna|flora|cambio climatico|areas? protegidas?|conservacion|marino|playas"),
    ("Penal", r"\bpenal|delit|\bpenas?\b|sancionar|robo|receptacion|armas|narcot|psicotropic|crimen|policia|brazalete|corrupcion|penitenciari"),
    ("Familia", r"\bfamili|\bnin[oa]s?\b|\bninez|adolesc|matrimon|pension alimentaria|paternidad"),
    ("Agrario", r"agrari|agricol|agricultor|ganad|bovino|vacuno|pecuari|cafe|cana|pesca|acuicultura"),
    ("Servicios públicos", r"transporte|transito|vial|carretera|vehicul|aeropuerto|aerodromo|aviacion|aerea|telecomunic|electric|energia|combustible|acueducto|alcantarill|bomberos|correos|911|emergencias|ferrocarril|puertos|movilidad|recarga"),
    ("Comercial", r"comerci|consumidor|competencia|financ|banc|bolsa|valores|sociedades|propiedad intelectual|marcas|patentes de invencion|cooperativ|empresa|condominio|propiedad horizontal"),
    ("Social", r"discapacidad|salud|enfermedad|vih|sida|cancer|medicament|nutricion|comedor|alimenta|vivienda|adulto mayor|persona adulta mayor|mujer|genero|indigena|juventud|deporte|cultura|educacion|escolar|bienestar animal|animal|maltrato|vacunacion|colegio de profesionales|enfermeria|feriados|asueto"),
    ("Derechos humanos", r"derechos humanos|discriminacion|racismo|tortura|refugiad|migracion"),
    ("Civil", r"codigo civil|registro (nacional|publico|de la propiedad)|notari|catastro|arrendamiento|inquilinato|sucesion|expropiacion"),
]
# Términos que, contados en el texto, deciden cuando el nombre no alcanza.
TEXTO = {
    "Municipal": r"municipalidad|concejo municipal|alcald",
    "Laboral": r"persona trabajadora|patrono|empleador|salario",
    "Tributario": r"impuesto|contribuyente|hecho generador",
    "Ambiental": r"ambiente|area protegida|recursos naturales|sinac",
    "Penal": r"pena de prision|delito|sancionad[oa] con",
    "Hacienda pública": r"presupuesto|contraloria general",
}
CARPETAS = [m for m, _ in REGLAS] + ["Administrativo"]

# Leyes cuyo nombre engaña a las reglas (revisadas una por una): el número manda.
EXCEPCIONES = {
    "Ley 9406": "Familia",            # uniones impropias con personas menores de edad
    "Ley 8956": "Comercial",          # contrato de seguros
    "Ley 10724": "Agrario",           # acceso de las mujeres a la tierra
    "Decreto Ejecutivo 41553": "Laboral",  # comisión para negociar convenciones colectivas
    "Ley 8221": "Penal",              # Fiscalía Penal de Hacienda y de la Función Pública
    "Ley 9635": "Laboral",            # su título III reforma la Ley de Salarios (empleo público)
    "Ley 7410": "Administrativo",     # Ley General de Policía (organización administrativa)
    "Ley 10235": "Electoral",         # violencia contra las mujeres en la política: credenciales, partidos, concejos
}


def por_nombre(nombre):
    """Materia que el nombre decide, o None si el nombre no dice nada inequívoco."""
    t = norm(nombre)
    return next((m for m, r in REGLAS if re.search(r, t)), None)


def materia(nombre, texto="", numero=""):
    """Carpeta de la ley: excepción por número; luego por el nombre; si no decide, por el texto (al menos 3 apariciones);
    si no, Administrativo."""
    if numero in EXCEPCIONES:
        return EXCEPCIONES[numero]
    m = por_nombre(nombre)
    if m:
        return m
    if texto:
        t = norm(texto[:20000])
        cuentas = {k: len(re.findall(r, t)) for k, r in TEXTO.items()}
        k, n = max(cuentas.items(), key=lambda x: x[1])
        if n >= 3:
            return k
    return "Administrativo"
