"""Feeds the dataset into Etch and scores retrieval. Usage: run_etch.py <variant> <db> [memories.json]
variant: rules (hooks only), raw (every event stored as a memory), llm (hooks + extra memories file)."""
import json, os, subprocess, sys, time, statistics, glob
ETCH = os.environ.get("ETCH_BIN", "etch")
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "dataset")
RESULTS = os.path.join(HERE, "..", "results")
variant, db = sys.argv[1], sys.argv[2]
env = dict(os.environ, ETCH_DB=db, ETCH_LIMIT="5")
if os.path.exists(db): os.remove(db)
for ext in ("-wal", "-shm"):
    if os.path.exists(db + ext): os.remove(db + ext)
lat = []
for f in sorted(glob.glob(f"{DATA}/sessions/*.jsonl")):
    for line in open(f):
        if variant == "llmonly": break
        ev = json.loads(line)
        if variant == "raw":
            p = ev["payload"]
            body = p.get("prompt") or p.get("last_assistant_message") or json.dumps({k: p.get(k) for k in ("tool_name", "tool_input", "tool_response")})
            subprocess.run([ETCH, "save", "shoplane", "raw", body[:80], body[:3000]], env=env, check=True)
        else:
            t = time.perf_counter()
            subprocess.run([ETCH, "hook", ev["event"]], input=json.dumps(ev["payload"]).encode(), env=env, stdout=subprocess.DEVNULL, check=True)
            lat.append((time.perf_counter() - t) * 1000)
if variant in ("llm", "llmonly"):
    for m in json.load(open(sys.argv[3])):
        subprocess.run([ETCH, "save", "shoplane", m["kind"], m["title"], m["body"]], env=env, check=True)
qs = json.load(open(f"{DATA}/questions.json"))
rows, ok, stale_hits, toks = [], 0, 0, []
for q in qs:
    out = subprocess.run([ETCH, "search", "shoplane", q["question"]], env=env, capture_output=True, text=True).stdout
    low = out.lower()
    parts = [x for x in low.split("\n---\n") if x.strip()]
    rank = next((i + 1 for i, x in enumerate(parts) if all(k.lower() in x for k in q["keywords"])), None)
    hit = all(k.lower() in low for k in q["keywords"])
    stale = any(s.lower() in low for s in q.get("stale", []))
    ok += hit; stale_hits += stale and hit; toks.append(len(out) / 4)
    rows.append({"id": q["id"], "type": q["type"], "hit": hit, "rank": rank, "stale_also_returned": stale, "tokens": round(len(out) / 4)})
by_type = {}
for r in rows:
    t = by_type.setdefault(r["type"], [0, 0]); t[0] += r["hit"]; t[1] += 1
mem = subprocess.run(["python3", "-I", "-c", f"import sqlite3;print(sqlite3.connect('{db}').execute('select count(*) from memories').fetchone()[0])"], capture_output=True, text=True).stdout.strip()
at = lambda n: round(sum(1 for r in rows if r["rank"] and r["rank"] <= n) / len(qs), 3)
res = {"variant": variant, "hit_at_1": at(1), "hit_at_3": at(3), "single_memory_at_5": at(5), "recall_at_5": round(ok / len(qs), 3), "hits": ok, "questions": len(qs), "by_type": {k: f"{v[0]}/{v[1]}" for k, v in by_type.items()},
       "memories": mem, "avg_tokens_returned": round(statistics.mean(toks)), "stale_also_returned": stale_hits,
       "hook_median_ms": round(statistics.median(lat), 2) if lat else None, "hook_p95_ms": round(sorted(lat)[int(len(lat) * .95) - 1], 2) if lat else None, "rows": rows}
json.dump(res, open(os.path.join(RESULTS, f"{variant}.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "rows"}))
