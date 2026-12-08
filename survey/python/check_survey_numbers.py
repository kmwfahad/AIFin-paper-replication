"""Independent Python check of the main survey figures reported in the paper.

Re-computes, from survey/data/AIFin_survey_responses_n500.csv, the figures in Section 4.2
and Table 3 without Stata, using the same coding as survey/stata/AIFin_analysis.do.
It also computes the willingness-to-pay estimates added in revision (lognormal hurdle and
band lower bounds), which the Stata do-file does not produce.

Run from the repository root:  python survey/python/check_survey_numbers.py
Needs pandas, numpy and scipy.
"""
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[2]
d = pd.read_csv(ROOT / "survey/data/AIFin_survey_responses_n500.csv", encoding="utf-8-sig")

# --- coding, as in the do-file -------------------------------------------------------
pays = pd.Series(np.nan, index=d.index)
pays[d.q5_pays.str.contains("No, I use only free", na=False)] = 0
pays[d.q5_pays.str.contains("Yes|share", na=False)] = 1
daily = d.q1_frequency.notna().astype(float).where(d.q1_frequency.notna())
daily[d.q1_frequency == "Daily"] = 1
daily[(d.q1_frequency != "Daily") & d.q1_frequency.notna()] = 0

spend_mid = d.q6_monthly_spend.map({"BDT 0 (nothing)": 0, "Less than BDT 500": 250,
                                    "BDT 500 to 1,500": 1000, "BDT 1,501 to 3,000": 2250,
                                    "More than BDT 3,000": 3500})
bands = {"Nothing; I would only use free services": (0, 0, 0), "Up to BDT 500": (0, 500, 250),
         "BDT 501 to 1,000": (501, 1000, 750), "BDT 1,001 to 2,000": (1001, 2000, 1500),
         "More than BDT 2,000": (2001, np.inf, 2500)}
w = d.q12_max_wtp.map(bands).dropna()
lo = np.array([b[0] for b in w], float)
hi = np.array([b[1] for b in w], float)
mid = np.array([b[2] for b in w], float)

lik = {"Very Unlikely": 1, "Very unlikely": 1, "Unlikely": 2, "Neutral": 3, "Neutral / not sure": 3,
       "Likely": 4, "Very Likely": 5, "Very likely": 5}
lb, lt = d.q10_likelihood_baseline.map(lik), d.q13_likelihood_taka.map(lik)

out = {}

# --- payment and spending --------------------------------------------------------------
out["payers / answered"] = f"{int(pays.sum())} of {int(pays.notna().sum())} ({pays.mean():.1%})"
out["mean spend, all who answered (n)"] = f"{spend_mid.mean():.0f} ({int(spend_mid.notna().sum())})"
wmid_all = d.q12_max_wtp.map({k: v[2] for k, v in bands.items()})
pr = spend_mid.notna() & wmid_all.notna()
tt = stats.ttest_rel(wmid_all[pr], spend_mid[pr])
out["paired sample n (spend and WTP both answered)"] = int(pr.sum())
out["mean spend vs WTP midpoint, paired sample"] = f"{spend_mid[pr].mean():.1f} vs {wmid_all[pr].mean():.1f}"
out["paired t, WTP midpoint minus spend"] = round(tt.statistic, 2)
out["mean spend, payers"] = round(spend_mid[pays == 1].mean(), 0)
both = pays.notna() & daily.notna()
out["pays: daily vs not daily"] = (f"{pays[both & (daily == 1)].mean():.1%} vs "
                                   f"{pays[both & (daily == 0)].mean():.1%}")

# --- willingness to pay: normal interval regression (constant only, like intreg) -------
point = lo == hi


def nll_normal(theta):
    m, ls = theta
    s = math.exp(ls)
    ll = stats.norm.logpdf(lo[point], m, s).sum()
    a = stats.norm.cdf((hi[~point] - m) / s)  # inf upper -> 1
    b = stats.norm.cdf((lo[~point] - m) / s)
    return -(ll + np.log(np.clip(a - b, 1e-300, None)).sum())


r = optimize.minimize(nll_normal, [700, math.log(650)], method="Nelder-Mead",
                      options={"xatol": 1e-6, "fatol": 1e-8, "maxiter": 5000})
out["WTP n"] = len(lo)
out["WTP normal interval regression, mean = median"] = round(r.x[0], 1)
out["WTP normal sigma"] = round(math.exp(r.x[1]), 0)
out["WTP band lower-bound mean"] = round(lo.mean(), 0)
out["WTP band midpoint mean"] = round(mid.mean(), 0)

# --- willingness to pay: lognormal hurdle ---------------------------------------------
zero = point & (lo == 0)
pz = zero.mean()
plo, phi = lo[~zero], hi[~zero]


def nll_lognormal(theta):
    m, ls = theta
    s = math.exp(ls)
    up = np.where(np.isinf(phi), 1.0, stats.norm.cdf((np.log(phi) - m) / s))
    dn = np.where(plo <= 0, 0.0, stats.norm.cdf((np.log(np.maximum(plo, 1e-9)) - m) / s))
    return -np.log(np.clip(up - dn, 1e-300, None)).sum()


r2 = optimize.minimize(nll_lognormal, [6.4, 0.0], method="Nelder-Mead",
                       options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 5000})
mu, sg = r2.x[0], math.exp(r2.x[1])
med_pos, mean_pos = math.exp(mu), math.exp(mu + sg ** 2 / 2)
out["WTP share 'nothing'"] = f"{pz:.1%}"
out["WTP lognormal: median among those willing"] = round(med_pos, 0)
out["WTP lognormal hurdle: unconditional mean"] = round((1 - pz) * mean_pos, 0)
# unconditional median: point where P(0) + (1-pz) * F(x) = 0.5
q = (0.5 - pz) / (1 - pz)
out["WTP lognormal hurdle: unconditional median"] = round(math.exp(mu + sg * stats.norm.ppf(q)), 0)

# --- taka billing --------------------------------------------------------------------
p = lb.notna() & lt.notna()
t = stats.ttest_rel(lt[p], lb[p])
out["likelihood n"] = int(p.sum())
out["mean likelihood baseline vs taka"] = f"{lb[p].mean():.2f} vs {lt[p].mean():.2f}"
out["paired t"] = round(t.statistic, 2)
bb, tb = (lb[p] >= 4), (lt[p] >= 4)
out["likely or very likely, baseline vs taka"] = f"{bb.mean():.1%} vs {tb.mean():.1%}"
n01, n10 = int((~bb & tb).sum()), int((bb & ~tb).sum())
out["McNemar chi2 (no continuity correction)"] = round((n01 - n10) ** 2 / (n01 + n10), 1)
out["raised / lowered likelihood"] = f"{int((lt[p] > lb[p]).sum())} / {int((lt[p] < lb[p]).sum())}"

for k, v in out.items():
    print(f"{k:50s} {v}")
