"""Saves the same distilled memories into engram (its CLI) and scores engram search. Usage: run_engram.py memories.json"""
import json, os, subprocess, sys, statistics, shutil
home = "/tmp/en-bench-home"; shutil.rmtree(home, ignore_errors=True); os.makedirs(home)
env = dict(os.environ, HOME=home, PATH=os.environ.get("ENGRAM_BIN_DIR", "/usr/local/bin") + ":" + os.environ["PATH"], ENGRAM_PROJECT="shoplane")
mems = json.load(open(sys.argv[1]))
tmap = {"decision": "decision", "fix": "bugfix", "preference": "preference", "location": "architecture", "setup": "config", "note": "discovery"}
for m in mems:
    subprocess.run(["engram", "save", m["title"], m["body"], "--type", tmap.get(m["kind"], "discovery"), "--project", "shoplane"], env=env, cwd="/tmp", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
qs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dataset", "questions.json")))
res = {}
for match in ("any", "all"):
    ok = 0; toks = []; rows = []
    for q in qs:
        out = subprocess.run(["engram", "search", q["question"], "--project", "shoplane", "--limit", "5", "--match", match], env=env, cwd="/tmp", capture_output=True, text=True).stdout
        low = out.lower(); hit = all(k.lower() in low for k in q["keywords"])
        ok += hit; toks.append(len(out) / 4); rows.append({"id": q["id"], "hit": hit})
    res[match] = {"recall_at_5": round(ok / len(qs), 3), "hits": ok, "avg_tokens_returned": round(statistics.mean(toks)), "rows": rows}
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "engram_search.json"), "w"), indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in res.items()}))
