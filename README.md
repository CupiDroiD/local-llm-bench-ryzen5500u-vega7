# Local LLM Benchmarks — Budget Hardware, Real Numbers

> Real-world llama.cpp benchmarks on a **budget laptop** (Ryzen APU, 16 GB RAM, no discrete GPU).
> So you don't have to guess — download, test, publish. Everyone saves time.

## 🖥️ Test Hardware

| Component | Spec |
|---|---|
| CPU | AMD Ryzen 5 5500U (Zen 2, 6C/12T) |
| iGPU | AMD Radeon Vega 7 (2 GB DVMT, shares system RAM) |
| RAM | 16 GB DDR4-3200 (2×8 GB, ~14 GB usable) |
| Storage | NVMe SSD (C:) + SATA SSD (D:) |
| OS | Windows 11 x64 |
| Runtime | llama.cpp `llama-server` (backend 2.86.1, avx2 + vulkan builds) |
| Interface | OpenAI-compatible API (`/v1/chat/completions`, `/completion`) |

**Why this hardware?** Most benchmark sites test RTX 4090s and M4 Max. This repo tests what millions of people actually have: cheap laptops with iGPUs.

## 🏆 Headline Results

| Rank | Model | Best Config | Prefill (mid) | Decode | Notes |
|---|---|---|---|---|---|
| 🥇 | **LFM3-1.7B** (QAD-Q4_0) | Vulkan GPU-max, 64K ctx | **173 tok/s** | **22–25 tok/s** | Speed king; 5/5 coding smoke PASS |
| 🥈 | **Granite 4.2 H-Tiny** (7B/1B act) | CPU AVX2, 64K ctx | 66 tok/s | 17–20 tok/s | Best long-session CPU prefill; 5/5 PASS |
| 🥉 | **Granite 4.0 H-Micro** (hybrid 3B) | CPU AVX2 | 40–48 tok/s | 10–12 tok/s | Flat long-prefill (no decay!) |
| 4 | **Spark-X2.6-4B** | CPU AVX2 | 21 tok/s | ~10 tok/s | Strong tool-calling, thinking-trap gotcha |
| 5 | **Qwen4-35B-A3B** (MoE, 23 GB) | CPU mmap + MTP | ~4–7 tok/s | 4.4–7.0 tok/s | Max intelligence, needs patience |

### Speed vs Intelligence Trade-off

```
Speed (decode tok/s)
  25 | ★ LFM3-1.7B
  20 | ◆ Granite H-Tiny
  15 |
  10 | ◇ Granite H-Micro  ▲ Spark-4B
   5 |                         ■ Qwen4-35B (MoE)
   0 +----+----+----+----+----→ Intelligence
      1B   2B   4B   7B  35B
```

## 📊 What's Inside

| File | Content |
|---|---|
| [METHODOLOGY.md](METHODOLOGY.md) | How we test: harness, commands, metrics, gotchas |
| [RESULTS.md](RESULTS.md) | Full results table — every model, every config |
| [MODELS/](MODELS/) | Per-model deep-dives with settings + lessons |
| [scripts/](scripts/) | Reproducible bench scripts (Python, llama.cpp API) |

## 🔑 Key Findings (Cross-Model)

1. **6 physical threads > 12 logical** — every model tested slower with `-t 12`
2. **Vulkan GPU-max wins for small models** (LFM3, Ternary) but **CPU mmap wins for big MoE** (Qwen4)
3. **Partial GPU offload (25/50/75%) is almost always worst** — transfer overhead + mmap starvation
4. **KV cache q4_0 = best default** — f16/q8 gave no meaningful gain on this hardware
5. **Prefill decays with prompt length** — 20 → 10 tok/s as context grows (all models)
6. **Reasoning budget must be < max_tokens** — else you get empty responses ("thinking trap")
7. **One model at a time** — two resident models = RAM thrash = everything slow

## 📈 Tested Models (Quick Index)

| Model | Size (Q4) | Status | Speed Tier |
|---|---|---|---|
| LFM3-1.7B QAD-Q4_0 | 1.0 GB | ✅ Daily driver | ⚡⚡⚡ Fastest |
| Granite 4.2 H-Tiny | ~4 GB | ✅ Backup | ⚡⚡ Fast |
| Granite 4.0 H-Micro | ~2 GB | ✅ Tested | ⚡⚡ Fast |
| Spark-X2.6-4B | 2.4 GB | ✅ Tested | ⚡ Medium |
| Qwen4-35B-A3B IQ2_XXS | 23.4 GB | ✅ Max-intel | 🐢 Slow |
| Qwen3.5-4B Q4_K_M | 3.4 GB | ✅ Tested | ⚡ Medium |
| Ternary-Bonsai-2-9B Q2_0 | 3.2 GB | ✅ Vision | ⚡ Medium |
| MiniCPM5-15B-A2.5B | 8.5 GB | ❌ Rejected | 🐢 Heavy |
| Nanbeige4.3-3B | 2.8 GB | ❌ Rejected | 🐢 Collapse |
| Qwen3.5-35B-A3B IQ2_XXS | 12.4 GB | ❌ Rejected | 🐢 RAM thrash |
| Inkling 2 Mini IQ2_XXS | 8.5 GB | ❌ Rejected | 🐢 Page faults |
| Bonsai 2.5-27B Q2_0 | 7.2 GB | ❌ Rejected | 🐢 2 tok/s |

## 🤝 Contributing

1. Fork → run `scripts/bench.py` on your hardware → PR your results
2. Include: hardware specs, llama.cpp version, model file + quant, full settings
3. Be honest — rejected models are as valuable as winners

## 📜 License

MIT — use these numbers freely (attribution appreciated, not required).

---
*Last updated: 2026-12-22 · Tests run: 2026-12-07 → 2026-12-19*
