# Local LLM Benchmarks

Real-world llama.cpp benchmarks on budget hardware (Ryzen APU, 16 GB RAM, iGPU).

## What's here

- **RESULTS.md** — Full benchmark results for all models tested
- **METHODOLOGY.md** — How we test (reproducible)
- **MODELS/** — Per-model deep-dives with settings + lessons
- **scripts/bench.py** — Benchmark harness (Python + llama.cpp API)

## Why

Most benchmark sites test RTX 4090s and M4 Max. This repo tests what millions actually have: cheap laptops with iGPUs. So you don't have to guess — or waste hours testing models that don't work.

## Quick start

```bash
git clone https://github.com/<you>/local-llm-benchmarks
cd local-llm-benchmarks
python scripts/bench.py --model /path/to/model.gguf --port 8082
```

Results save to `results/<tag>.json`. PR your hardware + numbers!

## License

MIT
