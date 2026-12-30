# Cerebro de Muniverso, capa 1: índice del acervo

Índice de búsqueda del acervo en Supabase. No guarda el texto completo: guarda metadatos, un extracto, el índice de palabras y los vectores. El texto se lee en GitHub con la ruta.

## Estado (30 de diciembre de 2026)

- **`cerebro_docs`** (21.232 documentos): metadatos. La fuente y la serie no se guardan: salen de la ruta con las funciones `fuente` y `serie`. El enlace se guarda en clave corta (`enl`) y lo arma la función `enlace`. Se piden igual que antes (`select=ruta,fuente,serie,enlace`, o `d.fuente` con alias de tabla); solo `select *` ya no los trae. La ruta no se puede repetir (`cerebro_docs_ruta_unica`), pero `on conflict (ruta)` no sirve: para cargar, usar `cerebro_ingestar`.
- **`cerebro_extractos`**: los extractos (primeros 700 caracteres), en bloques de 64 para que se compriman juntos. `cerebro_docs.ext` = bloque × 64 + posición. Se siguen pidiendo como `extracto` (`select=ruta,extracto` o `d.extracto`): lo resuelve la función `extracto(cerebro_docs)`. Los recién cargados quedan en `extracto_nuevo` hasta `cerebro_consolidar()`.
- **`cerebro_docs_vec`**: el vector de cada documento (EmbeddingGemma 2, 256 dimensiones) en 1 byte por dimensión (`q`) y su signo en 1 bit (`b`).
- **`cerebro_terminos`**: las 65.536 palabras más frecuentes (`es_muni`), con su número `n` (fijo, no cambiarlo), en cuántos documentos están (`ndoc`) y en cuáles: `docs` es una lista comprimida (`id` del documento menos 32.768; se lee con `cerebro_abrir`) y `mapa`, para las muy frecuentes, un bit por documento. Cada palabra usa una de las dos formas.
- **`cerebro_raras`**: las palabras sin número, por su `hashtextextended(palabra, 0)`, en 1.024 cajones (`hash & 1023`): `h` el hash y `d` el documento.
- **`cerebro_palabras`**: solo lo recién cargado, hasta que `cerebro_consolidar()` lo pasa a las dos anteriores. Normalmente está vacía. `comunes` va comprimido (`cerebro_cerrar` y `cerebro_abrir`). La búsqueda la consulta siempre, así que lo recién cargado aparece de inmediato.
- `cerebro_docs_con(array[...])` devuelve los documentos que tienen todas las palabras. `cerebro_quitar(ids)` saca documentos de las listas: lo llaman solos la carga, al repetir un documento, y un disparador, al borrarlo de `cerebro_docs`.
- El `id` de un documento no puede pasar de 65.535 (va por 23.643); `cerebro_consolidar()` avisa si ocurre.
- **`cerebro_frag`** (229.228 pasajes): posición, `celda` (vecindario) y el vector guardado como diferencia con el centro de su vecindario: `radio` (tamaño por 20.000, en 2 bytes), `q` (1 byte por dimensión) y `b` (signos). La distancia es `1 + (centro <#> v) - radio / 20000 * (1 - (q <=> v))`, con `v` de norma 1. `cerebro_buscar_v5` revisa los 40 vecindarios más próximos, filtra 1.500 pasajes con `b` y mide esos con `q`.
- **`cerebro_centros`**: los 400 centros. `cerebro_poner_emb2` asigna la celda y comprime cada pasaje nuevo. No modificar un centro: los pasajes de su vecindario dependen de él. `cerebro_frag` no tiene índice único por (`doc_id`, `orden`), para ahorrar espacio: los repetidos los evita `cerebro_poner_emb2`; no insertar pasajes por otra vía.
- **Memoria:** la tarea `cerebro-en-memoria` (pg_cron, cada 20 minutos) mantiene cargados los pasajes y sus centros. En frío una búsqueda tardaba cerca de 1 segundo; en caliente, 0,2.
- **Espacio:** 157 MB (30 de diciembre). Ese día bajó de 167 al quitar lo repetido en `cerebro_docs` y comprimir las listas de palabras, con resultados idénticos en los 173 subtemas, las 63.291 listas y las 21.232 fichas. A cambio, volver a cargar un documento que ya estaba tarda unos 4 segundos por lote. Medido y descartado: menos bits por vector (con 4 bits se pierde el 13 % de los 24 mejores pasajes; con 6, el 4 %) y agrupar los pasajes de 26 en 26 (ahorra unos 11 MB, pero esa parte de la búsqueda pasa de 31 a 150 ms). Tope fijado por Edward: 196 MB; el plan gratuito da 500. El 24 de diciembre las palabras bajaron de 50 a unos 15 MB, con resultados idénticos en 65.536 palabras y en los 173 subtemas. Los reglamentos municipales no tienen pasajes: serían 79.450 y unos 32 MB más.

