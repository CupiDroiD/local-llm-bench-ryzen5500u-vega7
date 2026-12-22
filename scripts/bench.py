#!/usr/bin/env python3
"""
Reproducible llama.cpp benchmark harness.
Measures prefill, decode, tool-call, and optional coding smoke.

Usage:
    python bench.py --model /path/to/model.gguf [--port 8082] [--ngl 999] [--ctx 65536]
    python bench.py --model model.gguf --tag my-run   # saves results/my-run.json

Requires: Python 3.8+, llama-server (llama.cpp) on PATH or --server flag.
"""
import argparse
import json
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

HERE = Path(__file__).parent
RESULTS_DIR = HERE.parent / "results"

# Repeated paragraph for prefill tests (~125 tokens per repeat)
PARA = (
    "The quick brown fox jumps over the lazy dog near the river bank. "
    "In a small workshop by the harbor, engineers tested valves, pumps, and "
    "steam gauges while clerks recorded pressure readings in leather ledgers. "
    "Every metric mattered, because a single faulty seal could flood the "
    "engine room and halt the vessel for days before the next port of call. "
)
PROMPT_A = "Reference notes alpha:\n" + PARA * 8   # ~1000 tokens
PROMPT_B = "Reference notes beta:\n" + PARA * 8    # different text, same length

# Tool-call test
TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get current weather for a city",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    },
}]
TOOL_MSG = [{"role": "user", "content": "What is the weather in Pune right now? Use the tool."}]

# Coding smoke (4 tasks)
CODEGEN_MSG = [{
    "role": "user",
    "content": (
        "Write a Python function count_vowels(s) that returns the number of vowels "
        "in a string. Then show count_vowels('hello world'). Keep it short."
    ),
}]
BUGFIX_MSG = [{
    "role": "user",
    "content": (
        "This Python function has a bug: def average(nums): return sum(nums) / len(nums) "
        "It crashes on an empty list. Fix it to return 0 instead."
    ),
}]
MULTITURN_MSGS = [
    {"role": "user", "content": "Write a Python function greet(name) that returns 'Hello, {name}!'"},
    {"role": "user", "content": "Now modify it to also strip whitespace from name."},
]


# ---------------------------------------------------------------------------
# Server management
# ---------------------------------------------------------------------------

def port_free(port: int) -> bool:
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        s.close()
        return True
    except OSError:
        return False


def wait_health(base: str, timeout: int = 240) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(base + "/health", timeout=5) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(2)
    return False


def start_server(server: str, model: str, port: int, ngl: int, ctx: int,
                 extra_args: list | None = None) -> tuple[subprocess.Popen | None, dict]:
    args = [
        server, "-m", model,
        "--host", "127.0.0.1", "--port", str(port),
        "--alias", "bench-model",
        "-c", str(ctx), "-np", "1",
        "-t", "6", "-tb", "6",
        "-ub", "1024", "-b", "2048",
        "-ngl", str(ngl),
        "-fa", "on",
        "--load-mode", "mmap",
        "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
        "--jinja",
    ]
    if extra_args:
        args += extra_args

    log_path = HERE / "server.log"
    fh = open(log_path, "ab")
    proc = subprocess.Popen(args, stdout=fh, stderr=subprocess.STDOUT, cwd=str(HERE))
    base = f"http://127.0.0.1:{port}"
    if not wait_health(base):
        try:
            proc.kill()
        except Exception:
            pass
        tail = ""
        try:
            fh.flush()
            tail = log_path.read_text(errors="replace")[-2000:]
        except Exception as e:
            tail = str(e)
        return None, {"started": False, "args": args, "tail": tail[-1200:]}
    return proc, {"started": True, "args": args, "pid": proc.pid}


def stop_server(proc: subprocess.Popen | None, port: int):
    if proc:
        try:
            proc.terminate()
            proc.wait(timeout=8)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    for _ in range(20):
        if port_free(port):
            break
        time.sleep(1)


# ---------------------------------------------------------------------------
# API calls
# ---------------------------------------------------------------------------

