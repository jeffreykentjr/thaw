"""Score the reader bake-off: recall of reference codes, must-not violations,
validation problems, rubric agreement with the lead, cost and wall per unit."""
import json, glob, collections, sys
from pathlib import Path

B = Path(__file__).resolve().parent
ref = json.load(open(B / "reference_codings.json"))
ref.pop("_note", None)
ledger = [json.loads(l) for l in open(B / "spend_ledger.jsonl")]

def base_code(c):
    return c.split("(")[0]

rows = []
for rdir in sorted(B.glob("records_*")):
    model = rdir.name.replace("records_", "")
    recs = {}
    for p in rdir.rglob("*.record.json"):
        rel = p.relative_to(rdir).as_posix().replace(".record.json", "")
        recs[rel] = json.load(open(p))
    n = len(recs)
    problems = sum(1 for r in recs.values() if r.get("_reader", {}).get("validation_problems"))
    failed = sum(1 for r in recs.values() if r.get("_reader", {}).get("status") in ("read_failed",))
    n_codes = [len(r.get("codes", []) or []) for r in recs.values()]
    n_emg = [len(r.get("emergent_codes", []) or []) for r in recs.values()]
    n_ideas = [len(r.get("metric_ideas", []) or []) for r in recs.values()]
    n_quotes = [sum(len(c.get("evidence") or []) for c in (r.get("codes") or [])) for r in recs.values()]
    core_hit = core_tot = mn_viol = rub_agree = rub_tot = 0
    for unit, refc in ref.items():
        rec = recs.get(unit)
        if not rec:
            continue
        got = {base_code(c.get("code", "")) for c in rec.get("codes", []) or []} | {base_code(c.get("code", "")) for c in rec.get("emergent_codes", []) or []}
        core = {base_code(c) for c in refc["core"]}
        core_hit += len(core & got); core_tot += len(core)
        mn_viol += len({base_code(c) for c in refc["must_not"]} & got)
        rub = {o.get("dimension"): o.get("verdict") for o in rec.get("rubric_observations", []) or []}
        for dim, v in refc["rubric"].items():
            rub_tot += 1
            rub_agree += int(rub.get(dim) == v)
    led = [l for l in ledger if l["model"].endswith(model) or model in l["model"]]
    usd = sum(l["usd"] for l in led)
    out_tok = sum(l["usage"].get("outputTokens", 0) for l in led)
    walls = sorted(l["wall_s"] for l in led)
    rows.append({"model": model, "units": n, "with_problems": problems, "failed": failed,
                 "codes_mean": round(sum(n_codes) / max(n, 1), 1), "emg_mean": round(sum(n_emg) / max(n, 1), 1),
                 "ideas_mean": round(sum(n_ideas) / max(n, 1), 1), "quotes_mean": round(sum(n_quotes) / max(n, 1), 1),
                 "core_recall": f"{core_hit}/{core_tot}", "must_not_violations": mn_viol,
                 "rubric_agree": f"{rub_agree}/{rub_tot}", "usd_per_unit": round(usd / max(n, 1), 3),
                 "usd_total": round(usd, 2), "out_tok_per_call": round(out_tok / max(len(led), 1)),
                 "wall_p50_s": walls[len(walls) // 2] if walls else None, "calls": len(led)})
print(json.dumps(rows, indent=1))
# per-unit code lists for manual comparison
for unit in ref:
    print("\n==", unit)
    for rdir in sorted(B.glob("records_*")):
        p = rdir / (unit + ".record.json")
        if p.exists():
            r = json.load(open(p))
            print(f"  {rdir.name:18s} codes={sorted(base_code(c['code']) for c in r.get('codes', []) or [])}")
            print(f"  {'':18s} emg={[c['code'] for c in r.get('emergent_codes', []) or []]} ideas={[m.get('name') for m in r.get('metric_ideas', []) or []]}")
