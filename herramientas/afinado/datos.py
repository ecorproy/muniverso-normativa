#!/usr/bin/env python3
"""Datos de afinado (LoRA) del modelo del teléfono, con el mismo formato que usa la app (Sintesis.SISTEMA + mensajeUsuario).
Fuentes, sin modelo maestro: (A) cada resolución o dictamen de las líneas jurisprudenciales de la skill Muniverso con su frase
«qué decide», contra su pasaje del acervo y dos pasajes ajenos; (B) las guías de Orientación de la app (explicación humana +
citas literales); (C) abstención: pasajes que no responden. Todo ejemplo pasa el mismo control que la app: marcas existentes,
números presentes en el pasaje y coincidencia de palabras.
Uso: python3 -I datos.py <carpeta lineas de la skill> <acervo muniverso-normativa> <assets de la app> <salida>"""
import json, os, random, re, sys, glob, unicodedata
LINEAS, ACERVO, ASSETS, SAL = sys.argv[1:5]
random.seed(7)
SISTEMA = ("Eres el asistente jurídico de Muniverso, para abogados municipales de Costa Rica. Respondes en español de Costa Rica, "
    "en 2 a 5 oraciones claras; la primera responde directamente la pregunta. Usas SOLO los pasajes numerados que se te dan. Cada oración termina con la marca del pasaje "
    "que la respalda, por ejemplo [2]. No menciones leyes, artículos, dictámenes ni votos que no estén en los pasajes. No des consejos: "
    "explica lo que dicen. El derecho público es un sistema: relaciona los pasajes entre sí, de la norma de mayor rango a la de menor. Si los pasajes no responden la pregunta, escribe solamente: Los pasajes no responden directamente la pregunta [0].")
NO = "Los pasajes no responden directamente la pregunta [0]."
def st(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
VACIAS = set(st("para como cual esta este esto sobre entre desde hasta segun puede debe tiene hace sera pero porque tambien municipal municipalidad articulo que los las del por una con sus son fue ser sin mas").split())
def pal(s): return {w for w in re.findall(r'[a-z0-9ñ]{4,}', st(s)) if w not in VACIAS}
def nums(s): return set(re.findall(r'\d+(?:-\d{2,4})?', s))
def mensaje(preg, pasajes):
    return ("Pregunta: " + preg + "\n\nPasajes:\n" + "\n".join(f"[{i+1}] {e}: {t}" for i, (e, t) in enumerate(pasajes)) +
            "\n\nRespuesta (cada oración con su marca [n]):")
def cuerpo(ruta):
    p = os.path.join(ACERVO, ruta)
    if not os.path.exists(p): return ''
    t = open(p, encoding='utf-8', errors='ignore').read()
    m = re.match(r'---\n.*?\n---\n', t, re.S); return t[m.end():] if m else t
def ventana(texto, guia, n=1100):
    # Las oraciones del texto con más palabras de la guía, en su orden, hasta n caracteres.
    os_ = [o.strip() for o in re.split(r'(?<=[.;:])\s+|\n+', texto) if len(o.strip()) > 30]
    g = pal(guia); pun = sorted(((len(pal(o) & g), i) for i, o in enumerate(os_)), reverse=True)
    tom, tam = [], 0
    for s, i in pun:
        if s == 0 or tam + len(os_[i]) > n: continue
        tom.append(i); tam += len(os_[i])
    return ' '.join(os_[i] for i in sorted(tom))[:n]
ejemplos = []
# (A) Líneas
sub = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'subtemas_frases.json'), encoding='utf-8'))
pool = [d for s in sub for d in s['docs']]
for s in sub:
    for d in s['docs']:
        frase = d['frase'].strip().rstrip('.')
        if len(frase) < 40: continue
        t = cuerpo(d['ruta']); 
        if not t: continue
        pas = ventana(t, frase)
        if len(pal(frase) & pal(pas)) < 0.45 * max(1, len(pal(frase))) or not nums(frase) <= nums(pas + ' ' + d['titulo']): continue
        ajenos = [x for x in random.sample(pool, 6) if x['ruta'] != d['ruta']][:2]
        aj = [(x['titulo'], ventana(cuerpo(x['ruta']), x['frase'], 700)) for x in ajenos]
        if any(not a[1] for a in aj): continue
        k = random.randrange(3); pasajes = aj[:k] + [(d['titulo'], pas)] + aj[k:]
        preg = random.choice(["¿Qué se ha resuelto sobre {t}?", "{T}: ¿cuál es el criterio?", "¿Cómo se resuelve un caso de {t}?", "Necesito el criterio sobre {t}."]).format(t=s['titulo'][0].lower() + s['titulo'][1:], T=s['titulo'])
        ejemplos.append({'tipo': 'linea', 'preg': preg, 'pasajes': pasajes, 'resp': f"{frase} [{k+1}]."})
        # (C) Abstención: la misma pregunta con solo los ajenos.
        if random.random() < 0.12:
            ejemplos.append({'tipo': 'no', 'preg': preg, 'pasajes': aj, 'resp': NO})
# (B) Guías de Orientación
for g in json.load(open(os.path.join(ASSETS, 'orientacion/situaciones.json'), encoding='utf-8')):
    citas = [(c.get('f') or c.get('fuente') or c.get('norma') or 'Fuente', c.get('t') or c.get('texto') or c.get('cita') or '') for c in (g.get('citas') or []) if isinstance(c, dict)]
    citas = [(e, t[:900]) for e, t in citas if len(t) > 60][:4]
    if not citas: continue
    salida = []
    for o in re.split(r'(?<=[.])\s+', g.get('explicacion', '')):
        if len(o) < 25: continue
        mejor = max(range(len(citas)), key=lambda i: len(pal(o) & pal(citas[i][1])))
        if len(pal(o) & pal(citas[mejor][1])) < 0.3 * max(1, len(pal(o))) or not nums(o) <= nums(citas[mejor][1] + citas[mejor][0]): continue
        salida.append(o.rstrip('.') + f" [{mejor+1}].")
    if 2 <= len(salida) <= 5: ejemplos.append({'tipo': 'guia', 'preg': g['titulo'], 'pasajes': citas, 'resp': ' '.join(salida)})
random.shuffle(ejemplos)
corte = max(40, len(ejemplos) // 20)
for nombre, parte in (('prueba', ejemplos[:corte]), ('entreno', ejemplos[corte:])):
    with open(os.path.join(SAL, f'{nombre}.jsonl'), 'w', encoding='utf-8') as f:
        for e in parte:
            f.write(json.dumps({'messages': [{'role': 'system', 'content': SISTEMA}, {'role': 'user', 'content': mensaje(e['preg'], e['pasajes'])},
                {'role': 'assistant', 'content': e['resp']}], 'tipo': e['tipo']}, ensure_ascii=False) + '\n')
from collections import Counter
print(len(ejemplos), 'ejemplos', dict(Counter(e['tipo'] for e in ejemplos)), '· prueba', corte)
