import json, os, collections, statistics as st
R = os.path.expanduser("~/gemma4/results/heldout-spark/")
def load(l):
    d = {}
    for x in open(R + l + "/results.jsonl"):
        r = json.loads(x); d[(r["instance_id"], r["seed"])] = r
    return d
a, b = load("s21"), load("base")
for n, d in (("adapter", a), ("base", b)):
    print(n, collections.Counter((r["error"] or "")[:60] for r in d.values()).most_common(5))
flips = ["Delgan__loguru-1299", "Toloka__crowd-kit-109", "blairconrad__dicognito-158", "casbin__pycasbin-346", "nilearn__nilearn-4416", "sanic-org__sanic-2773", "scikit-hep__scikit-hep-333"]
def fm(r):
    try: return json.load(open(r["trace"]))["final_metrics"]
    except Exception as e: return {"err": str(e)[:40]}
for t in flips:
    for n, d in (("A", a), ("B", b)):
        r = d[(t, 1)]; print(t, n, r["resolved"], r["tool_calls"], r["seconds"], (r["error"] or "")[:50], fm(r))
