# Testing Methodology

How we test so you can reproduce it exactly.

## 🎯 What We Measure

| Metric | Definition | Why it matters |
|---|---|---|
| **Prefill** (prompt eval) | tok/s reading the prompt | Long sessions = big prompts = prefill dominates |
| **Decode** (generation) | tok/s generating tokens | Perceived "typing speed" |
| **TTFT** | Time to first token (s) | First response latency |
| **Load time** | Model load → healthy (s) | Cold-start experience |
| **Tool-call** | PASS/FAIL on function calling | Agentic usability |
| **Coding smoke** | 4-task suite (codegen/bugfix/multiturn/tool) | Real-world quality |
| **Memory** | Peak RAM/VRAM (MB) | Fits in budget? |

## 🛠️ Test Harness

### Server launch (standard args)

```bash
llama-server \
  -m <model.gguf> \
  --host 127.0.0.1 --port 8082 \
  --alias bench-model \
  -c 65536 -np 1 \
  -t 6 -tb 6 \          # 6 physical threads (12 always slower!)
  -ub 1024 -b 2048 \
  -ngl 999 \            # GPU-max for small models; -ngl 0 for big MoE
  -fa on \
  --load-mode mmap \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --jinja
```

### Benchmark prompts

```python
# Prefill test (~1000 tokens)
PROMPT = "Reference notes:\n" + <repeated paragraph> * 8

# Decode test
POST /completion {"prompt": PROMPT, "n_predict": 256, "temperature": 0.0, "top_k": 1}

# Tool-call test (Mandatory Zero-Hint Multi-Tool Gate)
# Single-tool "Use tool" prompts give false positives (e.g. Ling-mini-2.0 passed 1-tool get_weather
# but hallucinated file listings in Unsloth Studio with toolCallCount=0).
# Models MUST pass 3/3 with multiple tools (terminal, python, edit_file), tool_choice="auto",
# plain system prompt ("You are a helpful coding assistant."), and NO hint to use a tool:
#   1. "List files in D:\\AI\\Unsloth\\02" -> must call terminal
#   2. "Read D:\\AI\\Unsloth\\02\\LOCAL-LLM-BRIEF.md first 5 lines" -> must call terminal
#   3. "Check python version on this PC" -> must call terminal

# Coding smoke (4 tasks)
# 1. codegen: write count_vowels() + auto-assert
# 2. bugfix: fix empty-list average()
# 3. multi-turn: greet + strip follow-up
# 4. tool-call: read_file()
```

### Metrics extraction

From `/completion` response `timings`:
```python
prefill_tps = prompt_n / (prompt_ms / 1000)
decode_tps  = predicted_n / (predicted_ms / 1000)
```

## 📋 Test Procedure

1. **Idle check** — no other llama-server running, RAM free > 4 GB
2. **Port** — use `:8082` (never `:8080` — that's production)
3. **Cooldown** — 60s between configs (thermal)
4. **Warmup** — 1 dummy request before timing
5. **Run** — prefill A (1000 tok), prefill B (different text), decode 256, tool-call, coding smoke
6. **Log** — save JSON with full args + timings
7. **Restore** — stop bench server, reload production model

## ⚠️ Gotchas (Learned the Hard Way)

| Gotcha | Symptom | Fix |
|---|---|---|
| **Thinking trap** | Empty content, `finish=length` | `max_tokens` >> `reasoning_budget` |
| **12 threads** | Slower than 6 | Use `-t 6 -tb 6` (physical cores) |
| **Partial GPU** | Decode drops 30%+ | Use full `-ngl 999` or `-ngl 0` |
| **Two models resident** | Everything thrashes | One model at a time |
| **KV f16/q8** | No gain, more RAM | Stick with `q4_0` |
| **Big MoE + GPU** | OOM / mmap starvation | CPU mmap for >8 GB files |
| **ctxCheckpoints** | No measurable gain | Skip it |
| **`--swa-full` + q4 KV** | Fails: "requires flash_attn" | Keep `-fa on` |
| **Spec-decode on dense** | `draft-mtp` unsupported | Only for MoE with MTP weights |

## 🔬 Config Variations We Test

For each model, we sweep:

| Parameter | Values tested |
|---|---|
| Backend | avx2 (CPU) / vulkan (GPU) |
| GPU offload | 0 / 25% / 50% / 75% / 999 (max) |
| Threads | 6 / 12 |
| Context | 8192 / 16384 / 32768 / 65536 |
| KV cache | q4_0 / f16 / q8_0 |
| ubatch | 512 / 1024 |
| Reasoning | off / low (256 budget) / low (1024) |
| Spec-decode | off / draft-mtp (if supported) |

## 📊 Scoring

- **Speed rank** = decode tok/s (primary) + prefill tok/s (secondary)
- **Tool rank** = PASS rate on function-calling tasks
- **Quality rank** = coding smoke pass rate (5 tasks)
- **Verdict** = "winner" only if top-2 in speed AND all tools PASS

## 🧪 Reproduce

```bash
git clone https://github.com/<you>/local-llm-benchmarks
cd local-llm-benchmarks
python scripts/bench.py --model /path/to/model.gguf --port 8082
```

Results auto-save to `results/<timestamp>.json`. PR your hardware + numbers!
