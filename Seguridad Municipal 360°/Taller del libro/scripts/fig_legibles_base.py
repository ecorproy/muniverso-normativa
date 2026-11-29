"""Base común para las figuras 9 y 13 en versión legible (29-11-2026): letra mínima de 18 px en un lienzo de 1200 px,
que a 16 cm de ancho imprime a 6,8 pt. Filas con altura automática."""
import sys; sys.path.insert(0, '/home/claude/figuras')
from svglib import *
D = '/home/claude/figuras/nuevas/'
W = 1200
OR = '#B07A12'
FB = 18      # cuerpo mínimo
FT = 20      # título de cuadro
MK = {}

def nuevo(h=1600):
    global MK; MK = {}
    return SVG(W, h)

def _mk(s, col):
    if col in MK: return MK[col]
    i = f'm{len(MK)}'; MK[col] = i
    s.add(f'<defs><marker id="{i}" markerWidth="15" markerHeight="15" refX="12" refY="7.5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L15,7.5 L0,15 Z" fill="{col}"/></marker></defs>')
    return i

def flecha(s, d, col=INK, sw=3, dash=None):
    m = _mk(s, col); da = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" marker-end="url(#{m})"{da}/>')

def nota(s, y, t, fs=None, col=INK2, width=W - 60, italic=True, bold=False, anchor='middle', x=None):
    """Texto centrado con ajuste de línea; devuelve la y siguiente."""
    x = W / 2 if x is None else x; fs = fs or FB
    return y + text(s, x, y, t, fs, anchor=anchor, width=width, italic=italic, bold=bold, fill=col)

def titulo(s, y, t, sub=None):
    y = nota(s, y + 30, t, 26, INK, italic=False, bold=True)
    if sub: y = nota(s, y + 2, sub, 19, INK2)
    return y + 6

def seccion(s, y, t, sub=None):
    y = nota(s, y + 26, t, max(23, FT), INK, italic=False, bold=True)
    if sub: y = nota(s, y, sub, FB, INK2)
    return y

def fila(s, y, items, x0=20, total=W - 40, gap=24, widths=None, tfs=None, bfs=None, flechas=False, hmin=0, col_flecha=INK, pad=34):
    """items: (titulo, cuerpo, relleno, trazo[, discontinuo[, color_título]]). Devuelve (y_final, cajas)."""
    n = len(items); tfs = tfs or FT; bfs = bfs or FB
    if widths is None:
        w = (total - gap * (n - 1)) / n; widths = [w] * n
    h = max([hmin] + [need_h(it[0], it[1], widths[k], tfs, bfs, pad=pad) for k, it in enumerate(items)])
    x = x0; cajas = []
    for k, it in enumerate(items):
        t, b, f, c = it[:4]; dash = it[4] if len(it) > 4 else None; tc = it[5] if len(it) > 5 else c
        box(s, x, y, widths[k], h, t, b, fill=f, stroke=c, tcol=tc, tfs=tfs, bfs=bfs, r=12, sw=2.5, dash=dash)
        cajas.append((x, y, widths[k], h))
        if flechas and k < n - 1:
            flecha(s, f'M {x + widths[k] + 2} {y + h / 2} L {x + widths[k] + gap - 3} {y + h / 2}', col=col_flecha)
        x += widths[k] + gap
    return y + h, cajas

def leyenda(s, y, items=None):
    items = items or [(INK, None, 'flujo de trabajo'), (AZ, None, 'dirección y control'), (VE, None, 'recursos y apoyo'), (OR, '8,6', 'retroalimentación y mejora')]
    x = 24
    for col, dash, t in items:
        if x + 54 + len(t) * FB * 0.56 > W - 10: x = 24; y += FB * 1.6
        flecha(s, f'M {x} {y} L {x + 46} {y}', col=col, sw=2.5, dash=dash)
        text(s, x + 54, y + 6, t, FB, anchor='start', fill=INK2)
        x += 54 + len(t) * FB * 0.56 + 34
    return y + 26

def fuentes(s, y, t):
    return nota(s, y + 22, t, FB, INK2)

def cierra(s, y, nombre):
    s.h = int(y + 22); s.save(D + nombre); print(nombre, s.h)
