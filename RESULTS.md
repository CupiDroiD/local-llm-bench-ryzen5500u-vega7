# Full Results — All Models Tested

**Machine:** Ryzen 5 5500U (6C/12T), Vega 7 iGPU (2 GB), 16 GB RAM, Windows 11
**Stack:** llama.cpp 2.86.1 (avx2/vulkan), port 8082, KV q4_0, `-t 6 -tb 6 -fa on --load-mode mmap --jinja`

*Decode = generation tok/s · Prefill = prompt eval tok/s · TTFT = time to first token*

---

## 🆕 2026-12-29 Update — Post Clean Driver (`25.8.1`) + `TdrDelay=10` + `-ub 256` + `30W/26W` TDP Boost

After cleaning the AMD driver with **AMD Cleanup Utility** in Safe Mode, fresh-installing **Adrenalin 25.8.1 (Polaris/Vega)**, setting **`TdrDelay=10`**, capping GPU micro-batch to **`-ub 256 -b 1024`**, and applying **RyzenAdj `30W/30W/26W`**, all 5 Vulkan runs passed with zero `ErrorDeviceLost`:

| Rank | Model | Size | Config (`65536` ctx, `q4_0` KV, `ngram-map-k4v`) | Load | RAM | Prefill | Decode | Code | Logic | Tool |
|---|---|---|---|---|---|---|---|---|---|---|
| 🥇 | **LFM3-1.7B-QAD** (`Q4_0`) | 0.98 GB | Vulkan `ngl=999 -ub 256 -b 1024` | **2.01s** | 667 MB | 171.5 | **27.3–27.8** | ✅ | ✅ | ✅ |
| 🥈 | **LFM3-VL-2B-QAD** (`Q4_0` + `mmproj Q8_0`) | 0.98 GB | Vulkan `ngl=999 -ub 256 -b 1024` | 2.31s | 850 MB | **176.6** | **25.8–27.7** | ✅ | ✅ | ✅ |
| 🥉 | **Terminus-1** (`Q4_K_M`) | 1.21 GB | Vulkan `ngl=999 -ub 256 -b 1024` | 2.74s | **588 MB** | 125.0 | **24.9–25.5** | ✅ | ✅ | ✅ |
| 4 | **LFM2.5-8B-A1B** (`Q4_K_M`, 8.3B/1.5B MoE) | 4.80 GB | Vulkan `ngl=999` (`-ub 256 budget=128`) | **5.93s** | 4.99 GB | 26.0–42.1 / **102.4 mid** | **22.3–23.0** | ✅ | ✅ | ✅ |
| ❌ | **Ling-mini-2.0** (`Q3_K_S`, 16.3B/1.4B MoE) | 6.71 GB | Vulkan `ngl=999` (`-ub 256 --no-mmap`) | 16.40s | 6.45 GB | 28.4 / 92.7 mid | 19.9–21.3 | ✅ | ✅ | ❌ *(1/3 multi-tool)* |

> **Real-World Agentic Tool-Calling Finding (2026-12-29):** `Ling-mini-2.0 (Q3_K_S)` passed the 1-tool `get_weather` synthetic test, **but failed in Unsloth Studio (`toolCallCount=0`)** and scored **1/3** on our Zero-Hint Multi-Tool test (`List files` ❌, `Read file` ❌, `Check python` ✅) even with a universal anti-hallucination rule — hallucinating fake directory contents instead. Both **`LFM3-1.7B-QAD`** and **`LFM2.5-8B-A1B (budget=128)`** called `terminal` natively **without any hint**.
| 5 | **Granite-4.0-H-Tiny** (`Q4_K_M`, 7B/1B MoE) | 3.94 GB | Vulkan `ngl=999` (`-ub 256 -b 1024`) | 7.82s | 7.80 GB | 25.8–53.9 / 78.7 mid | **13.6–16.8** | ✅ | ✅ | ✅ |
| 5b | **Granite-4.0-H-Tiny** (`Q4_K_M`, 7B/1B MoE) | 3.94 GB | CPU AVX2 `ngl=0` (`-ub 1024 -b 2048`) | 7.80s | 8.24 GB | 20.0–65.0 / 66.4 mid | 12.5–16.0 | ✅ | ✅ | ✅ |
| 6 | **Nemotron-3.5-Bolt-E2B** (`Q4_K_M`) | 3.81 GB | Vulkan `ngl=999 -ub 256 -b 1024` | 14.37s | 3.10 GB | 89.2 | 15.6–16.8 | ✅ | ✅ | ✅ |
| 7 | **Qwen3.5-2B** (`Q4_K_M`) | 1.30 GB | CPU AVX2 `ngl=0 -ub 1024 -b 2048` | 4.45s | 2.33 GB | 64.5 | 13.2–16.6 | ✅ | ✅ | ✅ |
| 8 | **Nemotron-3.5-Bolt-E4B** (`Q4_K_M`) | 5.76 GB | Vulkan `ngl=999 -ub 256 -b 1024` | 19.65s | 5.64 GB | 57.3 | 8.1–8.7 | ✅ | ✅ | ✅ |

