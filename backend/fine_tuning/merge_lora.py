import os
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


BACKEND_DIR = Path(__file__).resolve().parents[1]
MODEL_ID = os.environ.get("BASE_MODEL_ID", "Qwen/Qwen2.5-Coder-1.5B")
ADAPTER_DIR = Path(os.environ.get(
    "LORA_OUTPUT_DIR",
    BACKEND_DIR / "models" / "qwen-code-review-lora",
))
MERGED_DIR = Path(os.environ.get(
    "MERGED_MODEL_DIR",
    BACKEND_DIR / "models" / "qwen-code-review-merged",
))


def main() -> None:
    base_model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16,
        low_cpu_mem_usage=True,
        device_map="cpu",
    )
    model = PeftModel.from_pretrained(base_model, str(ADAPTER_DIR))
    model = model.merge_and_unload()
    model.save_pretrained(str(MERGED_DIR), safe_serialization=True)
    AutoTokenizer.from_pretrained(MODEL_ID).save_pretrained(str(MERGED_DIR))
    print(f"Saved merged model to {MERGED_DIR}")


if __name__ == "__main__":
    main()