# Catálogo para la app Muniverso

`catalogo.tsv.gz`: una línea por documento indexado (ruta, fuente, serie, título, número, fecha, enlace oficial), separado por tabuladores.
La app lo trae incluido y lo baja de aquí con «Ajustes → Actualizar catálogo». Se genera con `python herramientas/app/generar_catalogo.py`, a partir de las fichas del repositorio y con las mismas reglas de la carga del índice (`herramientas/cerebro/actualizar.py`), sin la práctica administrativa interna. Antes se sacaba de la tabla `cerebro_docs` de Supabase; conviene regenerarlo después de cada carga grande para que la app y el índice listen lo mismo.
