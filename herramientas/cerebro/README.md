# Cerebro de Muniverso, capa 1: índice del acervo

Índice de búsqueda del acervo en Supabase. No guarda el texto completo: guarda metadatos, un extracto, el índice de palabras y los vectores. El texto se lee en GitHub con la ruta.

## Estado (24 de diciembre de 2026)

- **`cerebro_docs`** (18.658 documentos): metadatos y extracto.
- **`cerebro_docs_vec`**: el vector de cada documento (EmbeddingGemma 2, 256 dimensiones) en 1 byte por dimensión (`q`) y su signo en 1 bit (`b`).
- **`cerebro_palabras`**: las palabras de cada documento (`es_muni`) como números. `comunes` lleva los números de `cerebro_terminos.n`, comprimidos: guarda la diferencia de cada uno con el anterior en 1 a 3 bytes (`cerebro_cerrar` comprime y `cerebro_abrir` recupera la lista exacta; el índice usa `cerebro_abrir(comunes)`); `raras`, el `hashtextextended(palabra, 0)` de las que no tienen número. Se consultan con `cerebro_docs_con(array[...])`, que usa `cerebro_palabras_idx`. La columna `relleno` obliga a guardar las listas aparte y mantiene pequeño el índice: no quitarla.
- **`cerebro_frag`** (189.903 pasajes): posición, `celda` (vecindario) y el vector guardado como diferencia con el centro de su vecindario: `radio` (tamaño por 20.000, en 2 bytes), `q` (1 byte por dimensión) y `b` (signos). La distancia es `1 + (centro <#> v) - radio / 20000 * (1 - (q <=> v))`, con `v` de norma 1. `cerebro_buscar_v5` revisa los 40 vecindarios más próximos, filtra 1.500 pasajes con `b` y mide esos con `q`.
- **`cerebro_centros`**: los 400 centros. `cerebro_poner_emb2` asigna la celda y comprime cada pasaje nuevo. No modificar un centro: los pasajes de su vecindario dependen de él. `cerebro_frag` no tiene índice único por (`doc_id`, `orden`), para ahorrar espacio: los repetidos los evita `cerebro_poner_emb2`; no insertar pasajes por otra vía.
- **`cerebro_terminos`**: las 65.536 palabras más frecuentes, con su número `n` (fijo, no cambiarlo) y en cuántos documentos están. `cerebro_refrescar_terminos()` recuenta los domingos; las demás palabras se cuentan en el momento.
- **Memoria:** la tarea `cerebro-en-memoria` (pg_cron, cada 20 minutos) mantiene cargados los pasajes y sus centros. En frío una búsqueda tardaba cerca de 1 segundo; en caliente, 0,2.
- **Espacio:** 194 MB de los 500 del plan gratuito. Tope fijado por Edward: 196 MB. El índice `cerebro_palabras_idx` conviene construirlo con `maintenance_work_mem = '64MB'` (tarda un minuto; con 128 MB queda más grande). Los reglamentos municipales no tienen pasajes: serían 79.450 y unos 32 MB más.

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
3. Correr `select cerebro_refrescar_terminos()`.
4. Si una ficha cambió de carpeta, actualizar su `ruta` en `cerebro_docs` y en `cerebro_subtemas.rutas`: `actualizar.py` no detecta las rutas viejas.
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
