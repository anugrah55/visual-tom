"""Send the paper's Stage 3 prompts to an OpenAI-compatible server (self-hosted vLLM) and grade the answers.

The request is the one the paper sends to OpenRouter (evaluation/abstract2d/evaluate.py:call_model): one user
turn with the PNG as a base64 data URL followed by the text, temperature 0, max_tokens 200. Answers are graded
with the paper's own grader (answer_correct). Output is one JSON line per (probe, condition); reruns resume.

  python scripts/run_eval.py --probes probes.json --data-dir <dir with images/> --model qwen25vl72b \
      --base-url http://localhost:8001/v1 --conditions A B_percept D_mismatch D_noise D_shuffled Q_only \
      --out runs/qwen25vl72b-original.jsonl
"""
import argparse, ast, base64, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

CODE = Path(os.environ.get("PAPER_CODE", "../perception-not-reasoning"))
sys.path.insert(0, str(CODE / "evaluation" / "abstract2d"))
import evaluate as paper  # noqa: E402

PREFIX_FOR = {  # the paper's question_* field for each condition; Q_only and A_noimg are added here
    "A": "question_A", "B_percept": "question_B_percept", "B_full": "question_B_full", "C": "question_C",
    "D_mismatch": "question_D_mismatch", "D_noise": "question_D_noise", "D_shuffled": "question_D_shuffled",
}


def prompt_for(probe, cond):
    if cond == "Q_only":  # the question alone: no image, no description
        return f"{probe['task_prompt']} {probe['answer_instruction']}".strip(), False
    if cond == "A_noimg":  # condition A's exact text without the image
        return probe["question_A"], False
    return probe[PREFIX_FOR[cond]], cond != "C"


def normalize_probe(p):
    for k in ("expected_aliases", "actual_aliases"):
        if isinstance(p.get(k), str) and p[k].startswith("["):
            p[k] = ast.literal_eval(p[k])
    return p


def call(session, base_url, model, prompt, image_path, max_retries=5):
    content = []
    if image_path:
        b64 = base64.b64encode(Path(image_path).read_bytes()).decode()
        content.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}})
    content.append({"type": "text", "text": prompt})
    payload = {"model": model, "messages": [{"role": "user", "content": content}], "max_tokens": 200, "temperature": 0.0}
    last = ""
    for attempt in range(max_retries):
        try:
            r = session.post(f"{base_url}/chat/completions", json=payload, timeout=300)
            if r.status_code >= 500 or r.status_code == 429:
                last = f"HTTP {r.status_code}"; time.sleep(5 * (attempt + 1)); continue
            r.raise_for_status()
            d = r.json()
            return str(d["choices"][0]["message"]["content"] or "").strip(), d.get("usage")
        except Exception as exc:  # noqa: BLE001
            last = str(exc)[:200]; time.sleep(5 * (attempt + 1))
    return f"ERROR: {last}", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probes", required=True)
    ap.add_argument("--data-dir", required=True, help="directory that image_path entries are relative to")
    ap.add_argument("--model", required=True, help="served model name")
    ap.add_argument("--base-url", default="http://localhost:8001/v1")
    ap.add_argument("--conditions", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--concurrency", type=int, default=32)
    ap.add_argument("--stage", default="3")
    ap.add_argument("--limit", type=int, default=0, help="first N probes only (smoke tests)")
    args = ap.parse_args()

    probes = [normalize_probe(p) for p in json.loads(Path(args.probes).read_text()) if str(p["stage"]) == args.stage]
    if args.limit:
        probes = probes[: args.limit]
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if not str(r["response"]).startswith("ERROR"):
                done.add((r["probe_id"], r["condition"]))
    todo = [(p, c) for p in probes for c in args.conditions if (p["id"], c) not in done]
    print(f"[run_eval] {args.model}: {len(todo)} calls to make, {len(done)} already done", flush=True)
    lock = threading.Lock(); session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(pool_maxsize=args.concurrency)
    session.mount("http://", adapter)
    t0 = time.time(); n = 0

    def work(p, c):
        prompt, with_img = prompt_for(p, c)
        img = str(Path(args.data_dir) / p["image_path"]) if with_img else None
        resp, usage = call(session, args.base_url, args.model, prompt, img)
        return {
            "model": args.model, "probe_id": p["id"], "template": p["template"], "condition": c,
            "variant": p.get("variant", "original"), "prompt": prompt, "used_image": bool(img), "response": resp,
            "correct": bool(paper.answer_correct(p, resp)), "expected": p["expected"], "answer_kind": p["answer_kind"],
            "usage": usage, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    with ThreadPoolExecutor(args.concurrency) as ex, out.open("a") as f:
        for fut in as_completed([ex.submit(work, p, c) for p, c in todo]):
            rec = fut.result()
            with lock:
                f.write(json.dumps(rec) + "\n"); f.flush(); n += 1
                if n % 200 == 0:
                    print(f"[run_eval] {n}/{len(todo)} in {time.time()-t0:.0f}s", flush=True)
    print(f"[run_eval] finished {n} calls in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
