# Auditoría de incongruencias, inexactitudes y humanización (28 de noviembre de 2026)

Alcance: el libro entero (introducción, capítulos 1 a 4, los 36 temas, la conclusión y los anexos), sobre el texto verificado de final76. Regla del encargo: no tocar el fondo. Skills aplicadas: `humanizer`, `investigacion-juridica-cr` y `tecnicas-de-analisis-juridico` (técnica 6, pensamiento de sistemas, en su comprobación «cada cita dice lo que el escrito le hace decir»).

Esta auditoría complementa la del 27-11-2026 («Auditoría completa de contradicción y exactitud»), que ya cotejó unas 2100 citas textuales, las paráfrasis de artículos, las tesis de los temas y las remisiones de los capítulos a los temas. Aquí se revisó lo que aquella no cubría y lo que se escribió después.

## 1. Incongruencias internas

| Comprobación | Resultado |
|---|---|
| Remisiones entre temas («tema N») | 0 errores. Se revisaron todas las menciones en las que el contexto podía apuntar a otro tema, unas 60. Las dudosas se cotejaron con el tema de destino: el comité de la persona joven (temas 2 y 22), el derecho de información sobre un centro de cuido (temas 20 y 14), los niños migrantes de Tarrazú (temas 21 y 12), el caso de Coto Brus (temas 14 y 13) y el Índice Cantonal de Seguridad Ciudadana (temas 26 y 4). Todas están donde se dice. |
| Remisiones con «se verá» o «se vio» | 0 casos en dirección equivocada. |
| Cifras de municipalidades y cantones | Coherentes: 84 cantones y 7 concejos municipales de distrito, 91 territorios (tema 32). «81 municipalidades» aparece solo dentro de la cita de Leiva Poveda (2016), que habla de su fecha. «73 gobiernos locales» es la muestra del Informe Estado de la Nación. La suma del tema 4 cuadra: 48 + 31 + 5 = 84. |
| Nombre y año de cada ley | Sin variantes: cada ley se cita con el mismo nombre y año en todo el libro. |
| Terminología | No aparece «Sala IV» ni «Sala Cuarta». |

## 2. Inexactitudes: texto escrito después de la auditoría del 27-11

Se cotejó con el texto de las normas en el repositorio todo lo que entró en final74:

| Pasaje | Cita | Resultado |
|---|---|---|
| Capítulo 3, *Titularidad, ejercicio y cumplimiento* | CP, art. 169 | Correcta |
| | LGAP, arts. 4, 59 y 70 | Correctas |
| | CM, art. 3 | Correcta |
| | LGAP, art. 66 (cita textual) | Literal |
| Tema 1, indicadores | Ley 9028, art. 36 (multas y clausura de locales) | Correcta |
| | Ley 10942, art. 3 (fiscalización municipal de quemas) | Correcta |
| | Ley 10141, art. 2 (vacunación contra la rabia) | Correcta |
| | CM, art. 85 (multas por lotes sucios) | Correcta |

Se volvieron a correr los verificadores sobre el texto actual:

- **Cribado de paráfrasis** (`audita_parafrasis.py`). Las oraciones de menor coincidencia son las mismas que la auditoría anterior ya revisó a mano, más las nuevas del tema 1, que se cotejaron arriba.
- **Fichas del IGSM** (`audita_igsmf.py`). Un solo aviso: el tema 5, p. 74, puentes. Ya se había confirmado como correcto.
- **Ubicaciones forzadas a mano** (`audita_manual.py`). Sin cambios frente a la auditoría anterior.
- **Word contra fuente** (`audita_word.py`). Solo las tres diferencias conocidas: la leyenda de la figura 6 y dos referencias del Tribunal Contencioso con enlace a NexusPJ.

## 3. Pendiente de verificación en fuente oficial

**Introducción, artículo 62 del Código Municipal «en su texto original».**

- La cita reproduce un texto con estas partes:
  - las donaciones, que solo son posibles con ley especial;
  - los préstamos o arrendamientos;
  - el párrafo «Como excepción…», con las ayudas temporales, las subvenciones y las becas.
