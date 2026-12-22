# Qwen4-35B-A3B (UD-IQ2_XXS) — Max Intelligence

## Specs

| | |
|---|---|
| Maker | Alibaba (Unsloth quantization) |
| Params | 35B total / ~3B active (MoE, 256 experts / 8 used) |
| File | `Qwen4-35B-A3B-UD-IQ2_XXS-*.gguf` (23.4 GB, 2 shards) |
| Arch | MoE with MTP (multi-token prediction) weights |
| Context | 1M theoretical (we use 32K–64K) |
| License | Apache 2.0 |
| Intelligence | LiveBench 61.1 (Coding 77.8) · AA v5.0.2 Index **#1 ≤35B** |

## Best Settings (This Hardware)

```bash
llama-server -m Qwen4-35B-A3B-UD-IQ2_XXS-00001-of-00002.gguf \
  --shard Qwen4-35B-A3B-UD-IQ2_XXS-00002-of-00002.gguf \
  --port 8082 -c 65536 -np 1 \
  -t 6 -tb 6 -ub 512 -b 2048 \
  -ngl 0 \                  # CPU ONLY — Vulkan/partial-GPU always fails
  -fa on --load-mode mmap \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --spec-type draft-mtp \    # New Dec-7 drafter: 2× speed
  --reasoning-effort low --reasoning-budget 1024 \
  -ot per_layer_token_embd=CPU \
  --jinja
```

## Results

| Config | Load | Decode | Prefill | Notes |
|---|---|---|---|---|
| **CPU t6 + MTP (new drafter)** | 15.1s | **5.90** (accept 92.3%) | ~4.4 short | ✅ Best config |
| CPU t6, no MTP | 6.3s | 4.36 | — | Old-drafter era |
| CPU t12 | ~12s | 3–4 | — | ❌ t12 slower |
| Partial GPU 25% | 20s | 3.19 | — | ❌ mmap starvation |
| Vulkan max | — | — | — | ❌ OOM: `ErrorOutOfDeviceMemory` |
| Loader vs Unsloth Desktop | 15s vs — | **6.1–7.0 vs 5.4–5.7** | — | Loader ~15% faster (MTP on) |

**Tool-call:** PASS · **RAM:** ~6.4 GB resident (mmap)

## Lessons

- ✅ **Highest intelligence** of any model tested (LiveBench 61.1)
- ✅ MTP drafter update (Dec-7) = **2× speed** (2.79→5.90 tok/s, acceptance 52.8%→92.3%)
- ✅ mmap keeps RAM low (~6.4 GB) despite 23.4 GB file
- ❌ **Never use GPU** — Vulkan OOM, partial GPU = mmap starvation
- ❌ **Never co-resident** with another model (RAM thrash)
- ⚠️ Slow (4–7 tok/s) — patience required
- ⚠️ 23.4 GB file — needs free disk + careful RAM management

## When to Use

- Maximum intelligence tasks (hard coding, complex reasoning)
- When smaller models fail quality checks
- Solo loading with nothing else running

## MTP Drafter Update Guide

Qwen's MTP drafter gets updated periodically (e.g., Dec-7 2026). **Re-download GGUFs** after updates for +15–20% spec-decode speed.

Old shards → archive → download new from `unsloth/Qwen4-35B-A3B-GGUF`.
