# Paquete del cerebro de Muniverso (sin internet)

Lo descarga la app Muniverso (Ajustes → Cerebro en el teléfono) para buscar por significado en el acervo sin conexión.

- `fragvec.bin`: vectores de EmbeddingGemma 2 (256 dimensiones, int8 escalado por vector) de los fragmentos del acervo, los mismos del servidor.
- `fragtxt.bin` + `fragoff.bin`: texto de cada fragmento (UTF-8) y sus posiciones. `fragdoc.bin`: documento de cada fragmento (índice en `docs.tsv`).
- `docvec.bin`: vector de cada documento. `lineas.json`: síntesis de las líneas jurisprudenciales con su vector.
- `manifiesto.json`: partes comprimidas (gzip) y huella SHA-256 de cada archivo.

Se genera desde las tablas `cerebro_frag`, `cerebro_docs` y `cerebro_subtemas` de Supabase y del texto de este repositorio.