- Las fuentes consultadas (sitios de municipalidades y fichas del SCIJ) muestran ese texto vigente hacia 2004–2008.
- Una ficha de la PGR sobre el expediente legislativo 13.705 (proyecto de reforma del artículo 62, publicado en La Gaceta n.° 208 del 27 de octubre de 1999) transcribe como texto propuesto el párrafo «Como excepción…».
- Eso sugiere que ese párrafo pudo entrar por reforma y no estar en la versión de 1998.
- No se pudo abrir la versión 1 del artículo en el SCIJ, porque la página no carga sin navegador.
- **Por confirmar:** si la cita corresponde a la versión original (1998) o a una versión reformada. Si es la reformada, basta cambiar «en su texto original» por la fecha de la versión, sin tocar el fondo.

Siguen pendientes, de la auditoría anterior, las fuentes sin copia local: Sheldrake, Cortés García 2026, Conan Doyle, Pérez Hernández y Wilches-Chaux.

## 4. Humanización

Se buscaron en todo el texto los patrones de escritura automática de la skill `humanizer`. El cómputo excluye citas textuales y referencias.

| Patrón | Apariciones |
|---|---|
| Rayas | 0 |
| «no solo… sino» | 0 |
| «cabe destacar», «es importante señalar» | 0 |
| «crucial», «clave» como adjetivo | 0 |
| «juega un papel» | 0 |
| «en definitiva», «en conclusión» | 0 |
| «sienta las bases», «panorama», «abordar», «robusto» | 0 |
| «en el marco de» | 3, todas técnicas (presupuestación plurianual, coordinación del CM) |
| «sirve como» | 3, naturales |
| «No es X. Es Y.» | 2 (temas 4 y 13), argumento jurídico legítimo |
| «En el fondo» | 1 (tema 21), en sentido procesal («sobre el fondo»); se conserva |

**La señal que sí aparecía.** Era la misma oración de encuadre, calcada en 11 temas: «La pregunta del tema es cómo hace el gobierno local que…».

- Se reescribió la forma en 6 temas (13, 14, 15, 16, 23 y 24), con el mismo contenido.
- Se conservó el giro en 5 temas (1, 20, 22, 25 y 26), como recurso del libro.
- La línea «Tesis del tema», que repiten los 36 temas, es estructura de la obra y no se tocó.

| Tema | Antes | Después |
|---|---|---|
| 13 | La pregunta del tema es cómo hace el gobierno local que la persona… | Este tema pregunta qué debe hacer el gobierno local para que la persona… |
| 14 | La pregunta del tema es cómo hace el gobierno local que la información que produce y guarda llegue a los vecinos: | Lo que aquí se examina es cómo hace llegar el gobierno local a los vecinos la información que produce y guarda: |
| 15 | La pregunta del tema es cómo hace el gobierno local que las personas… valga. | ¿Qué tiene que hacer el gobierno local para que las personas… valga? Esa es la pregunta de este tema. |
| 16 | La pregunta del tema es cómo hace el gobierno local que esa regla se cumpla cuando… | Con esa regla en la mano, el tema pregunta cómo la cumple el gobierno local cuando… |
| 23 | La pregunta del tema es cómo hace el gobierno local que las personas adultas mayores… | Aquí interesa cómo consigue el gobierno local que las personas adultas mayores… |
| 24 | La pregunta del tema es cómo hace el gobierno local que las personas con discapacidad del cantón ejerzan sus derechos, cuando casi todo lo que les impide ejercerlos es una obra, un trámite o un servicio que depende de él. | Casi todo lo que impide a las personas con discapacidad del cantón ejercer sus derechos es una obra, un trámite o un servicio que depende del gobierno local. Por eso la pregunta del tema es qué hace él para que puedan ejercerlos. |

**Dónde se aplicaron los cambios.**

- **Fuentes del libro.** Se reconstruyeron con 0 errores.
- **Word final77.** El cotejo con la fuente da solo las diferencias conocidas.
- **Tomos.** Se regeneraron desde final77. Texto, XML e imágenes son idénticos a final77, y se conservan las 1533 relaciones de los índices.
- **Documento en Docs.** Los 6 cambios quedan como sugerencias para que el autor las acepte o rechace.

Esta pasada no permite afirmar que el texto esté libre de rasgos de escritura automática. Solo documenta los patrones medidos y los que se corrigieron.

## 5. Sin cambio

- **205 oraciones con tres o más citas.** Partirlas es cambio de forma, pero toca cada oración. Queda para una pasada dedicada, como se anotó el 27-11.
- **Expresiones con valor técnico o de voz del autor.** Se conservaron, por la regla de edición mínima del `humanizer`: los 32 «conviene» de recomendación, los «es decir» y los dos puntos explicativos.
