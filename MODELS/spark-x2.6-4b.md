# Spark-X2.6-4B — Solid All-Round

## Specs

| | |
|---|---|
| Maker | (bartowski quantization) |
| Params | 4B |
| File | `Spark-X2.6-4B-Q4_K_M.gguf` (2.44 GB) |
| Arch | `spark2_5`, 36 layers |
| Context | 1M theoretical (we use 16K–64K) |
| SWA | 512 |
| License | Check model card |

## Best Settings (This Hardware)

```bash
llama-server -m Spark-X2.6-4B-Q4_K_M.gguf \
  --port 8082 -c 65536 -np 1 \
  -t 6 -tb 6 -ub 1024 -b 2048 \
  -ngl 0 \                  # CPU — Vulkan decode slower
  -fa on --load-mode mmap \
  --cache-type-k q4_0 --cache-type-v q4_0 \
  --temp 1.0 --top-k 20 --top-p 0.95 --min-p 0 \
  --reasoning-effort low --reasoning-budget 256 \
  --jinja
```

## Results

| Config | Load | Prefill (short/mid/long) | Decode | Notes |
|---|---|---|---|---|
| CPU solo | 6.7s | 33 / 21 / 19 | ~10 | Long: wall 240s decay |
| CPU (w/ Qwen4 resident) | 7s | 31 / — / — | 5.8–8.4 | ❌ RAM thrash — solo is faster |
| Vulkan max | — | 39 | 7.8 | ❌ Decode slower than CPU |
| ub512 vs ub1024 | — | ≈ same | ≈ same | No difference |

**Tool-call:** PASS (multi-turn: round1 6.5s, round2 6.2s)
**Vendor intelligence:** SWE Verified 62.8, MCP-Atlas 62.4, GPQA 77.1 (thinking=high)

## ⚠️ Thinking Trap (Critical Gotcha)

Spark writes thinking to `reasoning_content` (separate from `content`). Small `max_tokens` (128/256) get consumed entirely by thinking → **empty content, `finish=length`**.

**Symptoms:** Model looks "slow/hang" but decode is normal (5–8 tok/s).

**Fix:**
1. Always set `--reasoning-budget 256` (or low)
2. Keep `max_tokens` >> budget (≥1024; OpenCode uses 4096)
3. Expect ~30s blank wait on capped thinking (normal)
4. **Load Spark alone** — never with another model resident

## Lessons

- ✅ Strong tool-calling (validated multi-turn)
- ✅ Good decode solo (~10 tok/s)
- ✅ Decent intelligence for 4B (SWE 62.8)
- ⚠️ Thinking trap — must configure budget + max_tokens correctly
- ❌ Vulkan slower than CPU for this model
- ❌ Never co-resident with Qwen4 (RAM thrash)

## When to Use

- General purpose chat + tool use
- When you need better intelligence than LFM3 but faster than Qwen4
- Solo loading (not alongside big models)
