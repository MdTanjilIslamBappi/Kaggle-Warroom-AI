import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL = "Qwen/Qwen3-14B-AWQ"

print(f"Loading tokenizer: {MODEL}", flush=True)
tokenizer = AutoTokenizer.from_pretrained(MODEL)

print("Loading model...", flush=True)
model = AutoModelForCausalLM.from_pretrained(
    MODEL,
    device_map="auto",
    torch_dtype="auto",
)

print("MODEL LOAD: SUCCESS", flush=True)
print(f"Model class: {type(model).__name__}", flush=True)
print(f"Device map: {model.hf_device_map}", flush=True)

for i in range(torch.cuda.device_count()):
    allocated = torch.cuda.memory_allocated(i) / (1024 ** 3)
    reserved = torch.cuda.memory_reserved(i) / (1024 ** 3)
    print(
        f"GPU {i}: allocated={allocated:.2f} GiB, "
        f"reserved={reserved:.2f} GiB",
        flush=True,
    )
