FROM pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime

ENV DEBIAN_FRONTEND=noninteractive \
    HF_HOME=/models/hf \
    TRANSFORMERS_OFFLINE=1 \
    HF_HUB_OFFLINE=1 \
    TOKENIZERS_PARALLELISM=false \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir \
    "transformers==5.22.1" "peft==0.21.2" "trl==1.17.1" \
    "datasets==5.1.0" "bitsandbytes==0.48.2" "accelerate>=1.4"

COPY engine_v5 /app/engine_v5
COPY qwen_pipeline /app/qwen_pipeline
COPY models/Qwen3.5-4B /models/Qwen3.5-4B

RUN mkdir -p /result/logs && chmod +x /app/qwen_pipeline/predict.sh

ENTRYPOINT ["/app/qwen_pipeline/predict.sh"]
