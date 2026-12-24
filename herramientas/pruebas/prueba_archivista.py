#!/usr/bin/env python3
"""Pruebas mínimas del archivista y del guardado de NexusPJ. No usan la red ni escriben en el acervo.
Uso: python herramientas/pruebas/prueba_archivista.py"""
import collections, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import archivista as A  # noqa: E402

OTROS = "Otros procesos contencioso-administrativos"
JI = "Jerarquía impropia municipal"

# 1. La serie «Jerarquía impropia municipal» ya no es el cajón por defecto.
assert A.SERIES_TCA[-1] == OTROS and JI in A.SERIES_TCA
assert A.serie_tca("Proceso de conocimiento", "El actor demanda al Estado el pago de daños y perjuicios.") == OTROS
assert A.serie_tca("Amparo de legalidad", "Se acusa la falta de respuesta de la Administración.") == OTROS
assert A.serie_tca("Medida cautelar", "Se solicita suspender los efectos del acto.") == OTROS
assert A.serie_tca("Jerarquía Impropia", "Se conoce el asunto elevado por la corporación local.") == JI
assert A.serie_tca("Proceso de conocimiento", "Este Tribunal, como jerarca impropio bifásico, conoce del asunto.") == JI
assert A.serie_tca("", "Conoce este Tribunal como contralor no jerárquico de legalidad.") == JI
assert A.serie_tca("", "Conoce este Tribunal como contralor no jer á rquico de legalidad.") == JI
# 2. Las demás series no cambian.
assert A.serie_tca("Veto", "x") == "Veto municipal"
assert A.serie_tca("Apelación por inadmisión", "x") == "Apelación por inadmisión"
assert A.serie_tca("Apelación Municipal", "apelación contra el acuerdo del Concejo Municipal") == "Apelación contra acuerdos del Concejo"
assert A.carpeta_tca("Apelación contra acuerdos del Concejo") == A.POR_CLASIFICAR and A.carpeta_tca("Veto municipal") == A.POR_CLASIFICAR and A.carpeta_tca(JI) == A.POR_CLASIFICAR and A.carpeta_tca("Apelación contra actos del alcalde") == A.POR_CLASIFICAR and A.carpeta_tca("Apelación por inadmisión") == A.POR_CLASIFICAR and A.carpeta_tca("Otros procesos contencioso-administrativos") == "Otros procesos contencioso-administrativos"

# 3. Tildes separadas: solo se unen palabras conocidas y solo se quitan espacios.
V = collections.Counter({"josé": 50, "resolución": 90, "artículo": 80, "jerárquico": 30, "órgano": 40, "indicó": 30, "así": 60, "como": 99,
                         "el": 99, "san": 50, "uno": 20, "dos": 20, "contrato": 30, "convenio": 30})
sucio = ("San Jos é , a las diez horas. La resoluci ó n indic ó que el ó rgano jer á rquico, as í como el art í culo, " * 3
         + "uno ó dos; contrato ó convenio; deber á aportar.")
limpio = A.unir_tildes(sucio, V)
assert "San José ," in limpio and "resolución" in limpio and "indicó que" in limpio and "el órgano" in limpio and "jerárquico" in limpio
assert "así como" in limpio and "artículo" in limpio
assert "uno ó dos" in limpio and "contrato ó convenio" in limpio          # «ó» entre palabras completas no se toca
assert "deber á aportar" in limpio                                          # lo que no está en el vocabulario no se toca
assert limpio.replace(" ", "") == sucio.replace(" ", "")
assert A.unir_tildes("Texto sin el defecto: uno ó dos.", V) == "Texto sin el defecto: uno ó dos."
pegado = "El artí culo 5 de la resolució n. " * 12
assert A.unir_tildes(pegado, V).count("artículo") == 12 and A.unir_tildes(pegado, V).count("resolución") == 12

# 4. Materia de la ficha según el tema de la búsqueda (no todo es «Municipal»).
import nexus_resoluciones as N  # noqa: E402
assert N.materia_de("Penal - dolo eventual") == "Penal (dolo eventual)"
assert N.materia_de("Reajuste de precios") == "Contratación pública (Reajuste de precios)"
assert N.materia_de("Colegios profesionales") == "Colegios profesionales"
assert N.materia_de("Veto municipal") == "Municipal (Veto municipal)"
assert N._exp("18-006750-1027-CA") == N._exp("180067501027CA")
# 5. Código de la resolución del TSE según el nombre de su archivo.
import tse_resoluciones as T  # noqa: E402
B = "https://www.tse.go.cr/juris/municipales/"
for nombre, codigo in {"0464-1998.HTM": "0464-1998", "0744-BIS-1998.HTM": "0744-BIS-1998", "0344-bis-1997.HTM": "0344-BIS-1997",
                       "0927-M%20-2008.HTM": "0927-M-2008", "1475-M-2008l.html": "1475-M-2008", "2363-E11-2026.html": "2363-E11-2026",
                       "7114-M-SE-2026.html": "7114-M-SE-2026", "SSC-13270-2019.html": None, "SSC%2000817-2016.html": None}.items():
    assert T.codigo_de_enlace(B + nombre) == codigo, nombre
# 6. Vocal perdida al leer mal el texto: la decide el vocabulario.
assert A.reparar("ARTÃ\ufffdCULO y Ã\ufffdngeles, JosÃ©", {"artículo", "ángeles"}) == "ARTÍCULO y Ángeles, José"
# 7. Lo que ya se ordenó por ratio decidendi no vuelve a clasificarse por la búsqueda.
SC = "Jurisprudencia constitucional (Sala Constitucional)"
assert (SC, "Reajuste de precios") in N.POR_RATIO and N.raiz("Sala Constitucional") == SC
assert N.carpeta_de(SC, "Reajuste de precios") == "Por clasificar" and N.carpeta_de(SC, "Veto municipal") == "Por clasificar"
assert N.carpeta_de(SC, "Municipalidad de Escazú") == N.carpeta_de(SC, "Paridad de género municipal") == "Por clasificar"
assert N.carpeta_de("Jurisprudencia contencioso administrativa (TCA)", "Veto municipal") == "Veto municipal"
print("prueba_archivista: todo bien")
