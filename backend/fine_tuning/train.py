import os
from pathlib import Path

import torch
from datasets import DatasetDict, load_from_disk
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

from review_format import format_review_output


BACKEND_DIR = Path(__file__).resolve().parents[1]
MODEL_ID = os.environ.get("BASE_MODEL_ID", "Qwen/Qwen2.5-Coder-1.5B")
DATASET_PATH = Path(os.environ.get(
    "FINETUNE_DATASET_PATH",
    BACKEND_DIR / "fine_tuning" / "data" / "instruction_dataset",
))
OUTPUT_DIR = Path(os.environ.get(
    "LORA_OUTPUT_DIR",
    BACKEND_DIR / "models" / "qwen-code-review-lora",
))


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Prepared dataset not found at {DATASET_PATH}. "
            "Set FINETUNE_DATASET_PATH to a saved Hugging Face dataset directory."
        )

    dataset = load_from_disk(str(DATASET_PATH))
    if isinstance(dataset, DatasetDict):
        dataset = dataset["train"] if "train" in dataset else next(iter(dataset.values()))
    required_columns = {"input", "output"}
    if not required_columns.issubset(dataset.column_names):
        raise ValueError("Training data must contain 'input' and 'output' columns.")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    def format_examples(example):
        inputs = example["input"]
        outputs = example["output"]
        if isinstance(inputs, list):
            return [
                f"{item}\n\n{format_review_output(target)}{tokenizer.eos_token}"
                for item, target in zip(inputs, outputs)
            ]
        return f"{inputs}\n\n{format_review_output(outputs)}{tokenizer.eos_token}"

    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=quantization,
        device_map="auto",
        torch_dtype=torch.float16,
    )
    model.gradient_checkpointing_enable()
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(
        model,
        LoraConfig(
            r=16,
            lora_alpha=32,
            target_modules=["q_proj", "v_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
        ),
    )
    model.print_trainable_parameters()

    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        processing_class=tokenizer,
        args=SFTConfig(
            output_dir=str(OUTPUT_DIR),
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            learning_rate=2e-4,
            num_train_epochs=float(os.environ.get("TRAIN_EPOCHS", "1")),
            fp16=False,
            bf16=False,
            logging_steps=10,
            save_strategy="epoch",
            optim="paged_adamw_8bit",
            gradient_checkpointing=True,
            report_to="none",
            max_length=512,
        ),
        formatting_func=format_examples,
    )
    trainer.train()
    trainer.save_model(str(OUTPUT_DIR))
    tokenizer.save_pretrained(str(OUTPUT_DIR))
    print(f"Saved LoRA adapter to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()