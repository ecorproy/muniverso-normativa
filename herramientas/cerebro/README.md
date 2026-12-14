# Cerebro de Muniverso, capa 1: índice del acervo

Índice de búsqueda de los documentos del acervo en Supabase (tabla `cerebro_docs`), con dos vías que se combinan:

- **Palabras exactas en español** (sin distinguir tildes), sobre el texto completo de cada documento.
- **Significado**, con el modelo abierto `Xenova/multilingual-e5-small` (384 dimensiones). Cada documento tiene un vector calculado con su título, número, materia, serie y los primeros 1.600 caracteres.

La tabla no guarda el texto completo: guarda metadatos, un extracto de 700 caracteres, el índice de palabras y el vector. El texto completo se lee en GitHub con la ruta.

## Consultar

Función `cerebro-buscar` (Supabase Edge Functions), con la clave pública del proyecto:

```
POST https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/cerebro-buscar
{ "consulta": "texto", "cuantos": 10, "fuente": "Jurisprudencia contencioso administrativa (TCA)", "vector": [384 números, opcional] }
```

- Sin `vector`, la parte de significado usa el centro de los tres mejores resultados por palabras (el modelo no cabe en la función).
- Con `vector` (calculado con `consulta.mjs`, prefijo `query: `), la búsqueda por significado es directa.
- Cada resultado trae `enlace` (fuente oficial) y `texto_completo` (GitHub).

## Recargar o agregar documentos

1. `python3 prep.py` → `docs.jsonl` (metadatos y texto para el vector).
2. `node emb.mjs` → `emb.jsonl` (reanuda si se corta).
3. Desplegar de nuevo `cerebro-ingesta-temporal` con un token nuevo en `.token` (nunca en el repositorio), y correr `python3 ingest.py docs` y `python3 ingest.py vectores`. Al terminar, volver a desactivarla.

## Capa 2: responder con citas verificadas

Función `cerebro-responder` (código en `funciones/cerebro-responder/`):

1. Busca en `cerebro_docs`. Las preguntas largas se buscan con cualquiera de sus términos, y se premia a los documentos que los tienen todos.
2. Lee en GitHub el texto completo de los mejores documentos (hasta 8; como máximo 2 leyes o reglamentos, para que no desplacen a la jurisprudencia).
3. Elige los párrafos que contienen los términos de la pregunta.
4. Pide la respuesta a los servicios de IA gratuitos configurados en el proyecto (Gemini, Groq, Cerebras, Cloudflare, Mistral, OpenRouter, Hugging Face), con reglas fijas: solo las fuentes, cita [F#], comillas solo para texto exacto, «Sala Constitucional», y fundamento, argumentación y conclusión.
5. Verifica cada cita entre comillas contra el texto de las fuentes y avisa de cualquier [F#] que no exista.

Entrada: `{ "pregunta": "...", "fuente": "...", "fuentes": 6, "vector": [384] }`. Salida: `respuesta`, `fuentes` (con enlace oficial y texto completo) y `verificacion`.

Seguridad: el mismo sello HMAC y los mismos cupos de `muniverso-ia`, o la cabecera `x-prueba` con `muniverso_config.token_prueba_cerebro`. Prueba local: `python3 preguntar.py "pregunta"`; con vector: `python3 preguntar.py "pregunta" '{"vector": '$(node vec.mjs "pregunta")'}'`.

## Índice por fragmentos (versión 2)

Tabla `cerebro_frag`: cada documento se parte en fragmentos de unos 2.000 caracteres, cortados por párrafos y considerandos. Cada fragmento guarda su posición (`ini`, `fin`) en el texto sin encabezado y un vector `halfvec(384)`. El texto no se guarda: se lee en GitHub.

- **Búsqueda:** `cerebro_buscar_v2` suma una tercera lista, el mejor pasaje de cada documento. Toma los fragmentos más cercanos de todo el índice más el mejor fragmento de cada candidato que encontraron las otras dos vías, y devuelve `frag_ini` y `frag_fin`. `cerebro-responder` pone ese pasaje primero.
- **Series cargadas:** TCA (20.071 fragmentos) y Sala Constitucional (26.654).
- **Para agregar una serie:**
  1. `python3 frag.py "<fuente>" frag_x.jsonl`
  2. `node embf.mjs frag_x.jsonl embf_x.jsonl` (reanuda si se corta)
  3. Activar `cerebro-ingesta-temporal` con un token nuevo y correr `python3 ingest_frag.py embf_x.jsonl`.
  4. Desactivar de nuevo la función.
- **Espacio:** cada fragmento ocupa unos 2 KB con su índice. La PGR completa (unos 45.000 fragmentos) sumaría unos 90 MB.
