"""Derive the paper's summary figures from the team's options_costs.csv.

Reads only options_costs.csv (the team's cost file of 10 Nov 2026). Hardware tiers are
those in the team's findings file, Section 3.2. Nothing here re-prices any option; it
selects, compares and applies the +55% loan-and-repairs add-back stated in Section 3.3.

  python paper_numbers.py options_costs.csv
"""
import sys
import pandas as pd

HW_MONTH = {"T1": 929 / 36, "T2": 2283 / 36, "T3": 6117 / 36, "T4": 3654 / 36,
            "T5": 20667 / 36, "T6": 40334 / 36}  # USD per box per month, 36-month spread
ADD_BACK = 0.55  # loan 11.83%/yr over 36 months (~19%) + repairs 12%/yr (~36%), findings Sec 3.3
VOLS = [1_000, 10_000, 100_000, 1_000_000, 10_000_000]

d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "options_costs.csv")
loc = d.route.eq("Local")
d["hw_month"] = 0.0
d.loc[loc, "hw_month"] = d.loc[loc, "machine_tier"].map(HW_MONTH) * d.loc[loc, "boxes"]
d["usd_per_month_addback"] = d.usd_per_month + ADD_BACK * d.hw_month
d["per1k"] = d.usd_per_month / d.volume_per_month * 1000
d["per1k_addback"] = d.usd_per_month_addback / d.volume_per_month * 1000

rows = []
for task, g in d.groupby("task", sort=False):
    p = g[g.bar_applies_to_metric & g.at_or_above_90]
    rec = {"task": task, "bar_applies": bool(g.bar_applies_to_metric.any()),
           "local_passes": bool((p.route == "Local").any()), "api_passes": bool((p.route == "API").any()),
           "best_score": g.quality.max()}
    for v in VOLS:
        pv = p[p.volume_per_month == v]
        for route in ("Local", "API"):
            q = pv[pv.route == route]
            if len(q):
                b = q.loc[q.per1k.idxmin()]
                rec[f"{route}_{v}"] = f"{b.per1k:.4g}" + (f" ({b.machine_tier} x{int(b.boxes)})" if route == "Local" else "")
                if route == "Local":
                    qa = q.loc[q.per1k_addback.idxmin()]
                    rec[f"LocalAB_{v}"] = f"{qa.per1k_addback:.4g}"
    rows.append(rec)
out = pd.DataFrame(rows)

def outcome(r):
    if not r.bar_applies:
        return "metric not a percentage"
    if r.local_passes and r.api_passes:
        return "both pass"
    if r.local_passes:
        return "only local passes"
    if r.api_passes:
        return "only API passes"
    return "nothing passes"

out["outcome"] = out.apply(outcome, axis=1)
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 40)
print(out.outcome.value_counts(), "\n")
cols = ["task", "outcome"] + [c for v in VOLS for c in (f"Local_{v}", f"LocalAB_{v}", f"API_{v}") if c in out]
out[cols].to_csv("paper_task_summary.csv", index=False)
print(out[cols].to_string())
