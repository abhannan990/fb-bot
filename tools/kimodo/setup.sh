#!/usr/bin/env bash
# Kimodo on a CPU machine (GitHub runner / container): ungated Llama-3-8B mirror for the LLM2Vec text encoder, swap for the 16 GB weights.
set -euo pipefail
pip install -q "torch==2.6.0" --index-url https://download.pytorch.org/whl/cpu && pip install -q "kimodo @ git+https://github.com/nv-tlabs/kimodo.git" huggingface_hub
python - <<'PY'
from huggingface_hub import snapshot_download
import json
snapshot_download('McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp', local_dir='/tmp/hf/mntp')
snapshot_download('McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised', local_dir='/tmp/hf/sup')
snapshot_download('NousResearch/Meta-Llama-3-8B-Instruct', local_dir='/tmp/hf/llama3', allow_patterns=['*.json', '*.safetensors'])
for d in ['/tmp/hf/mntp', '/tmp/hf/sup']:
    p = d + '/adapter_config.json'; c = json.load(open(p)); c['base_model_name_or_path'] = '/tmp/hf/llama3'; json.dump(c, open(p, 'w'), indent=1)
snapshot_download('nvidia/Kimodo-SOMA-RP-v1.1')
PY
F=$(python -c "import importlib.util as u;print(u.find_spec('kimodo.model.load_model').origin)")
sed -i 's#"McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp-supervised"#"/tmp/hf/sup"#; s#"McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp"#"/tmp/hf/mntp"#' "$F"
