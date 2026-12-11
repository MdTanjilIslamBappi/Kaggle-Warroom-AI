import json
import os
import time
import traceback

RESULT = "/kaggle/working/result.json"

# Replaced locally by the MCP server before submission.
REQUEST = __BURAQBEE_REQUEST__


def write_result(data):
    with open(RESULT, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2,
        )


try:
    import torch
    from transformers import (
        AutoTokenizer,
        AutoModelForCausalLM,
    )

    candidates = []

    for root, dirs, files in os.walk("/kaggle/input"):
        if "config.json" in files:
            candidates.append(root)

    if not candidates:
        raise RuntimeError(
            "No attached Transformers model "
            "was found under /kaggle/input."
        )

    candidates.sort(
        key=lambda path: (
            "deepseek" not in path.lower(),
            "qwen" not in path.lower(),
            len(path),
        )
    )

    model_path = candidates[0]

    prompt = str(REQUEST["prompt"])

    max_tokens = int(
        REQUEST.get("max_tokens", 1024)
    )
    max_tokens = max(
        32,
        min(max_tokens, 4096),
    )

    temperature = float(
        REQUEST.get("temperature", 0.6)
    )
    temperature = max(
        0.5,
        min(temperature, 0.7),
    )

    started = time.time()

    tokenizer = AutoTokenizer.from_pretrained(
        model_path,
        trust_remote_code=True,
        local_files_only=True,
    )

    model = AutoModelForCausalLM.from_pretrained(
        model_path,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True,
        low_cpu_mem_usage=True,
    )

    messages = [
        {
            "role": "user",
            "content": prompt,
        }
    ]

    if hasattr(tokenizer, "apply_chat_template"):
        text = tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    else:
        text = prompt

    inputs = tokenizer(
        text,
        return_tensors="pt",
    )

    # Accelerate/device_map hooks handle model dispatch.
    # Input goes to the device of the first model parameter.
    input_device = next(
        model.parameters()
    ).device

    inputs = {
        key: value.to(input_device)
        for key, value in inputs.items()
    }

    input_tokens = int(
        inputs["input_ids"].shape[-1]
    )

    with torch.inference_mode():
        generated = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=temperature,
            top_p=0.95,
            pad_token_id=tokenizer.eos_token_id,
        )

    new_tokens = generated[0][input_tokens:]

    answer = tokenizer.decode(
        new_tokens,
        skip_special_tokens=True,
    ).strip()

    elapsed = time.time() - started

    gpus = []

    if torch.cuda.is_available():
        for index in range(
            torch.cuda.device_count()
        ):
            props = (
                torch.cuda.get_device_properties(
                    index
                )
            )

            gpus.append(
                {
                    "index": index,
                    "name": (
                        torch.cuda.get_device_name(
                            index
                        )
                    ),
                    "memory_gib": round(
                        props.total_memory
                        / (1024 ** 3),
                        2,
                    ),
                }
            )

    write_result(
        {
            "status": "success",
            "backend": "kaggle",
            "model": (
                "DeepSeek-R1-Distill-Qwen-7B"
            ),
            "model_path": model_path,
            "answer": answer,
            "input_tokens": input_tokens,
            "output_tokens": int(
                len(new_tokens)
            ),
            "latency_seconds": round(
                elapsed,
                3,
            ),
            "temperature": temperature,
            "gpu_count": len(gpus),
            "gpus": gpus,
        }
    )

except Exception as exc:
    write_result(
        {
            "status": "error",
            "error_class": (
                type(exc).__name__
            ),
            "error": str(exc),
            "traceback": (
                traceback.format_exc()[-8000:]
            ),
        }
    )
