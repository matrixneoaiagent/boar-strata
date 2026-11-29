#!/usr/bin/env python3
"""Recompute the per-stratum U-total from RatLab's public DEVICE-FINAL judgments.

Inputs (public, Hugging Face dataset r4topunk/boar-traces):
  rnd/research/coordinator/arms/device-final/judge/dev-s42.opus.judgments.jsonl
  ... dev-s42.codex ... dev-s43.opus ... dev-s43.codex
and the frozen items:
  https://raw.githubusercontent.com/r4topunk/boar-bench/main/bench/v0.4/items.jsonl

Method: combine the two presentation orders per item (mean rubric), average the
two seeds per item, then U = sum(mean_boar - 1) / sum(mean_ref - 1). The
published m1_agg.py uses health weights and zeroes refusals; this script uses
equal weights so the pooled point estimates differ by <0.01. The stratum
contrast is the point, not the third decimal.
"""
import json, os, random, statistics, urllib.request

BASE = "https://huggingface.co/datasets/r4topunk/boar-traces/resolve/main/rnd/research/coordinator/arms/device-final/judge/"
ITEMS = "https://raw.githubusercontent.com/r4topunk/boar-bench/main/bench/v0.4/items.jsonl"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")

def get(url):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, url.rsplit("/", 1)[-1])
    if not os.path.exists(p):
        print("fetch", url)
        with urllib.request.urlopen(url, timeout=60) as r:
            open(p, "wb").write(r.read())
    return p

def main():
    items = {json.loads(l)["id"]: json.loads(l) for l in open(get(ITEMS)) if l.strip()}
    head = [i for i, x in items.items() if not x["tags"].get("anchor_vexact")]

    def load(path):
        d = {}
        for l in open(path):
            r = json.loads(l)
            if not r.get("ok"):
                continue
            d.setdefault(r["queryId"], {})[r["order"]] = r["mapped"]
        out = {}
        for i, o in d.items():
            if len(o) < 2:
                continue
            out[i] = (statistics.mean(sum(o[k]["boar"].values()) / 3 for k in o),
                      statistics.mean(sum(o[k]["ref"].values()) / 3 for k in o))
        return out

    fams = {}
    for fam in ("opus", "codex"):
        D = {s: load(get(f"{BASE}dev-s{s}.{fam}.judgments.jsonl")) for s in ("42", "43")}
        fams[fam] = D

    def U(D, ids):
        num = den = 0.0
        for d in D.values():
            for i in ids:
                if i in d:
                    num += d[i][0] - 1
                    den += d[i][1] - 1
        return num / den if den else None

    def boot(D, ids, n=3000, seed=11):
        random.seed(seed)
        ids = [i for i in ids if any(i in d for d in D.values())]
        vals = []
        for _ in range(n):
            smp = [ids[random.randrange(len(ids))] for _ in ids]
            vals.append(U(D, smp))
        vals.sort()
        return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]

    strata = [
        ("All headline", lambda x: True),
        ("Single-turn", lambda x: len(x["turns"]) == 1),
        ("Multi-turn", lambda x: len(x["turns"]) > 1),
        ("Time-sensitive", lambda x: x["tags"].get("time_sensitive")),
        ("Not time-sensitive", lambda x: not x["tags"].get("time_sensitive")),
        ("Claude-written", lambda x: x["writer"] == "claude"),
        ("Codex-written", lambda x: x["writer"] == "codex"),
    ]
    rows = []
    for fam, D in fams.items():
        for label, fn in strata:
            ids = [i for i in head if fn(items[i])]
            u = U(D, ids)
            lo, hi = boot(D, ids)
            rows.append((fam, label, len(ids), u, lo, hi))
    for r in rows:
        print(f"{r[0]:5} {r[1]:18} n={r[2]:2} U={r[3]:.3f} [{r[4]:.3f},{r[5]:.3f}]")
    json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
