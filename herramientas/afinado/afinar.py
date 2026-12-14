# Afinado LoRA del modelo del teléfono (Qwen3 4B Instruct 2507) para Muniverso.
# Corre gratis en Kaggle (Notebook → Accelerator: GPU T4 x2 → Internet: On) o en Google Colab (T4). Tarda ~1,5 a 2 horas.
# Pegue este archivo en una celda y ejecútela. Al final deja «muniverso-qwen3-4b-Q4_K_M.gguf» en la carpeta de salida y un
# informe con la medición antes/después; ese archivo es el que se descarga y se publica para la app.
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "unsloth"], check=True)
import json, re, random, urllib.request, unicodedata, torch
from unsloth import FastLanguageModel
from unsloth.chat_templates import train_on_responses_only
from datasets import Dataset
from trl import SFTTrainer, SFTConfig

BASE = "https://raw.githubusercontent.com/ecorproy/muniverso-normativa/main/herramientas/afinado/"
def bajar(n): return [json.loads(l) for l in urllib.request.urlopen(BASE + n).read().decode("utf-8").splitlines() if l.strip()]
entreno, prueba = bajar("entreno.jsonl"), bajar("prueba.jsonl")
print(len(entreno), "ejemplos de entrenamiento,", len(prueba), "de prueba")

modelo, tok = FastLanguageModel.from_pretrained("unsloth/Qwen3-4B-Instruct-2507", max_seq_length=3072, load_in_4bit=True)

# --- Medición: la misma regla que aplica la app (Sintesis.verificar), simplificada ---
def st(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
def pal(s): return {w for w in re.findall(r"[a-z0-9ñ]{4,}", st(s))}
def medir(m, n=80):
    FastLanguageModel.for_inference(m); ok = tot = abst_ok = abst = marc_ok = 0
    for e in random.Random(1).sample(prueba, min(n, len(prueba))):
        msgs = e["messages"][:2]; esperado = e["messages"][2]["content"]
        ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt").to("cuda")
        out = tok.decode(m.generate(input_ids=ids, max_new_tokens=220, do_sample=False)[0][ids.shape[1]:], skip_special_tokens=True).strip()
        pasajes = dict(re.findall(r"\[(\d+)\] [^:]*: (.*)", msgs[1]["content"]))
        if e["tipo"] == "no":
            abst += 1; abst_ok += "[0]" in out and len(out) < 140; continue
        oras = [o for o in re.split(r"(?<=[.])\s+", out) if len(o) > 20]
        for o in oras:
            tot += 1; ms = re.findall(r"\[(\d+)\]", o)
            buena = bool(ms) and all(x in pasajes for x in ms)
            marc_ok += buena
            # respaldada: marca válida, números presentes y ≥ 50 % de sus palabras en el pasaje citado
            if buena:
                txt = " ".join(pasajes[x] for x in ms)
                nums = set(re.findall(r"\d+", re.sub(r"\[\d+\]", "", o)))
                ok += nums <= set(re.findall(r"\d+", txt)) and len(pal(o) & pal(txt)) >= 0.5 * max(1, len(pal(o)))
    return {"oraciones": tot, "respaldadas_%": round(100 * ok / max(1, tot), 1), "marca_valida_%": round(100 * marc_ok / max(1, tot), 1),
            "abstencion_correcta_%": round(100 * abst_ok / max(1, abst), 1)}
antes = medir(modelo); print("ANTES", antes)

modelo = FastLanguageModel.get_peft_model(modelo, r=16, lora_alpha=16, lora_dropout=0, bias="none",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"], use_gradient_checkpointing="unsloth", random_state=7)
ds = Dataset.from_list([{"text": tok.apply_chat_template(e["messages"], tokenize=False)} for e in entreno])
entrenador = SFTTrainer(model=modelo, tokenizer=tok, train_dataset=ds, args=SFTConfig(dataset_text_field="text", max_seq_length=3072,
    per_device_train_batch_size=2, gradient_accumulation_steps=8, num_train_epochs=1, learning_rate=1e-4, lr_scheduler_type="cosine",
    warmup_ratio=0.05, logging_steps=20, optim="adamw_8bit", seed=7, output_dir="salida", report_to="none", bf16=torch.cuda.is_bf16_supported(), fp16=not torch.cuda.is_bf16_supported()))
entrenador = train_on_responses_only(entrenador, instruction_part="<|im_start|>user\n", response_part="<|im_start|>assistant\n")
entrenador.train()

despues = medir(modelo); print("DESPUÉS", despues)
json.dump({"antes": antes, "despues": despues}, open("informe_afinado.json", "w"), indent=1)
modelo.save_pretrained_gguf("muniverso-qwen3-4b", tok, quantization_method="q4_k_m")
print("Listo: descargue el .gguf de la carpeta muniverso-qwen3-4b y el informe_afinado.json")
