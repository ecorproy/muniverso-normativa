# Criterios de la Contraloría General de la República

Oficios y resoluciones de la CGR (potestad consultiva, art. 29 de la Ley Orgánica de la Contraloría, Ley 7428; contratación pública; presupuesto), ordenados por tipo documental: «Criterios y pronunciamientos», «Contratación pública» y cuatro carpetas temáticas que siguen la numeración de la PGR (07, 11, 15 y 25). Cada archivo lleva su ficha (número, fecha, emisor, consultante, materia, temas y enlace al PDF oficial en cgrfiles.cgr.go.cr) y el texto del oficio.

Esta carpeta entra en la app desde Muniverso 1.1.4, en la pestaña «Contraloría y Hacienda» de la jurisprudencia, separada de los dictámenes de la PGR.

## Campo `clase` en «Criterios y pronunciamientos»

La carga automática trae todo lo que la CGR publica como criterio, no solo los criterios de fondo. Para distinguirlos sin borrar nada, la ficha de cada oficio de «Criterios y pronunciamientos» lleva el campo `clase`:

| `clase` | Regla |
|---|---|
| `opinión sobre proyecto de ley` | el campo `proceso` de la CGR es «Atencion de proyectos de ley», o el asunto nombra un proyecto de ley o un expediente legislativo |
| `rechazo o prevención` | lo dice el asunto de la ficha o el asunto del encabezado del oficio (rechazo, prevención, inadmisibilidad, archivo de la consulta) |
| `criterio` | el texto no contiene ninguna forma de rechazar, prevenir ni archivar sin trámite |
| `por revisar` | señales mezcladas; hay que leerlo |
