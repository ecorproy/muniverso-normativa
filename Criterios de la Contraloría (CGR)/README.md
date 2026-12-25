# Criterios de la Contraloría General de la República

Oficios y resoluciones de la CGR (potestad consultiva, art. 29 de la Ley Orgánica de la Contraloría, Ley 7428; contratación pública; presupuesto), ordenados por el punto jurídico que resolvieron. Los 5.016 están clasificados al 25 de diciembre de 2026. Cada archivo lleva su ficha (número, fecha, emisor, consultante, materia, temas y enlace al PDF oficial en cgrfiles.cgr.go.cr) y el texto del oficio.

Esta carpeta entra en la app desde Muniverso 1.1.4, en la pestaña «Contraloría y Hacienda» de la jurisprudencia, separada de los dictámenes de la PGR.

## Carpetas por punto jurídico

Los criterios leídos pasan de «Criterios y pronunciamientos» a la subcarpeta de su punto jurídico, con la misma numeración de materias que usa la PGR («10 Contratación pública/Refrendo de contratos», por ejemplo). Así, un tema se busca en la misma carpeta en las dos colecciones. Las carpetas sin número («Criterios y pronunciamientos», «Contratación pública», «Fiscalización e informes» y «Auditoría interna») y el primer nivel de «07 Presupuesto municipal» son la entrada de la carga automática: lo que esté ahí aún no se ha leído.

La ficha de cada criterio clasificado agrega:

| Campo | Contenido |
|---|---|
| `punto_juridico` | subcarpeta |
| `sentido_del_criterio` | cómo se resolvió: en consultas, `Emite criterio`, `Atiende en parte`, `No atiende el fondo` u `Opinión sobre proyecto de ley`; en recursos y refrendos, `Con lugar`, `Parcialmente con lugar`, `Sin lugar`, `Rechaza de plano`, `Anula de oficio`, `Autoriza o refrenda` o `Deniega`; en presupuestos, `Aprueba`, `Aprueba en parte` o `Imprueba`; en fiscalización, `Informe de fiscalización`, `Remite un informe de fiscalización` u `Orden de la Contraloría`; además, `Corrige o aclara`, `Devuelve o archiva sin resolver` y `Auto de trámite` |
| `ratio` | regla que resuelve la consulta |
| `considerando_ratio` | dónde está en el oficio |
| `clasificacion_duda` | consultante, norma aplicada, límites y criterios relacionados |

## Campo `clase` en «Criterios y pronunciamientos»

La carga automática trae todo lo que la CGR publica como criterio, no solo los criterios de fondo. Para distinguirlos sin borrar nada, la ficha de cada oficio de «Criterios y pronunciamientos» lleva el campo `clase`:

| `clase` | Regla |
|---|---|
| `opinión sobre proyecto de ley` | el campo `proceso` de la CGR es «Atencion de proyectos de ley», o el asunto nombra un proyecto de ley o un expediente legislativo |
| `rechazo o prevención` | lo dice el asunto de la ficha o el asunto del encabezado del oficio (rechazo, prevención, inadmisibilidad, archivo de la consulta) |
| `criterio` | el texto no contiene ninguna forma de rechazar, prevenir ni archivar sin trámite |
| `por revisar` | señales mezcladas; hay que leerlo |
