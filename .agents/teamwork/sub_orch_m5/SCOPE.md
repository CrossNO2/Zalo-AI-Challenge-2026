# Scope: Milestone 5 — Docker Packaging, Offline Validation & Portal Submission

## Mission
Package the hybrid Text-to-SQL pipeline into a production-grade Docker container, validate offline execution, and generate final submission assets:
1. **Dockerfile Configuration (Fix Startup Error)**:
   - Configure BOTH `ENTRYPOINT ["/code/predict.sh"]` and `CMD ["/code/predict.sh"]` in Dockerfile (guarantees `/code/predict.sh` is found regardless of runner invocation).
   - Ensure permissions `chmod +x /code/predict.sh`.
2. **Offline Runtime & BTC FAQ Compliance**:
   - Container executes under `--network none` and mounts data `/data:ro`.
   - Result written to `/result/submission.jsonl` (line-delimited JSON, 1,000 lines).
   - Engine-First priority: maintain `ALLOW_QWEN_ACCEPT=0` (verified in Gate 3 & Gate 4 to guarantee 100% zero-regression).
   - Engine-First log format: for engine-answered questions, `code` and `output` fields MUST be empty strings `""` per BTC FAQ.
   - For Qwen fallback questions, `code` contains generated SQL and `output` contains execution result.
3. **Weight Architecture**:
   - Nạp base model 4-bit kèm `adapter_m3` tách rời qua PEFT lúc chạy (không merge LoRA trực tiếp vào base 4-bit).
4. **Final Deliverables Export**:
   - Build and export complete container tar: `datamate_gated_v15.tar` and compute MD5 checksum.
   - Generate official submission JSONL: `SUBMIT_v15_full.jsonl` (1,000 lines, exact schema) ready for portal submission.
   - Author `SUBMISSION_README.md` with MD5 checksums, test instructions, and Google Drive upload guidance.

## Authoritative Inputs
- `D:\Github\Zalo AI Challenge\.agents\teamwork\ORIGINAL_REQUEST.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\orchestrator_1\PROJECT.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\sub_orch_m4\handoff.md`
- `D:\Github\Zalo AI Challenge\.agents\teamwork\explorer_survey_3\handoff.md`
- `Dockerfile.v14`
- `qwen_pipeline/predict_hybrid.py`
- Adapter checkpoint: `experiments/overnight_autonomous_qlora/checkpoints/adapter_m3/`

## Gate Criteria (Gate 5)
- [ ] Dockerfile contains both ENTRYPOINT and CMD pointing to `/code/predict.sh`.
- [ ] Offline execution verified with `--network none` and `/data:ro`.
- [ ] Submission output matches 1,000 line schema without think tags.
- [ ] Engine answers logged with empty `code` and `output` fields per BTC FAQ.
- [ ] `datamate_gated_v15.tar` exported with MD5 checksum.
- [ ] `SUBMIT_v15_full.jsonl` generated and verified.
- [ ] Reviewers & Challengers APPROVE; Forensic Auditor reports CLEAN.
