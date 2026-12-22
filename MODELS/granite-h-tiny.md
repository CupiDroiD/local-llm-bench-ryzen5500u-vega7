# Granite 4.2 H-Tiny — 🥈 Best Long-Session CPU

## Specs

| | |
|---|---|
| Maker | IBM |
| Params | 7B total / ~1B active (hybrid) |
| File | `granite-4.2-h-tiny-Q4_K_M.gguf` (~4 GB) |
| Arch | `granitehybrid`, 40 layers |
| Context | 128K (we test 16K–64K) |
| License | Apache 2.0 |
| Released | 2026-08-25 |

## Best Settings (This Hardware)

```bash
llama-server -m granite-4.2-h-tiny-Q4_K_M.gguf \
  --port 8082 -c 65536 -np 1 \
  -t 6 -tb 6 -ub 1024 -b 2048 \
  -ngl 0 \                  # CPU ONLY — GPU FAILS for hybrid arch
  -fa on --load-mode mmap \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --jinja
```

## Results

| Config | Load | Prefill (simple/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 8.2s | 34 / — / **58.4** | 17.9–18.0 | Long: wall 72.3s — **best long CPU prefill** |
| CPU t12 | — | — / **80.0** / — | 16.9 | t12 helps mid prefill |
| **CPU 64K** | — | 54 / 66 / — | ~20 | ✅ 64K cheap |

**GPU:** All configs FAIL (Vulkan not supported for `granitehybrid` arch).

**Coding smoke: 5/5 PASS** (codegen 4.6s · bugfix 3.0s · multiturn 2.0+2.5s · tool 4.5s)

## Lessons

- ✅ **Flat long-prefill** — 58 tok/s on long prompts (vs dense models decaying to 9–12)
- ✅ Direct answers (reasoning=0) — faster on small tasks than LFM3
- ✅ 64K context cheap and stable
- ✅ Reliable tool-calling (4.4s)
- ❌ **GPU doesn't work** — hybrid arch not supported by Vulkan backend
- 💡 Best fallback if LFM3 quality insufficient for hard coding tasks

## When to Use

- Long coding sessions (big prompts, multi-file)
- When you need reliable tools without thinking overhead
- CPU-only setups (no discrete GPU)

## Compared to LFM3

| Metric | LFM3-1.7B | Granite H-Tiny |
|---|---|---|
| Decode | **22–25** | 17–20 |
| Mid prefill | **173** | 66 |
| Long prefill | — | **58 (flat)** |
| Small task speed | Slower (reasoning) | **Faster (direct)** |
| GPU | ✅ Vulkan max | ❌ CPU only |
| Intelligence | Basic | Better code quality |
