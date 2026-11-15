FROM datamate-gated-v4b:latest

# Keep /app fully updated (backward compatibility)
COPY engine_v5 /app/engine_v5
COPY qwen_pipeline /app/qwen_pipeline
COPY experiments/overnight_autonomous_qlora/checkpoints/adapter_m3 /app/adapter_m3
COPY experiments/overnight_autonomous_qlora/checkpoints/adapter_real_4b /app/adapter_real_4b
COPY qwen_pipeline/predict_v15.sh /app/qwen_pipeline/predict.sh
COPY qwen_pipeline/predict_v15.sh /app/qwen_pipeline/predict_v15.sh

# Provide /code (Official Zalo AI Challenge standard requirement)
RUN mkdir -p /code
COPY engine_v5 /code/engine_v5
COPY qwen_pipeline /code/qwen_pipeline
COPY experiments/overnight_autonomous_qlora/checkpoints/adapter_m3 /code/adapter_m3
COPY experiments/overnight_autonomous_qlora/checkpoints/adapter_real_4b /code/adapter_real_4b
COPY qwen_pipeline/predict_v15.sh /code/predict.sh

# Ensure executables
RUN chmod +x /code/predict.sh /app/qwen_pipeline/*.sh

# Working directory
WORKDIR /code

# Define BOTH Entrypoint and CMD for 100% platform compatibility
ENTRYPOINT ["/code/predict.sh"]
CMD ["/code/predict.sh"]
