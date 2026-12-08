"""Extra analyses for the peer-review fixes (8 Dec 2026).
Uses the published cost model unchanged; adds (1) a fixed monthly staff cost to the owned
machine, (2) a one-off fine-tuning/labelling cost spread over 36 months, (3) a joint grid of
T3 throughput x hosted-API price for Bangla knowledge questions, (4) pooling overhead."""
import io, contextlib, math, json
with contextlib.redirect_stdout(io.StringIO()):
    import build
from engine import best_local, local_monthly, breakeven, AMORT_MONTHS
from data import api_tokens, PROF, PHI

TIERS, RES = build.TIERS, build.RES

def local_opt(tid, prefix):
    return [r for r in RES[tid] if r["o"]["name"].startswith(prefix)][0]["o"]["cost"][1]

def api_usd(tid, prefix):
    return [r for r in RES[tid] if r["o"]["name"].startswith(prefix)][0]["o"]["cost"][1]

def be_extra(cands, api, extra_month, tiers=TIERS):
    f = lambda v: best_local(tiers, cands, v)[3] + extra_month - api * v
    lo, hi = 1.0, 1e10
    if f(hi) > 0: return None
    for _ in range(300):
        mid = math.sqrt(lo * hi)
        if f(mid) > 0: lo = mid
        else: hi = mid
        if hi / lo < 1.0005: break
    return hi

BOTH = [  # task id, local option prefix, cheapest passing API prefix (as in Table 5)
    ("stt_en", "Parakeet TDT 0.6B v3", "DeepInfra Whisper large-v3-turbo"),
    ("bn_know", "Gemma 4 31B on your own box", "Gemma 4 31B, hosted"),
    ("rag", "Qwen3 8B on your own box", "Gemma 4 26B-A4B, hosted"),
    ("receipt_clean", "LayoutLMv3-base", "Qwen3.8-Max"),
    ("parse", "PaddleOCR-VL-1.5", "Qwen3.8-27B, hosted"),
]
out = {}
for tid, lp, ap in BOTH:
    try:
        c = local_opt(tid, lp); a = api_usd(tid, ap)
    except IndexError:
        print("missing", tid, lp, ap, [r["o"]["name"] for r in RES[tid]]); continue
    row = {"api_per_1000": a * 1000}
    for s in [0, 50, 100, 200]:
        row[f"staff_{s}"] = be_extra(c, a, s)
    out[tid] = row

# fine-tuning one-off cost for the clean-receipt task (local LayoutLMv3 needs labelled data)
c = local_opt("receipt_clean", "LayoutLMv3-base"); a = api_usd("receipt_clean", "Qwen3.8-Max")
ft = {C: be_extra(c, a, C / AMORT_MONTHS) for C in [0, 500, 1000, 2000, 5000]}

# joint grid: T3 throughput factor x hosted Gemma 4 31B price, Bangla knowledge questions
base = local_opt("bn_know", "Gemma 4 31B on your own box")
api_cheap = api_tokens(0.10, 0.34, *PROF["mcq"], PHI, 1.0)
api_high = api_tokens(0.20, 0.40, *PROF["mcq"], PHI, 1.0)
grid = {}
for fac in [0.5, 0.75, 1.0, 1.25, 1.5]:
    cands = [(k, (s / fac if k == "T3" else s)) for k, s in base]
    grid[fac] = {"cheap": breakeven(TIERS, cands, api_cheap), "high": breakeven(TIERS, cands, api_high),
                 "cheap_addback": None}
# add-back version (+55% on hardware line) via scaled tiers
T_ab = {k: dict(v, price=v["price"] * 1.55) for k, v in TIERS.items()}
for fac in [0.5, 1.0, 1.5]:
    cands = [(k, (s / fac if k == "T3" else s)) for k, s in base]
    grid[fac]["cheap_addback"] = breakeven(T_ab, cands, api_cheap)
    grid[fac]["high_addback"] = breakeven(T_ab, cands, api_high)

# Bangla score confidence interval (about 400 questions)
p, n = 0.905, 400
se = math.sqrt(p * (1 - p) / n)
ci = (p - 1.96 * se, p + 1.96 * se)

# pooling with overhead
pool = 0.0955
over = {k: (pool * (1 + k), 10.31 / (pool * (1 + k))) for k in [0.5, 1.0]}

print(json.dumps({"staff": out, "finetune_receipts": ft, "grid_bn": grid, "ci_bn": ci,
                  "api_cheap_per_1000": api_cheap * 1000, "api_high_per_1000": api_high * 1000,
                  "pool_overhead": over}, indent=1, default=lambda x: round(x, 4)))
