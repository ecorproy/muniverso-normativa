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