- **Funciones:** la definición de todas está en `funciones.sql`.

## Consultar

`cerebro-buscar`, con la clave pública del proyecto (100 búsquedas al día por red, 1.500 en total):

```
POST https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-buscar
{ "consulta": "texto", "cuantos": 10, "fuente": "Jurisprudencia contencioso administrativa (TCA)" }
```

La función calcula el vector de la consulta. Cada resultado trae `enlace` (fuente oficial), `texto_completo` (GitHub) y la posición del mejor pasaje (`frag_ini`, `frag_fin`).

## Agregar documentos nuevos

1. Sacar la lista de rutas indexadas (`select ruta from cerebro_docs`) y correr `python3 actualizar.py rutas.txt carpeta`.
2. Cargar `nuevos_docs.jsonl` y `nuevos_emb.jsonl` por `cerebro-vectores` (cabecera `x-prueba`), o activando por un rato `cerebro-ingesta-temporal` con una clave nueva: en el código va solo su huella SHA-256 y una hora de vencimiento. Desactivarla al terminar.
3. Correr `select cerebro_consolidar()`, después `select cerebro_refrescar_terminos()` y, tras cargas grandes, `vacuum full cerebro_terminos` y `vacuum full cerebro_raras`.
   En la jurisprudencia comparada, `actualizar.py` indexa además la ratio, el resultado y los descriptores de la ficha, en español (pasajes con `orden` 900 en adelante, uno por la ratio, otro por el resultado y uno por cada grupo de descriptores, con la posición del primer pasaje del texto).
4. Si una ficha cambió de carpeta, actualizar su `ruta` en `cerebro_docs` (la fuente y la serie cambian solas) y en `cerebro_subtemas.rutas`: `actualizar.py` no detecta las rutas viejas.
5. Tras cargas grandes (más de un 20 % de pasajes nuevos), reordenar la tabla: `cluster cerebro_frag using cerebro_frag_celda_idx`. Necesita espacio libre para una copia temporal de la tabla. Recalcular los centros exige generar de nuevo los vectores de los pasajes.

## Capa 2: responder con citas verificadas

Función `cerebro-responder` (código en `funciones/cerebro-responder/`):

1. Busca en `cerebro_docs`. Las preguntas largas se buscan con cualquiera de sus términos, y se premia a los documentos que los tienen todos.
2. Lee en GitHub el texto completo de los mejores documentos (hasta 8; como máximo 2 leyes o reglamentos, para que no desplacen a la jurisprudencia).
3. Elige los párrafos que contienen los términos de la pregunta.
4. Pide la respuesta a los servicios de IA gratuitos configurados en el proyecto (Gemini, Groq, Cerebras, Cloudflare, Mistral, OpenRouter, Hugging Face), con reglas fijas: solo las fuentes, cita [F#], comillas solo para texto exacto, «Sala Constitucional», y fundamento, argumentación y conclusión.
5. Verifica cada cita entre comillas contra el texto de las fuentes y avisa de cualquier [F#] que no exista.

Entrada: `{ "pregunta": "...", "fuente": "...", "fuentes": 6, "vector": [384] }`. Salida: `respuesta`, `fuentes` (con enlace oficial y texto completo) y `verificacion`.

Seguridad: el mismo sello HMAC y los mismos cupos de `muniverso-ia`, o la cabecera `x-prueba` con `muniverso_config.token_prueba_cerebro`. Prueba local: `python3 preguntar.py "pregunta"`; con vector: `python3 preguntar.py "pregunta" '{"vector": '$(node vec.mjs "pregunta")'}'`.
