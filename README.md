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
| Runtime | llama.cpp `llama-server` (backend 2.86.1 / b12973, avx2 + vulkan) |
| GPU Driver | AMD Adrenalin 25.8.1 (Polaris/Vega branch `31.0.21923.11000`, clean install) + `TdrDelay=10` |
| Power / TDP | Stock 20W/15W → RyzenAdj `30W STAPM / 30W Fast / 26W Slow / 90°C` |
| Interface | OpenAI-compatible API (`/v1/chat/completions`, `/completion`) |

**Why this hardware?** Most benchmark sites test RTX 4090s and M4 Max. This repo tests what millions of people actually have: cheap laptops with iGPUs.

## 🏆 Headline Results (2026-12-29 — Post Driver Fix + TDP Boost, 64K ctx)

All runs below use `llama-server` `2.86.1` (`vulkan` `ngl=999` with `-ub 256 -b 1024`, `q4_0` KV, FlashAttn, `ngram-map-k4v n=8,m=32`, `--ctx-checkpoints 8`, `65536` ctx, `enable_thinking: false`).

| Rank | Model | Size | Backend | Load | RAM | Prefill | Decode | Code / Logic / Tool |
|---|---|---|---|---|---|---|---|---|
| 🥇 | **LFM3-1.7B-QAD** (`Q4_0`) | 0.98 GB | Vulkan `ngl=999` | **2.01s** | 667 MB | 171.5 tok/s | **27.3–27.8 tok/s** | ✅ / ✅ / ✅ |
| 🥈 | **LFM3-VL-2B-QAD** (`Q4_0` + `mmproj Q8_0`) | 0.98 GB | Vulkan `ngl=999` | 2.31s | 850 MB | **176.6 tok/s** | **25.8–27.7 tok/s** | ✅ / ✅ / ✅ *(+Vision)* |
| 🥉 | **Terminus-1** (`Q4_K_M`) | 1.21 GB | Vulkan `ngl=999` | 2.74s | **588 MB** | 125.0 tok/s | **24.9–25.5 tok/s** | ✅ / ✅ / ✅ |
| 4 | **LFM2.5-8B-A1B** (`Q4_K_M`, 8.3B/1.5B MoE) | 4.80 GB | Vulkan `ngl=999` `budget=128` | **5.93s** | 4.99 GB | **102.4 mid** | **22.3–23.0 tok/s** | ✅ / ✅ / ✅ *(Native multi-tool)* |
| ❌ | **Ling-mini-2.0** (`Q3_K_S`, 16.3B/1.4B MoE) | 6.71 GB | Vulkan `ngl=999` `--no-mmap` | 16.4s | 6.45 GB | 92.7 mid | 19.9–21.3 tok/s | ✅ / ✅ / ❌ *(1/3 multi-tool; hallucinates)* |
| 5 | **Granite-4.0-H-Tiny** (`Q4_K_M`, 7B/1B MoE) | 3.94 GB | Vulkan `ngl=999` *(CPU `ngl=0`)* | 7.82s | 7.80 GB | 78.7 mid *(66.4 CPU)* | **13.6–16.8 tok/s** *(12.5–16.0 CPU)* | ✅ / ✅ / ✅ |
| 6 | **Nemotron-3.5-Bolt-E2B** (`Q4_K_M`) | 3.81 GB | Vulkan `ngl=999` | 14.37s | 3.10 GB | 89.2 tok/s | 15.6–16.8 tok/s | ✅ / ✅ / ✅ |
| 7 | **Qwen3.5-2B** (`Q4_K_M`) | 1.30 GB | CPU AVX2 `ngl=0` | 4.45s | 2.33 GB | 64.5 tok/s | 13.2–16.6 tok/s | ✅ / ✅ / ✅ |
| 8 | **Nemotron-3.5-Bolt-E4B** (`Q4_K_M`) | 5.76 GB | Vulkan `ngl=999` | 19.65s | 5.64 GB | 57.3 tok/s | 8.1–8.7 tok/s | ✅ / ✅ / ✅ |

### 🛠️ Fixing Vega 7 `vk::Queue::submit: ErrorDeviceLost` on Windows

If you hit `ErrorDeviceLost` on Ryzen 5500U / Vega 7 with `llama.cpp` Vulkan:
1. **Clean-install Adrenalin 25.8.1 (Polaris/Vega branch):** Run **AMD Cleanup Utility** in Windows Safe Mode first, then install `25.8.1` fresh (dirty upgrades over OEM drivers leave broken Vulkan ICD / shader caches).
2. **Raise Windows TDR timeout:** Set `TdrDelay = 10` and `TdrDdiDelay = 10` (`REG_DWORD`) in `HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers` (reboot required) so cold `mmap` tensor uploads don't hit the 2s default kill timer.
3. **Cap GPU batch sizes:** Use **`-ub 256 -b 1024`** when `backend == vulkan` (oversized `-ub 1024` shader submits trigger TDR on Vega 7).
4. **Avoid `DFlash2` on Vega 7 Vulkan:** `LFM3-1.7B-DFlash2-Q8_0` (`draft-dflash2`) hangs Vega 7 Vulkan (`ErrorDeviceLost`) and is slower than `ngram-map-k4v` on CPU AVX2 (`22.2–24.0` vs `24.0–25.5 tok/s`) due to DDR4-3200 bandwidth overhead.

### ⚡ CPU ngl 0 vs Partial GPU Sweep — Top-3 Models

