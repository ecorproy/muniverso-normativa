# Afinado del modelo del teléfono

Datos y receta para afinar con LoRA el modelo que la app descarga (Qwen3 4B Instruct 2507), con el mismo formato
de mensajes que usa la app (`Sintesis.SISTEMA` + `mensajeUsuario`).

- `datos.py`: arma los ejemplos sin modelo maestro. (A) Cada resolución o dictamen de las líneas jurisprudenciales con su
  frase «qué decide», frente a su pasaje del acervo y dos pasajes ajenos. (B) Las guías de Orientación de la app. (C)
  Abstención: pasajes que no responden. Todo ejemplo pasa el control de la app: marcas existentes, números presentes en
  el pasaje y coincidencia de palabras.
- `entreno.jsonl` (2.967) y `prueba.jsonl` (156).
- `afinar.py`: se pega en una celda de Kaggle (GPU T4 x2, Internet activado) o de Colab (T4). Mide antes y después con la
  regla de la app, entrena una época y deja el modelo en GGUF Q4_K_M, del mismo tamaño que el actual (~2,5 GB).

El modelo afinado solo se ofrece en la app si pasa `BancoModelosTest`.