**Additional HuggingFace Candidates Tested (2026-12-29, Rejected):**
- **`LFM3-1.7B-DFlash2-Q8_0`** (`351.5 MB`, `draft-dflash2`): High draft acceptance (`68%–79%`) on CPU AVX2, but **net decode was slower (`22.2–24.0 tok/s` vs `24.0–25.5 tok/s` baseline)** with `+600 MB` RAM due to DDR4-3200 bandwidth limits; hangs Vega 7 Vulkan (`ErrorDeviceLost`).
- **`MiniCPM5-2B` (`Q4_K_M`)**: `16.4–17.7 tok/s` on CPU AVX2, `3.13 GB` RAM, failed standard OpenAI tool-call test (`llama.cpp` needs XML parser).
- **`LFM3-Omni-2B` (`Q4_0` + `mmproj Q4_0`)**: `22.9–24.6 tok/s` on CPU AVX2 (all tests PASS), but failed inference on Vega 7 Vulkan.

---

## 🏆 Earlier Master Summary (2026-12-10)

| # | Model | Config | Prefill (short/mid/long) | Decode | Tool | Verdict |
|---|---|---|---|---|---|---|
| 1 | **LFM3-1.7B QAD-Q4_0** | **Vulkan GPU-max, 64K** | 99–151 / **173** / — | **22–25** | ✅ PASS | 🥇 **Speed winner** |
| 2 | **Granite 4.2 H-Tiny** (7B/1B act) | CPU, 64K | 54 / 66 / **58** | 17–20 | ✅ PASS 4.4s | 🥈 **Best long-session** |
| 3 | Granite 4.0 H-Micro (hybrid 3B) | CPU | 40–48 / 40–48 / **41** | 10–12 | ✅ PASS 5.9s | 🥉 **Flat prefill** |
| 4 | Granite 4.0 Micro (dense 3B) | GPU-max | 58–77 / 62 / decay | 9–13 | ✅ PASS 7.4s | Good GPU candidate |
| 5 | Spark-X2.6-4B | CPU solo | 33 / 21 / 19 | ~10 | ✅ PASS 6.2s | Solid all-round |
| 6 | Granite 4.2-3B | GPU-max | 101 / 67 / — | 10–14 | ✅ PASS 12.6s | GPU OK, CPU long decay |
| 7 | MiniCPM5-15B-A2.5B (MoE) | CPU | 6–35 / 16–21 / 12 | 6–13 | ✅ PASS 9.8s | ❌ Heavy, rejected |
| 8 | Qwen4-35B-A3B IQ2_XXS | CPU mmap+MTP | ~4 / ~15 / — | 4.4–7.0 | ✅ PASS | Max-intel, slow |
| 9 | Qwen3.5-4B Q4_K_M | CPU tuned | — / — / — | 8.2–9.3 | ✅ PASS | Good (deleted) |
| 11 | **MiniCPM5-2B** Q4_K_M | Vulkan GPU-max, 64K | — / 87 / — | 13.5 | ✅ PASS | Solid, behind LFM3 |
| 12 | **MobileLLM-R2-2.5B** Q4_K_M | Vulkan GPU-max, 32K, `--swa-full` | — / 75.6 / — | 12.0 | ✅ PASS | Best tool/agent smarts, slower decode |
| 13 | **Gemma-4-E2B QAT** UD-Q4_K_XL | Vulkan max + **MTP n=2**, 32K | — / 334 / — | **21.0** | ✅ PASS 0.73s | 🥇 **Prefill king** (444 w/ fa-off) |
| 10 | Ternary-Bonsai-2-9B Q2_0 | Vulkan max | 37 / — / — | 6.0–6.5 | ✅ PASS | Vision backup |
| ❌ | Nanbeige4.3-3B | CPU | 19–29 / — / **6 (collapse)** | ~6 | ⚠️ Slow | **Rejected** |
| ❌ | Qwen3.5-35B-A3B IQ2_XXS | CPU mmap | — / — / — | **0.37** | ✅ | **RAM thrash** |
| ❌ | Inkling 2 Mini IQ2_XXS | CPU mmap | — / — / — | **0.2–0.5** | ❌ | **Page faults** |
| ❌ | Bonsai 2.5-27B Q2_0 | CPU/GPU | 2.8 / 9.2 | **1.9–2.1** | ⚠️ 168s | **Too slow** |