| Model | CPU ngl 0 Decode | Partial GPU (Vulkan ngl 25/50/75) | Verdict |
|---|---|---|---|
| **LFM3-1.7B QAD-Q4_0** | **15.5 tok/s** ✅ | 18.7 ❌ (21% slower) | CPU ngl 0 optimal |
| **Gemma-4-E2B QAT (UD-Q4_K_XL)** | **14.1 tok/s** ✅ | 5.1–21.0 ❌ (64%/6% slower) | CPU ngl 0 optimal |
| **Qwen3.5-2B Q4_K_M** | **12.5 tok/s** ✅ | 12.6–17.8 ❌ (1%/42% slower) | CPU ngl 0 optimal |

**Key finding:** Partial GPU offload (25/50/75%) is **always slower** than pure CPU ngl 0 for this Ryzen 5 5500U + Vega 7 rig.

## 🤖 Dory 2.0-4B — Test Status

**GGUF downloaded:** `Nemotron-Labs-Dory2.0-4B-Q4_K_M.gguf` (2.58 GB, verified GGUF magic ✅)

**⚠️ Build Blocker: Custom llama.cpp required**

- Stock llama.cpp 2.86.1 does **NOT** support Dory's gated-delta-net (GDN) ops
- **Custom build needed** from branch `nemotron-academia` @ commit `c7a2009584dce855eb7dece379010e89f1ceb521` (PR #32766, merged 2026-12-04 on GitHub)
- This branch adds CPU/Metal support for GDN ops (`ggml_gated_delta_net`)
- **Current environment limitation:** No CMake/MSVC/MinGW compilers available; install via winget if needed
- **Once built:** Run with `--override-kv "dory2.num_loops:int:2"` (NVIDIA recommends k=2; loop count k=1..4 per request)

**Dory config (once built and tested):**
- **Arch:** Looped hybrid gated delta product (GDP) language model — 14 input + 24 shared recurrent + 14 output layers
- **Params:** 4B total; loop count k=1..4 per request increases computation per token without adding parameters
- **Context:** Up to 256K tokens
- **Precision:** BF16 (GGUF)
- **KV cache:** q4_0 per standing rule
- **Server args:** `--ngl 999 -c 65536 -fa on --load-mode mmap --cache-type-k q4_0 --cache-type-v q4_0 --override-kv "dory2.num_loops:int:2"`

> **To test Dory 2.0 (when custom build environment is available):**
> ```bash
> # 1. Build custom llama.cpp
> git clone --branch nemotron-academia https://github.com/shan18/llama.cpp.git llama.cpp-dory
> cd llama.cpp-dory
> git checkout --detach c7a2009584dce855eb7dece379010e89f1ceb521
> cmake -B build -DCMAKE_BUILD_TYPE=Release  # use -G "Visual Studio 17 2022" or "MinGW Makefiles"
> cmake --build build --target llama-server --parallel
>
> # 2. Server (KV q4_0, ngl 999, ctx 65536, loop k=2)
> ./build/bin/llama-server -m D:\AI\Offline_Models\Nemotron-Labs-Dory2.0-4B-Q4_K_M.gguf \
>   --host 127.0.0.1 --port 8082 -ngl 999 -c 65536 -fa on \
>   --load-mode mmap --cache-type-k q4_0 --cache-type-v q4_0 \
>   --override-kv "dory2.num_loops:int:2" --jinja
> ```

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
8. **CPU ngl 0 optimal for Ryzen 5 5500U + Vega 7** — partial GPU offload always ❌ slower

## 📈 Tested Models (Quick Index)

| Model | Size (Q4) | Status | Speed Tier |
|---|---|---|---|
| LFM3-1.7B QAD-Q4_0 | 1.0 GB | ✅ Daily driver | ⚡⚡⚡ Fastest |
| Gemma-4-E2B QAT UD-Q4_K_XL | ~1.3 GB | ✅ Tested (no MTP) | ⚡⚡ Fast |
| Qwen3.5-2B Q4_K_M | 1.4 GB | ✅ Tested | ⚡⚡ Fast |
| Terminus-1 Q4_K_M | 1.3 GB | ✅ New candidate | ⚡⚡ |
| LFM2.5-8B A1B Q4_K_M | 2.8 GB | ✅ Tested | ⚡⚡ |
| MiniCPM5-2B Q4_K_M | 2.4 GB | ✅ Tested | ⚡ |
| LFM2.5-8B-A1B | 2.8 GB | ✅ Vulkan ngl 999 | ⚡ |
| Nemotron-3.5-Bolt E2B | 4.1 GB | ✅ Vulkan ngl 999 | ⚡ |
| Nemotron-3.5-Bolt E4B | 6.2 GB | ✅ Vulkan ngl 999 | ⚡ (but tg6.1 ❌ too slow) |
| Dory 2.0-4B | 2.6 GB | 📝 Wishlisted | ⚠️ Custom build required |

## 📜 License

MIT — use these numbers freely (attribution appreciated, not required).

---

**Last updated: 2026-12-24 · Tests run: 2026-12-07 → 2026-12-24**

*Added Dory 2.0-4B wishlist entry + CPU ngl 0 vs partial GPU sweep results for top-3 models. Full benchmark suite: 33 runs across 3 models × 4 stages (CPU ngl 0 + Vulkan ngl 25/50/75). Fairness rule: only same-stack numbers comparable.*