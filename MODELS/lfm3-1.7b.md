# LFM3-1.7B (QAD-Q4_0) — 🏆 Speed Winner

## Specs

| | |
|---|---|
| Maker | Liquid AI |
| Params | 1.7B (tri-hybrid: 13 conv + 5 SWA + 6 global attn) |
| File | `LFM3-1.7B-QAD-Q4_0.gguf` (1.0 GB) |
| Arch | `lfm3` |
| Context | 256K (we test 16K–64K) |
| License | LFM Open License v1.0 (free for <$10M revenue) |
| Released | 2026-10-27 |

## Best Settings (This Hardware)

```bash
llama-server -m LFM3-1.7B-QAD-Q4_0.gguf \
  --port 8082 -c 65536 -np 1 \
  -t 6 -tb 6 -ub 1024 -b 2048 \
  -ngl 999 \              # Vulkan GPU-max
  -fa on --load-mode mmap \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --temp 1.0 --top-p 0.95 --min-p 0 --presence-penalty 0 \
  --jinja
```

## Results

| Config | Load | Prefill (simple/mid) | Decode | Notes |
|---|---|---|---|---|
| CPU base | 2.6s | 68 / — | 26.0 | Long prefill 48.5 (wall 98s) |
| CPU 64K | — | 58 / 57 | ~22 | |
| **Vulkan max 16K** | — | **101 / 205** | 25–27 | Raw speed king |
| **Vulkan max 64K** | 4.7s | 99 / **173** | **22–25** | ✅ **Daily config** |
| Partial GPU 25/50/75% | — | — | 8–11 | ❌ Avoid |

**Coding smoke: 5/5 PASS** (codegen 10.5s · bugfix 12.7s · multiturn 8.0+5.5s · tool 2.6s)

## Lessons

- ✅ **Fastest model tested** — 22–25 tok/s decode, 173 tok/s mid prefill at 64K
- ✅ GPU-max works great (Vulkan ngl 999) — unlike big MoE models
- ✅ 64K context is cheap (~15% prefill cost vs 16K)
- ⚠️ Generates ~1K reasoning chars per task (thinking mode) — slower on small tasks vs direct-answer models
- ⚠️ Vendor warns: "not recommended for agentic coding or complex multi-step reasoning"
- ❌ Partial GPU offload kills speed (transfer overhead)
- 💡 **Gotcha:** `--swa-full` gives +15% followup decode (21→25 tok/s). Keep `-fa on` (q4 KV requires it).

## When to Use

- Default daily driver for chat + light coding
- Long sessions (64K ctx stable)
- When speed matters more than deep reasoning

## Compared to Alternatives

| Model | Decode | Long prefill | Intelligence |
|---|---|---|---|
| **LFM3-1.7B** | **22–25** | 173 (mid) | Basic |
| Granite H-Tiny | 17–20 | 58 (long, flat) | Better code |
| Spark-X2.6-4B | ~10 | 19 (long) | Strong tools |
| Qwen4-35B-A3B | 4–7 | ~15 | Max (LiveBench 61.1) |