def post(base: str, path: str, payload: dict, timeout: int = 900):
    r = urllib.request.Request(
        base + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.time()
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return json.loads(resp.read().decode()), time.time() - t0


def completion(base: str, prompt: str, n_predict: int = 256) -> dict:
    body, wall = post(base, "/completion", {
        "prompt": prompt,
        "n_predict": n_predict,
        "temperature": 0.0,
        "top_k": 1,
        "top_p": 1.0,
        "ignore_eos": True,
        "cache_prompt": False,
        "stream": False,
    })
    t = body.get("timings") or {}
    pp = round(t["prompt_n"] / (t["prompt_ms"] / 1000), 1) if t.get("prompt_ms") else None
    tg = round(t["predicted_n"] / (t["predicted_ms"] / 1000), 1) if t.get("predicted_ms") else None
    return {
        "wall_s": round(wall, 2),
        "prompt_n": t.get("prompt_n"),
        "pp_tps": pp,
        "predicted_n": t.get("predicted_n"),
        "tg_tps": tg,
    }


def chat(base: str, messages: list, tools: list | None = None, max_tokens: int = 768) -> dict:
    payload = {
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.0,
        "stream": False,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    if tools:
        payload["tools"] = tools
    body, wall = post(base, "/v1/chat/completions", payload)
    ch = (body.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    content = msg.get("content") or ""
    return {
        "wall_s": round(wall, 2),
        "usage": body.get("usage"),
        "reasoning_chars": len(msg.get("reasoning_content") or ""),
        "tool_calls": msg.get("tool_calls"),
        "answer": content[:400],
    }


# ---------------------------------------------------------------------------
# Benchmark runner
# ---------------------------------------------------------------------------

def run_bench(args: argparse.Namespace) -> dict:
    RESULTS_DIR.mkdir(exist_ok=True)
    tag = args.tag or Path(args.model).stem
    out_path = RESULTS_DIR / f"{tag}.json"

    result = {
        "started": time.strftime("%Y-%m-%d %H:%M:%S"),
        "model": args.model,
        "server": args.server,
        "port": args.port,
        "ngl": args.ngl,
        "ctx": args.ctx,
        "runs": {},
    }

    def save():
        out_path.write_text(json.dumps(result, indent=1), encoding="utf-8")
        print(f"  [saved] {out_path}")

    base = f"http://127.0.0.1:{args.port}"

    # Cooldown
    print(f"[{tag}] cooldown {args.cooldown}s...")
    time.sleep(args.cooldown)

    # Start server
    print(f"[{tag}] starting {Path(args.model).name} (ngl={args.ngl}, ctx={args.ctx})")
    proc, info = start_server(args.server, args.model, args.port, args.ngl, args.ctx, args.extra)
    result["info"] = info
    save()
    if not proc:
        print(f"[{tag}] FAILED to start:\n{info.get('tail', '')}")
        return result

    print(f"[{tag}] healthy pid={info['pid']}")
    try:
        # Warmup
        try:
            completion(base, PROMPT_A, n_predict=8)
        except Exception as e:
            print(f"  warmup failed: {e}")

        # Prefill A (short/medium)
        result["prefill_A"] = completion(base, PROMPT_A)
        print(f"  prefill_A: pp={result['prefill_A']['pp_tps']} wall={result['prefill_A']['wall_s']}")
        save()

        # Prefill B (different text, tests cache independence)
        result["prefill_B"] = completion(base, PROMPT_B)
        print(f"  prefill_B: pp={result['prefill_B']['pp_tps']} wall={result['prefill_B']['wall_s']}")
        save()

        # Decode (long generation)
        result["decode"] = completion(base, "Write a detailed 250-word essay about ocean tides.", n_predict=256)
        print(f"  decode: tg={result['decode']['tg_tps']} wall={result['decode']['wall_s']}")
        save()

        # Tool-call
        result["tool"] = chat(base, TOOL_MSG, tools=TOOLS, max_tokens=256)
        tc = result["tool"]["tool_calls"]
        result["tool"]["pass"] = bool(tc and tc[0].get("function", {}).get("name") == "get_weather")
        print(f"  tool: PASS={result['tool']['pass']} wall={result['tool']['wall_s']}")
        save()

        # Coding smoke
        if not args.no_smoke:
            smoke = {}
            for name, msg in [("codegen", CODEGEN_MSG), ("bugfix", BUGFIX_MSG)]:
                smoke[name] = chat(base, msg, max_tokens=1024)
                smoke[name]["pass"] = len(smoke[name]["answer"]) > 50
                print(f"  smoke/{name}: pass={smoke[name]['pass']} wall={smoke[name]['wall_s']}")
            # Multi-turn (2 steps)
            r1 = chat(base, MULTITURN_MSGS[:1], max_tokens=1024)
            r2 = chat(base, MULTITURN_MSGS, max_tokens=1024)
            smoke["multiturn"] = {"r1": r1, "r2": r2, "pass": bool(r2["answer"])}
            print(f"  smoke/multiturn: pass={smoke['multiturn']['pass']}")
            result["smoke"] = smoke
            save()

    except Exception as e:
        result["error"] = repr(e)
        print(f"  ERROR {e!r}")
    finally:
        stop_server(proc, args.port)
        save()

    # Summary
    print(f"\n[{tag}] SUMMARY")
    if "prefill_A" in result:
        print(f"  Prefill: {result['prefill_A']['pp_tps']} tok/s")
    if "decode" in result:
        print(f"  Decode:  {result['decode']['tg_tps']} tok/s")
    if "tool" in result:
        print(f"  Tool:    {'PASS' if result['tool']['pass'] else 'FAIL'}")
    print(f"  Saved:   {out_path}")
    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser(description="llama.cpp benchmark harness")
    p.add_argument("--model", required=True, help="Path to GGUF file")
    p.add_argument("--server", default="llama-server", help="llama-server binary path")
    p.add_argument("--port", type=int, default=8082, help="Port (default 8082)")
    p.add_argument("--ngl", type=int, default=999, help="GPU layers (999=max, 0=CPU)")
    p.add_argument("--ctx", type=int, default=65536, help="Context size")
    p.add_argument("--tag", default=None, help="Result filename tag")
    p.add_argument("--cooldown", type=int, default=60, help="Seconds before starting")
    p.add_argument("--no-smoke", action="store_true", help="Skip coding smoke tests")
    p.add_argument("--extra", nargs=argparse.REMAINDER, default=None,
                   help="Extra llama-server args (must come last, e.g. --extra -t 6 -fa on)")
    args = p.parse_args()

    if not Path(args.model).exists():
        print(f"ERROR: model not found: {args.model}")
        sys.exit(1)

    run_bench(args)


if __name__ == "__main__":
    main()
