"""final109 + notas del autor -> final110: referencias del capítulo 4 con las fuentes nuevas de las notas al pie."""
import sys, copy, re, unicodedata
from docx import Document
from docx.oxml.ns import qn
fi, fo = sys.argv[1:3]; d = Document(fi)
ARIAS_NUEVA = 'Arias Coello, A. (s. f.). *La gestión de los procesos* (Unidad didáctica 3). Facultad de Ciencias de la Documentación, Universidad Complutense de Madrid. https://webs.ucm.es/centros/cont/descargas/documento10142.pdf'
NP = 'https://nexuspj.poder-judicial.go.cr/document/'
SP = 'Sala Primera de la Corte Suprema de Justicia. '
PG = 'Procuraduría General de la República. '
SIN = '. Sistema Costarricense de Información Jurídica. https://sinalevi.go.cr/ResultadosPronunciamiento/Informacion?param1='
NUEVAS = [
 'Gonzalez Jardon, C. (2025, 29 de agosto). *¿Gestión de producto o gestión de proyectos? La falsa batalla que está frenando a tu empresa*. El Arte de Gestionar Proyectos. https://elartedegestionarproyectos.com/gestion-de-producto-o-gestion-de-proyectos-la-falsa-batalla-que-esta-frenando-a-tu-empresa/',
 'Gonzalez Jardon, C. (2026, 29 de noviembre). *Procesos, productos y servicios: No es lo mismo, aunque lo llamemos igual*. El Arte de Gestionar Proyectos. https://elartedegestionarproyectos.com/diferencias-entre-procesos-productos-y-servicios-en-las-organizaciones-enfoques-y-como-integrarlos/',
 'Morales Caballero, L. Y. (2025). La gestión pública como factor del desarrollo institucional en América Latina, 2025: Una revisión sistémica. *Aula Virtual*, *6*(13), 2487-2505. https://doi.org/10.5281/zenodo.18166783',
 PG + '(1998, 20 de abril). *Dictamen C-070-1998*' + SIN + '6247',
 PG + '(2002, 7 de enero). *Dictamen C-002-2002*' + SIN + '10923',
 PG + '(2020a, 7 de julio). *Opinión jurídica OJ-093-2020*' + SIN + '22105&param2=0',
 PG + '(2020b, 7 de julio). *Opinión jurídica OJ-094-2020*' + SIN + '22104&param2=0',
 'Sala Constitucional de la Corte Suprema de Justicia. (1992, 1 de julio). *Voto N.° 1992-001739, de las 11:45 horas* (expediente 90-001587-0007-CO). NexusPJ. ' + NP + 'sen-1-0007-83512',
 SP + '(2025a, 18 de septiembre). *Resolución N.° 001293-F-S1-2025, de las 14:35 horas* (expediente 23-001943-1028-CA). NexusPJ. ' + NP + 'sen-1-0004-1337871',
 SP + '(2025b, 23 de octubre). *Resolución N.° 001571-F-S1-2025, de las 15:26 horas* (expediente 24-002292-1028-CA). NexusPJ. ' + NP + 'sen-1-0004-1343199',
 SP + '(2026a, 22 de octubre). *Resolución N.° 001668-F-S1-2026, de las 13:54 horas* (expediente 25-001006-1028-CA). NexusPJ. ' + NP + 'sen-1-0004-1439784',
 SP + '(2026b, 29 de octubre). *Resolución N.° 001732-S1-2026, de las 9:45 horas* (expediente 21-003206-1027-CA). NexusPJ. ' + NP + 'sen-1-0004-1438140',
 SP + '(2026c, 12 de noviembre). *Resolución N.° 001803-F-S1-2026, de las 10:42 horas* (expediente 19-000003-1027-CA). NexusPJ. ' + NP + 'sen-1-0004-1439825',
 SP + '(2026d, 12 de noviembre). *Resolución N.° 001805-F-S1-2026, de las 10:46 horas* (expediente 24-000025-1625-CI). NexusPJ. ' + NP + 'sen-1-0004-1439827',
 SP + '(2026e, 12 de noviembre). *Resolución N.° 001807-F-S1-2026, de las 10:50 horas* (expediente 24-000080-1028-CA). NexusPJ. ' + NP + 'sen-1-0004-1439829',
 'Tello Condor, A. M., Ulloa Enríquez, M., & Allayca Guambo, F. E. (2023). Metodología Deming (PHVA) en el mejoramiento de procesos productivos en la Empresa "Inoxidables Élite" de la ciudad de Riobamba – Ecuador. *LATAM Revista Latinoamericana de Ciencias Sociales y Humanidades*, *4*(3), 943-953. https://doi.org/10.56712/latam.v4i3.1124',
]
def nz(s): return unicodedata.normalize('NFKD', s.replace('*', '')).encode('ascii', 'ignore').decode().lower()
def partes(s):
    return [(seg, k % 2 == 1) for k, seg in enumerate(s.split('*')) if seg]