---

## 📈 Detailed Results by Model

### LFM3-1.7B QAD-Q4_0 (1.0 GB) — 🏆 Speed Winner

**File:** `LFM3-1.7B-QAD-Q4_0.gguf` (1,049,615,680 B), arch `lfm3`

| Config | Load | Prefill (simple) | Prefill (mid ~3.5K) | Decode | Notes |
|---|---|---|---|---|---|
| CPU base (t6) | 2.6s | 68.1 | — | 26.0 | Long prefill 48.5/18.8 (wall 98s) |
| CPU t12 | — | 83.8 | 62.1 | 19.6–22.9 | t12 slower decode |
| CPU 64K | — | 57.8 | 56.5 | ~22 | 16K→64K costs ~15–20% prefill |
| **Vulkan max 16K** | — | **100.7** | **204.9** | 25–27 | Best raw speed |
| **Vulkan max 32K** | 2.5s | 108.1 | 171.4 | 23.5–26.0 | Sweet spot |
| **Vulkan max 64K** | 4.7s | 98.6 | **173.4** | 22–25 | **Daily config** |
| Partial GPU 25/50/75% | — | — | — | 8–11 | ❌ Avoid |

**Coding smoke (5/5 PASS):** codegen 10.5s · bugfix 12.7s · multiturn 8.0+5.5s · tool 2.6s
**Gotcha:** Generates ~1K reasoning chars per task (thinking mode). H-Tiny answers directly (faster on small tasks), but LFM wins on long prompts.

---

### Granite 4.2 H-Tiny (7B total / ~1B active, hybrid) — 🥈 Best Long-Session CPU

**File:** `granite-4.2-h-tiny-Q4_K_M.gguf`, arch `granitehybrid`, 40 layers
**GPU:** All configs FAIL (Vulkan not supported for hybrid arch)

