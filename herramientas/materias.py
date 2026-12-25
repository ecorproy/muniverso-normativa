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
    # Los colegios profesionales son corporaciones de derecho público: todos van juntos; sus timbres, a Tributario.
    ("Administrativo", r"^(?!.*timbre).*\bcolegio (de|del|federado|profesional)\b"),
    ("Tributario", r"\btimbre\b"),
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
    # Revisión completa del 25-12-2026: las 698 normas nacionales ubicadas por la materia que regulan, no por palabras del nombre.
    # vivienda
    "Ley 10513": "Social", "Ley 10260": "Social", "Ley 10981": "Social", "Ley 1788": "Social", "Ley 7052": "Social",
    # discapacidad
    "Ley 10077": "Social", "Ley 9049": "Social", "Ley 9822": "Social", "Ley 10883": "Social", "Ley 2171": "Social",
    # persona adulta mayor
    "Ley 10267": "Social", "Ley 9188": "Social",
    # salud
    "Ley 10649": "Social", "Ley 10725": "Social", "Ley 10750": "Social", "Ley 9028": "Social", "Ley 9222": "Social", "Ley 9234": "Social",
    "Ley 10245": "Social", "Ley 10550": "Social",
    # educación
    "Ley 10579": "Social", "Ley 1362": "Social", "Ley 6693": "Social", "Ley 7667": "Social", "Ley 10894": "Social", "Ley 8093": "Social",
    "Ley 8435": "Social", "Ley 7658": "Social",
    # cultura y patrimonio cultural
    "Ley 10683": "Social", "Ley 4788": "Social", "Ley 3632": "Social", "Ley 8290": "Social", "Ley 9521": "Social", "Ley 7429": "Social",
    "Ley 6703": "Social", "Ley 7555": "Social", "Ley 7440": "Social",
    # juventud
    "Ley 10561": "Social", "Ley 10563": "Social", "Ley 9615": "Social",
    # asistencia social
    "Ley 8718": "Social", "Ley 8809": "Social", "Ley 9137": "Social", "Ley 5662": "Social", "Ley 4760": "Social", "Ley 8563": "Social",
    "Reglamento del 06/10/1999": "Social",
    # comedores y nutrición escolar
    "Ley 10869": "Social", "Ley 9435": "Social",
    # deporte
    "Ley 9145": "Social",
    # igualdad de la mujer
    "Ley 5811": "Social",
    # seguridad de las personas en las playas
    "Ley 9780": "Social", "Ley 10796": "Social",
    # protección de personas menores de edad
    "Ley 10238": "Familia", "Ley 10603": "Familia", "Ley 9999": "Familia", "Ley 9220": "Familia", "Ley 8017": "Familia", "Ley 7648": "Familia",
    # violencia doméstica
    "Ley 7586": "Familia",
    # obligación alimentaria
    "Ley 7654": "Familia",
    # cédula, registro civil y naturalización
    "Ley 10243": "Electoral", "Ley 1155": "Electoral",
    # reforma de la Constitución Política
    "Ley 10385": "Constitucional",
    # autodeterminación informativa, junto con la Ley 8968 que reglamenta
    "Decreto Ejecutivo 37554": "Constitucional",
    # proceso penal, delitos y penas
    "Ley 10405": "Penal", "Ley 6122": "Penal", "Ley 8231": "Penal", "Ley 8719": "Penal", "Ley 9699": "Penal", "Ley 9095": "Penal",
    "Ley 7899": "Penal", "Ley 9877": "Penal", "Ley 7337": "Penal",
    # ejecución de la pena, registro de delincuentes y Ministerio Público
    "Ley 4762": "Penal", "Ley 6723": "Penal", "Ley 10321": "Penal",
    # telecomunicaciones
    "Ley 10216": "Servicios públicos", "Ley 8642": "Servicios públicos", "Ley 8660": "Servicios públicos", "Ley 9046": "Servicios públicos", "Ley 6123": "Servicios públicos",
    # energía y combustibles
    "Ley 6588": "Servicios públicos", "Ley 7356": "Servicios públicos", "Ley 8723": "Servicios públicos", "Ley 8345": "Servicios públicos",
    # regulación de servicios públicos
    "Ley 7593": "Servicios públicos",
    # transporte, tránsito e infraestructura vial
    "Ley 10584": "Servicios públicos", "Ley 10728": "Servicios públicos", "Ley 10860": "Servicios públicos", "Ley 9910": "Servicios públicos", "Ley 3155": "Servicios públicos", "Ley 6324": "Servicios públicos",
    "Ley 7798": "Servicios públicos", "Ley 7969": "Servicios públicos", "Ley 8709": "Servicios públicos",
    # puertos
    "Ley 10975": "Servicios públicos", "Ley 1721": "Servicios públicos", "Ley 3091": "Servicios públicos", "Ley 8461": "Servicios públicos",
    # bomberos e hidrantes
    "Ley 8228": "Servicios públicos", "Ley 8641": "Servicios públicos",
    # agua potable
    "Ley 1634": "Servicios públicos", "Ley 10988": "Servicios públicos",
    # sector agropecuario, tierras y pesca
    "Ley 2035": "Agrario", "Ley 8700": "Agrario", "Ley 7384": "Agrario", "Ley 8149": "Agrario", "Ley 8591": "Agrario", "Ley 9036": "Agrario",
    "Ley 8663": "Agrario", "Ley 6877": "Agrario", "Ley 2825": "Agrario", "Ley 7664": "Agrario", "Ley 6289": "Agrario", "Ley 8495": "Agrario",
    "Ley 6883": "Agrario",
    # ambiente y áreas protegidas
    "Ley 6794": "Ambiental", "Ley 7152": "Ambiental", "Ley 5222": "Ambiental",
    # tributos, timbres y exenciones
    "Ley 6849": "Tributario", "Ley 8316": "Tributario", "Ley 9069": "Tributario", "Ley 10234": "Tributario", "Ley 7293": "Tributario", "Ley 10982": "Tributario",
    "Ley 9996": "Tributario", "Ley 3245": "Tributario", "Ley 3752": "Tributario", "Ley 5527": "Tributario", "Ley 6614": "Tributario", "Ley 6663": "Tributario",
    "Ley 689": "Tributario",
    # presupuesto, crédito público y finanzas públicas
    "Ley 8131": "Hacienda pública", "Ley 9524": "Hacienda pública", "Ley 6955": "Hacienda pública", "Ley 7097": "Hacienda pública", "Ley 7970": "Hacienda pública", "Ley 7096": "Hacienda pública",
    "Ley 7123": "Hacienda pública",
    # pensiones
    "Ley 9796": "Seguridad social",
    # competencia, consumidor y empresa
    "Ley 7472": "Comercial", "Ley 9576": "Comercial", "Ley 6054": "Comercial", "Ley 7638": "Comercial",
    # insolvencia y garantías mobiliarias
    "Ley 9957": "Comercial", "Ley 9246": "Comercial",
    # propiedad intelectual
    "Ley 7961": "Comercial", "Ley 7975": "Comercial", "Ley 8631": "Comercial",
    # actividad turística
    "Ley 10528": "Comercial", "Ley 10884": "Comercial", "Ley 8694": "Comercial", "Ley 1917": "Comercial", "Ley 8724": "Comercial",
    # registro y propiedad
    "Ley 5695": "Civil", "Ley 9602": "Civil", "Ley 10830": "Civil", "Ley 7933": "Civil", "Ley 7493": "Civil", "Ley 10882": "Civil",
    # informaciones posesorias
    "Ley 11": "Civil", "Ley 139": "Civil", "Ley 75": "Civil",
    # asociaciones y fundaciones
    "Ley 218": "Civil", "Ley 5338": "Civil",
    # cobro judicial y arbitraje
    "Ley 8624": "Civil", "Ley 8937": "Civil",
    # huelga
    "Ley 9808": "Laboral",
    # feriados de las oficinas públicas
    "Ley 6725": "Laboral",
    # competencia o permiso que la ley encarga a las municipalidades
    "Ley 10009": "Municipal", "Ley 8828": "Municipal", "Ley 10126": "Municipal", "Ley 10254": "Municipal", "Ley 8892": "Municipal", "Ley 7744": "Municipal",
    "Ley 7717": "Municipal", "Decreto Ejecutivo 32833": "Municipal",
    # colegios profesionales (corporaciones de derecho público)
    "Ley 10184": "Administrativo", "Ley 10191": "Administrativo", "Ley 10352": "Administrativo", "Ley 1038": "Administrativo", "Ley 2343": "Administrativo", "Ley 3019": "Administrativo",
    "Ley 3663": "Administrativo", "Ley 4294": "Administrativo", "Ley 4420": "Administrativo", "Ley 4770": "Administrativo", "Ley 5230": "Administrativo", "Ley 5361": "Administrativo",
    "Ley 7221": "Administrativo", "Ley 7912": "Administrativo", "Ley 8412": "Administrativo", "Ley 8831": "Administrativo", "Ley 8863": "Administrativo", "Ley 8974": "Administrativo",
    "Ley 8989": "Administrativo", "Ley 9614": "Administrativo", "Ley 3455": "Administrativo", "Ley 6144": "Administrativo", "Ley 7105": "Administrativo", "Ley 7537": "Administrativo",
    "Ley 8676": "Administrativo", "Decreto Ejecutivo 18636": "Administrativo", "Reglamento CFIA JDG-0904-18/19": "Administrativo",
    # organización del Estado y policía
    "Ley 10983": "Administrativo", "Ley 5482": "Administrativo", "Ley 7169": "Administrativo", "Ley 9552": "Administrativo", "Ley 8449": "Administrativo", "Ley 7455": "Administrativo",
    # contratación y concesión de obra pública
    "Ley 7762": "Administrativo", "Ley 9701": "Administrativo",
    # trámites, bienes y calidad en la Administración
    "Ley 8220": "Administrativo", "Ley 5691": "Administrativo", "Ley 8279": "Administrativo",
    # desarrollo de la comunidad, junto con la Ley 3859 que reforma
    "Ley 9434": "Administrativo",
    "Declaración de Río": "Internacional", "Normas internacionales sin aprobar 217": "Internacional",
    # ya estaban bien ubicadas: el nombre sugiere otra materia, el objeto confirma esta
    "Ley 7789": "Municipal", "Ley 10790": "Municipal", "Ley 3300": "Municipal",
    "Decreto Ejecutivo 41457": "Administrativo", "Ley 8488": "Administrativo", "Ley 10987": "Administrativo", "Ley 8422": "Administrativo", "Decreto Ejecutivo 43808": "Administrativo", "Ley 8823": "Administrativo",
    "Ley 9986": "Administrativo", "Decreto Ejecutivo 33411": "Administrativo", "Ley 9158": "Administrativo", "Decreto Ejecutivo 32333": "Administrativo", "Ley 8346": "Administrativo", "Ley 7495": "Administrativo",
    "Ley 7494": "Administrativo", "Ley 10437": "Administrativo",
    "Decreto Ejecutivo 40932": "Derechos humanos", "Decreto Ejecutivo 39062": "Derechos humanos", "Ley 9204": "Derechos humanos", "Decreto Ejecutivo 39386": "Derechos humanos",
    "Decreto Ejecutivo 44280": "Ambiental", "Decreto Ejecutivo 46042": "Ambiental", "Decreto Ejecutivo 46041": "Ambiental",
    "Ley 7098": "Agrario",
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
