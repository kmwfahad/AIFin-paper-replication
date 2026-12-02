"""Arithmetic behind the paper's RQ2-RQ4 figures, using only the team's cost file
(findings Sections 3.2-3.4, 4.1, 4.3, 7.2; options_costs.csv) and the AIFin survey results.

  python derived_figures.py options_costs.csv
"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FX = 123.75                       # Tk per US$, Bangladesh Bank sheet of 26 Oct 2026
VAT = 0.15                        # VAT on a domestic subscription, remitted by the provider
FRICTION = 0.18                   # 15% VAT on imported digital services + 3% currency spread (Section 3.2)
ADD_BACK = 0.55                   # loan + repairs on the hardware line (findings Sec 3.3)
T3_HW, T3_LIGHT, T3_FULL = 6117 / 36, 179.4, 192.0   # USD/month (findings Table, Sec 3.2)

# --- API cost per user per month (Gemma 4 31B hosted, cheapest listing; 1,200 in / 400 out) ---
chat_en = (1200 * 0.10 + 400 * 0.34) / 1e6          # USD per English turn = 0.000256
chat_frontier = (1200 * 1.50 + 400 * 9.00) / 1e6    # Gemini 3.5 Flash
profiles = {"Light (rarely, English)": (10, 1.0), "Average (survey mean, weighted language)": (174, 1.38),
            "Heavy (daily, Bangla)": (300, 2.0), "Very heavy (daily, 20 turns, Bangla)": (600, 2.0)}
print("Per-user monthly API cost, Tk (with 18% friction):")
for k, (turns, m) in profiles.items():
    a = turns * m * chat_en * (1 + FRICTION) * FX
    f = turns * m * chat_frontier * (1 + FRICTION) * FX
    print(f"  {k:45s} {turns:4d} turns  cheapest {a:6.1f}  Gemini 3.5 Flash {f:7.1f}")
print(f"Bangla chat per 1,000 turns: cheapest {2*chat_en*1000:.3f}, with friction {2*chat_en*1000*(1+FRICTION):.3f}; "
      f"higher listing {2*(1200*0.20+400*0.40)/1e3:.3f}; Gemini 3.5 Flash {2*chat_frontier*1000:.2f} USD")

# --- Domestic provider on one T3 site: paying users needed (revenue net of 15% VAT) ---
print("\nPaying users to cover one T3 site:")
for label, usd in (("lightly used", T3_LIGHT), ("70% busy", T3_FULL), ("70% busy + add-back", T3_FULL + ADD_BACK * T3_HW)):
    tk = usd * FX
    need = {r: tk / (r / (1 + VAT)) for r in (703, 296, 1044)}
    print(f"  {label:22s} US${usd:6.1f} = Tk {tk:7,.0f}; users at Tk 703/296/1,044: "
          + " / ".join(f"{v:.0f}" for v in need.values()))
print(f"  Site cost per user (Tk) at 1,000 users: {T3_LIGHT*FX/1000:.1f}-{T3_FULL*FX/1000:.1f}; at 2,300 users: {T3_FULL*FX/2300:.1f}")
print(f"  Hardware share of a lightly used T3 bill: {T3_HW/T3_LIGHT:.1%}; at 70% busy: {T3_HW/T3_FULL:.1%}")
elec_full = T3_FULL - T3_HW
print(f"  Upper tariff band (18.40 vs 15.36): T3 bill at 70% busy rises by {elec_full*(18.40/15.36-1)/T3_FULL:.1%}; "
      f"small-industry tariff (12.73) lowers it by {elec_full*(1-12.73/15.36)/T3_FULL:.1%}")

# --- Pooling (RQ4): Bangla knowledge questions, Gemma 4 31B, from options_costs.csv ---
d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "options_costs.csv")
KQ = d.task.str.startswith("Bangla knowledge questions")
g = d[KQ & d.option.eq("Gemma 4 31B on your own box")].set_index("volume_per_month")
api = d[KQ & d.option.eq("Gemma 4 31B, hosted on OpenRouter")].usd_per_unit.iloc[0] * 1000
print("\nGemma 4 31B on own box, Bangla knowledge questions (per 1,000; tier x boxes):")
for v, r in g.iterrows():
    hw = {"T3": 6117 / 36, "T4": 3654 / 36}[r.machine_tier] * r.boxes
    print(f"  {v:>10,}: {r.usd_per_month/v*1000:8.4f}  add-back {(r.usd_per_month+ADD_BACK*hw)/v*1000:8.4f}  "
          f"({r.machine_tier} x{int(r.boxes)}, US${r.usd_per_month:,.1f}/month)")
small, pool = g.loc[10_000], g.loc[10_000_000]
print(f"  API cheapest listing {api:.4f} per 1,000")
print(f"  Firm of 10k/month alone: {small.usd_per_month/10:.2f} per 1,000; share of a 10M pool: "
      f"{pool.usd_per_month/10_000:.4f}  -> ratio {small.usd_per_month/10/(pool.usd_per_month/10_000):.0f}x; "
      f"firms of 10k per T3 box in the pool: {10_000_000/pool.boxes/10_000:.0f}")
half_util = pool.usd_per_month * 2 / 10_000   # same pool sized for twice the load (two boxes per box), electricity overstated
print(f"  Pool run at half the load per box (upper bound, all costs doubled): {half_util:.3f} per 1,000")
# Illustrative national service: 100M Bangla chat turns, T3 at ~400k Bangla turns per box
boxes = 100e6 / 400e3
print(f"\n100M Bangla chat turns/month: {boxes:.0f} T3 boxes, hardware US${boxes*6117/1e6:.2f}m, "
      f"monthly US${boxes*T3_FULL:,.0f} (add-back US${boxes*(T3_FULL+ADD_BACK*T3_HW):,.0f}); "
      f"per 1,000 turns {boxes*T3_FULL/1e5:.2f} ({boxes*(T3_FULL+ADD_BACK*T3_HW)/1e5:.2f})")

# --- Figure 1: the five tasks where both routes pass ---
both = ["Speech to text, English", "Bangla knowledge questions (Global-MMLU-Lite, Bengali)",
        "Grounded answers from retrieved text, English (Vectara HHEM)",
        "Receipts, clean scans, all fields (CORD F1; SROIE field accuracy)",
        "Document parsing, page to text and tables (OmniDocBench v1.5)"]
short = ["English speech (per 1,000 min)", "Bangla knowledge questions", "Grounded answers (RAG)",
         "Clean receipts", "Document parsing"]
fig, axes = plt.subplots(1, 5, figsize=(16, 3.6), sharex=True)
for ax, t, s in zip(axes, both, short):
    p = d[d.task.eq(t) & d.at_or_above_90]
    p = p.assign(per1k=p.usd_per_month / p.volume_per_month * 1000)
    for route, col in (("Local", "#1f6f8b"), ("API", "#c4572a")):
        best = p[p.route.eq(route)].groupby("volume_per_month").per1k.min()
        ax.plot(best.index, best.values, marker="o", color=col, label="Own machine" if route == "Local" else "Cheapest API")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(s, fontsize=9); ax.grid(alpha=.3, which="both")
    ax.set_xlabel("Tasks per month")
axes[0].set_ylabel("US$ per 1,000 tasks (log)"); axes[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig("fig1_both_routes_pass.png", dpi=200)
print("\nwrote fig1_both_routes_pass.png")
