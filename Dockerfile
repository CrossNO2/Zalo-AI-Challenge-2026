FROM pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime

ENTRYPOINT []

ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1 \
    PIP_NO_CACHE_DIR=1 \
    NCCL_P2P_DISABLE=1 \
    PYTHONUNBUFFERED=1 \
    TOKENIZERS_PARALLELISM=false \
    HF_HOME=/tmp/hf_cache \
    DM_REPORT_DIR=/tmp/dm_reports

WORKDIR /code

# 1. Python dependencies (cached layer)
COPY requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir -r /code/requirements.txt

# 2. Base model & LoRA adapter weights (separate cached layers)
COPY models/Qwen3.5-4B /code/models/Qwen3.5-4B
COPY experiments/overnight_autonomous_qlora/checkpoints/adapter_real_4b /code/models/adapter_real_4b

# 3. Training provenance & official train data
COPY train/train /code/training_code/data/official_train
COPY training_code /code/training_code

# 4. Runtime engine, pipeline & documentation
COPY engine_v5 /code/engine_v5
COPY qwen_pipeline /code/qwen_pipeline
COPY qwen_pipeline/predict_v15.sh /code/predict.sh
COPY README.md /code/README.md

RUN chmod +x /code/predict.sh /code/qwen_pipeline/*.sh /code/training_code/train.sh

CMD ["bash", "/code/predict.sh"]