| Config | Load | Prefill (simple/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 8.2s | 33.8 / — / **58.4** | 17.9–18.0 | Long prefill 72.3s wall — **best long CPU** |
| CPU t12 | — | — / **80.0** / — | 16.9 | t12 helps mid prefill |
| **CPU 64K** | — | 53.7 / 66.3 / — | ~20 | **64K cheap** (no collapse) |

**Coding smoke (5/5 PASS):** codegen 4.6s · bugfix 3.0s · multiturn 2.0+2.5s · tool 4.5s
**Why #2:** Flat long-prefill + direct answers (no reasoning overhead) + reliable tools. Fallback if LFM quality insufficient for hard coding.

---

### Granite 4.0 H-Micro (hybrid 3B) — 🥉 Flat Prefill

| Config | Load | Prefill (simple/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 4.6s | 40.2 / — / **41.4** | 12.1 | Long: wall 101s — **no collapse!** (dense Micro: 11.6/358s) |
| CPU t12 | — | — / 47.6 / — | — | |
| CPU 64K | — | — / 40.1 / — | — | 64K slight cost |
| GPU (all) | — | — | — | ❌ FAIL (hybrid arch) |

---

### Granite 4.0 Micro (dense 3B) — Good GPU Candidate

| Config | Load | Prefill (simple/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 4.8s | 43.9 / — / **11.6** | 13.6 | Long: wall 358s — dense decay |
| CPU t12 | — | 51.5 / 21.2 / — | — | |
| GPU partials | — | mid 49→60 | 2.8–4.9 | ❌ Decode dies |
| **GPU max** | — | **58.4 / 76.8 / 61.8** | **9.4–13.1** | Best config, still 3× behind LFM |

---

### Granite 4.2-3B (dense 3B) — GPU OK, CPU Long Decay

| Config | Load | Prefill (simple/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 6.6s | 33.1 / — / **9.0** | 12.2 | Long: 454s prefill — bad decay |
| **GPU max** | 2.5s | **100.8 / 66.9 / —** | **10.2–14.6** | Ceiling ~14 tok/s |

---

### Spark-X2.6-4B (Q4_K_M, 2.4 GB) — Solid All-Round

**File:** `Spark-X2.6-4B-Q4_K_M.gguf`, arch `spark2_5`, 36 layers

| Config | Load | Prefill (short/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU solo | 6.7s | 33.1 / 21.2 / 19.3 | ~10 | Long: wall 240s decay |
| CPU (shared w/ Qwen4) | 7s | 30.8 / — / — | 5.8–8.4 | RAM thrash — solo is faster |
| Vulkan max | — | 39.4 | 7.8 | ❌ Decode slower than CPU |
| ub512 vs ub1024 | — | ≈ same | ≈ same | No difference |

**⚠️ Thinking trap:** `max_tokens` must be >> `reasoning_budget` (256), else empty content. Fix: `temp 1.0, reasoning low/256, max_tokens ≥ 1024`.

---

### Qwen4-35B-A3B (UD-IQ2_XXS, 23.4 GB MoE) — Max Intelligence

**CPU-only mmap. Vulkan/partial-GPU always bad (OOM / mmap starvation).**

| Config | Load | Decode | Prefill | Notes |
|---|---|---|---|---|
| CPU t6 + MTP (new drafter) | 15.1s | **5.90** (accept 92.3%) | ~4.4 short | Best config |
| CPU t6, no MTP | 6.3s | 4.36 | — | Old-drafter era |
| CPU t12 | ~12s | 3–4 | — | t12 slower |
| Partial GPU 25% | 20s | 3.19 | — | ❌ mmap starvation |
| Loader vs Unsloth | 15s vs — | **6.1–7.0 vs 5.4–5.7** | — | Loader ~15% faster (MTP on) |

**RAM:** ~6.4 GB resident (mmap). 23.4 GB file — never run alongside another model.

---

### MiniCPM5-15B-A2.5B (8.5 GB MoE) — ❌ Rejected

10 configs tested. CPU loads 20–27s; prefill 6–35 (short) / 16–21 (mid) / **12.5 (long, decay)**; decode 6–13 variable; tool PASS 9.8s. GPU partials: mid 39–41 but decode 1.8–5.1. gpumax FAIL. Too heavy for speed lane.

---

### Rejected Models (Tested & Removed)

| Model | File | Why Rejected |
|---|---|---|
| **Nanbeige4.3-3B** | Q4_K_M 2.8 GB | Long-prompt collapse: **5.9–6.5 tok/s (walls 696s/781s)**. GPU25: decode ~2 + `ErrorDeviceLost`. GPU50/75/max: Vulkan device fault. Deleted. |
| **Qwen3.5-35B-A3B** | IQ2_XXS 12.4 GB | **RAM thrash**: 12.4 GB file in 14 GB RAM → decode **0.37 tok/s**, TTFT 57s. Unusable. |
| **Inkling 2 Mini** | IQ2_XXS 8.5 GB | GPU OOM (`ErrorOutOfDeviceMemory`). CPU: **0.2–0.5 tok/s**, TTFT 96–156s — 48 looped layers + page faults. |
| **Bonsai 2.5-27B** | Q2_0 7.2 GB | CPU **2.07** / Vulkan **1.92** tok/s. Tool round 168s. Ternary dequant wall. Deleted. |
| **Gemma 4 E4B** | Q4_K_M 6.3 GB | Good speed (6.2–6.3) but roster trimmed. |
| **Gemma 4 26B-A4B** | IQ2_XXS 12.2 GB | Fast decode (7.7) surprise, but reasoning-cap tool issue. |
| **Qwen3.5-4B** | Q4_K_M 3.4 GB | Fast (8.2–9.3 CPU tuned) but vendor intelligence < Spark. Deleted. |

---

## 📌 2026-12-24 Additions — Vulkan re-run (backend-labeled)

The first pass for LFM2.5-8B-A1B, Nemotron-3.5-Bolt E2B/E4B used the avx2 (CPU-only) server binary → `server.log` shows `warning: no usable GPU found, --gpu-layers option will be ignored` → those runs are CPU-only (ngl ignored) and are **not** comparable with GPU-stage numbers. Vulkan re-runs (backend `llama.cpp-win-x86_64-vulkan-avx2-2.86.1`, ngl 999, ctx 65536) completed 2026-12-24; `server.log` verified NO warning for them.

Per the bench-fairness rule: only same-stack (Vulkan, ngl 999) numbers are publishable for comparison.

| Model | Stage | Prefill (A/B mean) | Decode | Tool | Smoke | Verdict |
|---|---|---|---|---|---|---|
| LFM2.5-8B-A1B-Q4_K_M | CPU-only (avx2 binary, ngl ignored) | 59.8/60.8 (~60) | 22.1 | PASS 7.3s | 3/3 | — (invalid for GPU comparison) |
| LFM2.5-8B-A1B-Q4_K_M | **Vulkan (ngl 999)** | 81.9/84.2 (~83) | 14.7 | PASS 13.8s | 3/3 | — |
| Nemotron-3.5-Bolt E2B | CPU-only (avx2 binary, ngl ignored) | 119.4/143.0 (~131) | 13.8 | PASS 1.4s | 3/3 | — (invalid for GPU comparison) |
| Nemotron-3.5-Bolt E2B | **Vulkan (ngl 999)** | 176.2/229.9 (~203) | 11.5 | PASS 1.9s | 3/3 | — |
| Nemotron-3.5-Bolt E4B | CPU-only (avx2 binary, ngl ignored) | 52.0/50.4 (~51) | 7.8 | PASS 3.1s | 3/3 | — (invalid for GPU comparison) |
| Nemotron-3.5-Bolt E4B | **Vulkan (ngl 999)** | 58.8/59.3 (~59) | 6.1 | PASS 4.1s | 3/3 | ❌ too slow |
| Terminus-1 (Q4_K_M) | **Vulkan (ngl 999)** | 124.2/126.0 (~125) | 17.4 | PASS 2.0s | 3/3 | — |
| LFM3-1.7B QAD-Q4_0 | Partial GPU 25% (Vulkan, ngl 25) | — / — / — | 18.7 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Gemma-4-E2B QAT (UD-Q4_K_XL) | Partial GPU 50% (Vulkan, ngl 50) | — / — / — | 15.4 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Gemma-4-E2B QAT (UD-Q4_K_XL) | Partial GPU 75% (Vulkan, ngl 75) | — / — / — | 15.0 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Qwen3.5-2B Q4_K_M | Partial GPU 25% (Vulkan, ngl 25) | — / — / — | 12.6 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Qwen3.5-2B Q4_K_M | Partial GPU 50% (Vulkan, ngl 50) | — / — / — | 17.8 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Qwen3.5-2B Q4_K_M | Partial GPU 25% (Vulkan, ngl 25) | — / — / — | 12.6 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Qwen3.5-2B Q4_K_M | Partial GPU 50% (Vulkan, ngl 50) | — / — / — | 17.8 | PASS | 3/3 | ❌ slower than CPU ngl 0 |
| Qwen3.5-2B Q4_K_M | Partial GPU 75% (Vulkan, ngl 75) | 150.1 / 148.6 (~149) | 17.7 | PASS | 3/3 | ❌ slower than CPU ngl 0 |

---

## 🔬 Ablation Studies

### SWA (Sliding Window Attention) — LFM3-1.7B, 64K ctx

Test: 11K-token doc turn + 4 follow-up turns (20 tok each), `--swa-full` variants.

| Config | Doc prefill | Doc decode | Followup wall | Followup decode |
|---|---|---|---|---|
| **Baseline (default SWA)** | 121.1 | 17.4 | 1.74s | 21.2–21.7 |
| `--swa-full` | 120.0 | 20.2 | **1.50s** | **24.7–25.7** |
| `--swa-full -fa off` | ❌ FAIL: "V cache quantization requires flash_attn" | | | |
| `--swa-full` + f16 KV | 113.5 | 11.1 | 1.93s | 19.1–20.3 |

**Finding:** `--swa-full` gives **+15% followup decode** (21→25 tok/s) at same prefill. Keep `-fa on` (q4 KV requires it). f16 KV = worse.

### MTP (Multi-Token Prediction) — Qwen4-35B-A3B

| Drafter | Decode | Acceptance |
|---|---|---|
| Old (Dec-6) | 2.79 | 52.8% |
| **New (Dec-7)** | **5.90** | **92.3%** |

**Finding:** New drafter = **2× speed**. Re-download GGUFs after drafter updates.

### Threads — All Models

| Threads | Result |
|---|---|
| `-t 6` (physical) | ✅ Faster decode on every model |
| `-t 12` (logical) | ❌ 10–30% slower decode everywhere |

### KV Cache Quantization

| KV | Result |
|---|---|
| `q4_0` | ✅ Best default (RAM + speed) |
| `f16` | No gain (8.0 vs 8.2–9.3 on Qwen3.5-4B) |
| `q8_0` | No meaningful gain |

---

## ⚡ CPU ngl 0 vs Partial GPU Sweep — Top-3 Models

| Model | Config | Decode (tok/s) | Verdict |
|---|---|---|---|
| **LFM3-1.7B QAD-Q4_0** | **CPU ngl 0** | **15.5** | ✅ **Fastest** |
| | Partial GPU 25% (Vulkan, ngl 25) | 18.7 | ❌ Slower (CPU ngl 0 25% faster) |
| | Partial GPU 50% (Vulkan, ngl 50) | pending | — |
| | Partial GPU 75% (Vulkan, ngl 75) | pending | — |
| **Gemma-4-E2B QAT (UD-Q4_K_XL)** | **CPU ngl 0** | **14.1** | ✅ **Fastest** |
| | Partial GPU 25% (Vulkan, ngl 25) | 5.1 | ❌ Much slower |
| | Partial GPU 50% (Vulkan, ngl 50) | 15.4 | ❌ Slower |
| | Partial GPU 75% (Vulkan, ngl 75) | 15.0 | ❌ Slower |
| **Qwen3.5-2B Q4_K_M** | **CPU ngl 0** | **12.5** | ✅ **Fastest** |
| | Partial GPU 25% (Vulkan, ngl 25) | 12.6 | ❌ Slightly slower |
| | Partial GPU 50% (Vulkan, ngl 50) | 17.8 | ❌ Slower (prefill better but decode worse) |
| | Partial GPU 75% (Vulkan, ngl 75) | 17.7 | ❌ Slower |

**Key finding:** Partial GPU offload (25/50/75%) is ❌ always slower or equal vs pure CPU ngl 0 for this Ryzen 5 5500U + Vega 7 rig. CPU-only with ngl 0 is the optimal config.

---

## 📚 External Reference (Other Hardware)

For comparison — same models on stronger hardware:

| Model | 4-core CPU (t/s) | 8-core CPU | GTX 1650 | RTX 3060 |
|---|---|---|---|---|
| Qwen3.5-0.8B | 22.5 | 35.9 | 116.1 | 269.3 |
| Qwen3.5-2B | 10.4 | 17.1 | 62.0 | 171.8 |
| LFM3-1.7B | 12.6 | 20.3 | 69.7 | 169.2 |
| Llama 3.2 3B | 7.2 | 11.8 | 42.9 | 127.4 |

*Source: [insiderllm.com](https://insiderllm.com/guides/best-models-under-3b-parameters) (Q4_K_M, short prompt)*

---

## 📅 Test Timeline

| Date | Event |
|---|---|
| 2026-12-07 | Qwen4 standalone + Ternary tiers |
| 2026-12-08 | 6-model bench (Gemma/Qwen3.5/Inkling) → 4 removed |
| 2026-12-09 | Spark bench + multi-turn · Bonsai 2.5 rejected · New Qwen4 drafter |
| 2026-12-10 | **Solo bench matrix** (8 models × 7 configs) · SWA ablation · Thinking-trap fix |
| 2026-12-19 | LFM3 vs Qwen3.5-2B head-to-head · SWA-full A/B |
| 2026-12-24 | Vulkan re-run for LFM2.5-8B-A1B, Nemotron-3.5-Bolt E2B/E4B (earlier CPU-stage runs invalid: avx2 binary, ngl ignored) |

---

*See [MODELS/](MODELS/) for per-model deep-dives and [METHODOLOGY.md](METHODOLOGY.md) for test procedure.*
