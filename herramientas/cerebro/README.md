# Cerebro de Muniverso, capa 1: índice del acervo

Índice de búsqueda del acervo en Supabase. No guarda el texto completo: guarda metadatos, un extracto, el índice de palabras y los vectores. El texto se lee en GitHub con la ruta.

## Estado (23 de diciembre de 2026)

- **`cerebro_docs`** (17.128 documentos): metadatos, extracto y vector `emb2` (EmbeddingGemma 2, 256 dimensiones).
- **`cerebro_palabras`**: lexemas de cada documento (`es_muni`), uno por línea y comprimidos. Se consultan con `array_to_tsvector(string_to_array(palabras, E'\n')) @@ consulta`, que usa `cerebro_palabras_idx`.
- **`cerebro_frag`** (174.139 pasajes): posición, vector y `celda` (vecindario). No tiene índice de vectores: la tabla está ordenada por vecindarios. `cerebro_buscar_v5` revisa los 40 más próximos a la pregunta y mide la distancia exacta con las 256 dimensiones.
- **`cerebro_centros`**: los 400 centros de esos vecindarios. `cerebro_poner_emb2` asigna la celda de cada pasaje nuevo.
- **`cerebro_terminos`**: en cuántos documentos aparece cada palabra, solo si está en 2 o más; las demás las cuenta `cerebro_buscar_v5` en el momento. Se refresca los domingos con `cerebro_refrescar_terminos()`.
- **Memoria:** la tarea `cerebro-en-memoria` (pg_cron, cada 20 minutos) mantiene cargados los pasajes y sus centros. En frío una búsqueda tardaba cerca de 1 segundo; en caliente, 0,2.
- **Espacio:** unos 280 MB de los 500 del plan gratuito. Los reglamentos municipales no tienen pasajes.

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
5. Tras cargas grandes (más de un 20 % de pasajes nuevos), reordenar la tabla: `cluster cerebro_frag using cerebro_frag_celda_idx`. Necesita espacio libre para una copia temporal de la tabla. Si el contenido nuevo es de otra materia, conviene recalcular los centros.

## Capa 2: responder con citas verificadas

Función `cerebro-responder` (código en `funciones/cerebro-responder/`):

1. Busca en `cerebro_docs`. Las preguntas largas se buscan con cualquiera de sus términos, y se premia a los documentos que los tienen todos.
2. Lee en GitHub el texto completo de los mejores documentos (hasta 8; como máximo 2 leyes o reglamentos, para que no desplacen a la jurisprudencia).
3. Elige los párrafos que contienen los términos de la pregunta.
4. Pide la respuesta a los servicios de IA gratuitos configurados en el proyecto (Gemini, Groq, Cerebras, Cloudflare, Mistral, OpenRouter, Hugging Face), con reglas fijas: solo las fuentes, cita [F#], comillas solo para texto exacto, «Sala Constitucional», y fundamento, argumentación y conclusión.
5. Verifica cada cita entre comillas contra el texto de las fuentes y avisa de cualquier [F#] que no exista.

Entrada: `{ "pregunta": "...", "fuente": "...", "fuentes": 6, "vector": [384] }`. Salida: `respuesta`, `fuentes` (con enlace oficial y texto completo) y `verificacion`.

Seguridad: el mismo sello HMAC y los mismos cupos de `muniverso-ia`, o la cabecera `x-prueba` con `muniverso_config.token_prueba_cerebro`. Prueba local: `python3 preguntar.py "pregunta"`; con vector: `python3 preguntar.py "pregunta" '{"vector": '$(node vec.mjs "pregunta")'}'`.
