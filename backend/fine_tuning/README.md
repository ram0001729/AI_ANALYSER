# Qwen Code Review Fine-Tuning

This folder adds the Qwen2.5-Coder-1.5B QLoRA workflow to AI_ANALYSER. The backend remains provider-agnostic; the tuned model is served separately through an OpenAI-compatible endpoint, so production API installs do not need PyTorch or a GPU.

## Prepare and train

Install a PyTorch build suitable for your CUDA/CPU environment, then install the remaining training dependencies:

```bash
pip install -r backend/fine_tuning/requirements.txt
```

The prepared Hugging Face dataset must be saved to disk with `input` and `output` columns. The original workspace dataset is about 1.5 GB, so model/data artifacts are intentionally not checked into this repository. Point the script at that dataset directory:

```bash
set FINETUNE_DATASET_PATH=C:\path\to\instruction_dataset
python backend/fine_tuning/train.py
```

PowerShell equivalent:

```powershell
$env:FINETUNE_DATASET_PATH = 'C:\path\to\instruction_dataset'
python backend/fine_tuning/train.py
```

The trainer converts notebook-style `Summary`, `Category`, `Severity`, and `Suggestion` targets into the backend's `AgentResult` JSON shape. The adapter is saved under `backend/models/qwen-code-review-lora` by default. Override `BASE_MODEL_ID`, `LORA_OUTPUT_DIR`, or `TRAIN_EPOCHS` as needed.

## Serve the tuned model

After training, merge the adapter with the base model:

```bash
python backend/fine_tuning/merge_lora.py
```

Install vLLM in a GPU-capable serving environment and expose the merged model on port 8001:

```bash
vllm serve backend/models/qwen-code-review-merged --served-model-name qwen-code-review --host 0.0.0.0 --port 8001
```

Configure the backend's `.env`:

```env
LLM_MODEL=openai/qwen-code-review
OPENAI_API_BASE=http://host.docker.internal:8001/v1
OPENAI_API_KEY=local
```

When running the API outside Docker, use the serving host's reachable address instead of `host.docker.internal` (the gateway defaults to `http://127.0.0.1:8001/v1`). Qwen is the default when `LLM_MODEL` is unset; set `LLM_MODEL` to a Gemini model to switch back. Review agents, repository analysis, and chat use the configured model.