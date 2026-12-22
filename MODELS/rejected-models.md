# Rejected Models — Tested & Removed

Every rejection is a lesson. These models were tested on the same hardware and failed.

## ❌ Nanbeige4.3-3B (Q4_K_M, 2.8 GB)

| | |
|---|---|
| Maker | Nanbeige |
| Released | 2026-12-08 |
| License | Apache 2.0 |
| Why tried | New agent-focused model, QAT quantization |

**Results:**
- CPU short prefill: ~19–29 tok/s, decode ~6
- **Long-prompt collapse:** 5.9–6.5 tok/s (walls 696s/781s) ❌
- Tool: PASS but slow (31.2s/25.8s)
- GPU25: decode ~2 + `ErrorDeviceLost`
- GPU50/75/max: Vulkan device fault FAIL

**Verdict:** Long-context performance unusable. GGUF deleted.

---

## ❌ Qwen3.5-35B-A3B (IQ2_XXS, 12.4 GB)

| | |
|---|---|
| Maker | Alibaba |
| Why tried | Smaller MoE (no 20B engram table), fits RAM better than Qwen4 |

**Results:**
- CPU mmap: decode **0.37 tok/s** ❌ (RAM thrash)
- TTFT: 57s
- 12.4 GB file in 14 GB RAM = page cache starvation

**Verdict:** Unusable. Too big for this hardware.

---

## ❌ Inkling 2 Mini (IQ2_XXS, 8.5 GB + mmproj 639 MB)

| | |
|---|---|
| Maker | Thinking Machines Lab |
| Why tried | 26B/5.4B active MoE, AA Index 20 |

**Results:**
- GPU max: `vk::Device::allocateMemory: ErrorOutOfDeviceMemory` ❌
- CPU mmap: decode **0.2–0.5 tok/s** (stalls to 0.04–0.09) ❌
- TTFT: 96–156s
- 48 looped layer passes + 8/128 experts = SSD page faults

**Verdict:** Architecture too heavy for 14 GB RAM.

---

## ❌ Bonsai 2.5-27B (Q2_0, 7.2 GB)

| | |
|---|---|
| Maker | PrismML |
| Why tried | Ternary quantization, vendor SWE 75.6 |

**Results:**
- CPU: decode **2.07 tok/s**, prefill 2.80
- Vulkan max: decode **1.92 tok/s** (ternary dequant wall — GPU no help)
- Tool round: 168s (vs Spark 6.5s)

**Verdict:** Speed disqualifies. Test file deleted.

---

## ❌ MiniCPM5-15B-A2.5B (Q4_K_M, 8.5 GB)

| | |
|---|---|
| Maker | OpenBMB |
| Why tried | 15B total / 2.5B active MoE, AA Index 11 (highest <4B active) |

**Results:**
- 10 configs tested
- CPU loads: 20–27s
- Prefill: 6–35 (short) / 16–21 (mid) / **12.5 (long, decay)**
- Decode: 6–13 variable
- GPU partials: mid 39–41 but decode 1.8–5.1
- gpumax: FAIL

**Verdict:** Too heavy for speed lane. Rejected.

---

## ❌ Qwen3.5-4B (Q4_K_M, 3.4 GB) — Deleted from Roster

**Not a failure — displaced by better options.**

- CPU tuned: decode **8.2–9.3 tok/s** (fast!)
- GPU max: 6.7 tok/s
- Tool: PASS, vision ✅
- Vendor intelligence: SWE ~39–41 (vs Spark 62.8)

**Why removed:** Spark arrived with better intelligence at similar speed. Roster trimmed to essentials.

---

## ❌ Gemma 4 E4B (Q4_K_M, 6.3 GB) — Removed

- GPU max: decode 6.2–6.3, TTFT 5.1s, tool ✅
- AA Index ~19
- **Why removed:** Roster trimmed. Speed OK but not top-2.

## ❌ Gemma 4 26B-A4B (IQ2_XXS, 12.2 GB) — Removed

- CPU: decode **7.72** (MoE surprise!), TTFT 8.9s
- ⚠️ Hit 180-tok reasoning cap on tool task
- **Why removed:** Reasoning-cap issue + Qwen4 already covers max-intel slot.

---

## Patterns in Rejections

| Failure Mode | Models | Root Cause |
|---|---|---|
| **RAM thrash** | Qwen3.5-35B, Inkling 2 Mini | File > RAM budget → page faults |
| **Long-prompt collapse** | Nanbeige4.3-3B | Architecture can't handle long context |
| **Ternary dequant wall** | Bonsai 2.5-27B | Quantization scheme too slow |
| **GPU OOM** | Inkling, Qwen4 (Vulkan) | iGPU 2 GB DVMT limit |
| **Displaced** | Qwen3.5-4B, Gemma E4B | Better options arrived |

## Takeaways

1. **Test long prompts early** — 11K+ tokens exposes collapse that short benches miss
2. **Check RAM headroom** — file size + context + buffers must fit in ~12 GB free
3. **Ternary/quaternary quants** may look small but decode slowly (dequant overhead)
4. **iGPU 2 GB DVMT** = hard limit for Vulkan offload
5. **Vendor numbers ≠ local reality** — always bench on your hardware
