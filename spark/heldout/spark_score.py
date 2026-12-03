import json, statistics as st, sys, os
R = os.path.expanduser("~/gemma4/results/heldout-spark/")
pod = json.loads(open(os.path.expanduser("~/gemma4/heldout-tools/pod_base_passes.txt")).read().splitlines()[2])
bk = lambda t: "always" if pod[t] == 4 else "never" if pod[t] == 0 else "sometimes"
def load(l):
    d = {}
    for x in open(R + l + "/results.jsonl"):
        r = json.loads(x); d[(r["instance_id"], r["seed"])] = r
    return d
a, b = load("s21"), load("base")
for seeds in ([1], [1, 2]):
    keys = [k for k in a if k in b and k[1] in seeds]
    print("seeds", seeds, "pairs", len(keys))
    for g in ["always", "sometimes", "never", "all"]:
        ks = [k for k in keys if g == "all" or bk(k[0]) == g]
        if not ks: continue
        ra = sum(a[k]["resolved"] for k in ks); rb = sum(b[k]["resolved"] for k in ks)
        w = sum(a[k]["resolved"] and not b[k]["resolved"] for k in ks); l = sum(b[k]["resolved"] and not a[k]["resolved"] for k in ks)
        print(f"  {g:9} n={len(ks):3} adapter {ra:3} base {rb:3}  adapter-only {w} base-only {l}"
              f"  median sec {st.median(a[k]['seconds'] for k in ks):.0f} vs {st.median(b[k]['seconds'] for k in ks):.0f}"
              f"  calls {st.median(a[k]['tool_calls'] for k in ks)} vs {st.median(b[k]['tool_calls'] for k in ks)}")
    print("  flips:", [(k[0], k[1], "A" if a[k]["resolved"] else "B") for k in keys if a[k]["resolved"] != b[k]["resolved"]])
print("errors adapter", sum(bool(r["error"]) for r in a.values()), "base", sum(bool(r["error"]) for r in b.values()))
r = next(iter(a.values()))
t = json.load(open(r["trace"]))
print(type(t), list(t)[:20] if isinstance(t, dict) else (len(t), list(t[0])[:20]))