def clona(modelo, texto):
    p = copy.deepcopy(modelo._p)
    for ch in list(p):
        if ch.tag != qn('w:pPr'): p.remove(ch)
    for txt, ital in partes(texto):
        r = p.makeelement(qn('w:r'), {})
        if ital:
            rpr = r.makeelement(qn('w:rPr'), {}); rpr.append(rpr.makeelement(qn('w:i'), {})); r.append(rpr)
        t = r.makeelement(qn('w:t'), {}); t.text = txt; t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve'); r.append(t); p.append(r)
    return p
P = d.paragraphs
h4 = [i for i, p in enumerate(P) if p.style.name == 'Heading 1' and p.text.strip() == '4. La persona en el centro'][0]
fin = next(i for i in range(h4 + 1, len(P)) if P[i].style.name == 'Heading 1')
hr = [i for i in range(h4, fin) if P[i].text.strip() == 'Referencias'][-1]
lista = [p for p in P[hr + 1:fin] if p.text.strip()]
ar = [p for p in lista if p.text.startswith('Arias Coello, A. (s. f.)')]; assert len(ar) == 1
ar[0]._p.addprevious(clona(ar[0], ARIAS_NUEVA)); ar[0]._p.getparent().remove(ar[0]._p)
P = d.paragraphs; lista = [p for p in P[hr + 1:fin + 1] if p.text.strip() and p.style.name == 'Referencia']
n = 0
for ref in NUEVAS:
    if any(nz(p.text)[:70] == nz(ref)[:70] for p in lista): continue
    sig = next((p for p in lista if nz(p.text) > nz(ref)), None)
    if sig is not None: sig._p.addprevious(clona(sig, ref))
    else: lista[-1]._p.addnext(clona(lista[-1], ref))
    n += 1
    P = d.paragraphs; lista = [p for p in P[hr + 1:fin + 1] if p.text.strip() and p.style.name == 'Referencia']
d.save(fo); print('referencias nuevas', n)

# orden APA de la lista completa del capítulo 4: autor, año (s. f. primero), letra, fecha
d = Document(fo); P = d.paragraphs
h4 = [i for i, p in enumerate(P) if p.style.name == 'Heading 1' and p.text.strip() == '4. La persona en el centro'][0]
fin = next(i for i in range(h4 + 1, len(P)) if P[i].style.name == 'Heading 1')
hr = [i for i in range(h4, fin) if P[i].text.strip() == 'Referencias'][-1]
lista = [p for p in P[hr + 1:fin] if p.text.strip() and p.style.name == 'Referencia']
MES = {m: k for k, m in enumerate(['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'setiembre', 'octubre', 'noviembre', 'diciembre'])}
MES['setiembre'] = MES['septiembre']
def clave(t):
    m = re.match(r'^(.*?)\s\((s\. f\.(?:-[a-z])?|\d{4}[a-z]?)(?:, (\d+) de (\w+))?\)', t)
    if not m: return (nz(t), 0, '', 0, 0, nz(t))
    autor, fecha, dia, mes = m.groups()
    if fecha.startswith('s. f'): anio, letra = 0, fecha[-1] if '-' in fecha else ''
    else: anio, letra = int(fecha[:4]), fecha[4:]
    ley = re.match(r'^Ley N\.° (\d+)', autor)
    a = ('ley n ' + ley.group(1).zfill(6)) if ley else nz(autor)
    return (a, anio, letra, MES.get(mes or '', 0), int(dia or 0), nz(t))
orden = sorted(lista, key=lambda p: clave(p.text))
ancla = lista[0]._p.getprevious()
for p in lista: p._p.getparent().remove(p._p)
for p in orden: ancla.addnext(p._p); ancla = p._p
d.save(fo); print('ordenadas', len(orden))
