# Cloud API or own machine? Replication files

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24824629.svg)](https://doi.org/10.5281/zenodo.24824629)

Data, scripts and outputs for the paper *"Cloud API or own machine? The cost of AI at a fixed quality bar in Bangladesh and a two-track subsidy framework"* (manuscript in preparation, December 2026).

The model benchmark and the earlier four-option cost model are in a separate repository, [33sakib33/AI_FIN](https://github.com/33sakib33/AI_FIN) (`model_c_rtx3080ti_benchmark`). This repository holds what the paper's tables and figures are computed from.

## Contents

```
cost/
  options_costs.xlsx / options_costs.csv   every option x task x monthly volume (prices of 9-10 Nov 2026)
  Lowest-cost_model_above_a_quality_bar_API_or_own_machine.docx
                                            cost file: machine tiers, API prices, token sizes, scores,
                                            evidence grades and the source of every number
  cost_model/                               the cost model that computes options_costs.csv and the cost file's tables
                                            (data.py inputs, engine.py formulas, tasks.py tasks, refs.py sources,
                                            build.py runs it, assemble.py fills template.md)
  research_notes/                           notes behind every input: listings, URLs and checks (files A-H, C2, B3,
                                            V1 price check, V2 score check)
  scripts/paper_numbers.py                  Table 2 outcome split and the +55% loan-and-repairs add-back (Table 6)
  scripts/derived_figures.py                per-user API cost (Table 4), paying users per T3 site, tariff
                                            effect, pooling arithmetic (Table 8) and Figure 1
  outputs/paper_task_summary.csv            output of paper_numbers.py
figures/
  fig1_both_routes_pass.png                 Figure 1
survey/
  data/Data Set AIFin.xlsx                  the 500 analysed responses, as read by the Stata do-file
  data/AIFin_survey_responses_n500.csv      the same 500 responses with a respondent_id and short column names
  data/AIFin_survey_codebook.csv            column names, full question text and answer options
  stata/AIFin_analysis.do                   Stata 17 do-file (text extracted from STATA_DO_original.docx)
  stata/AIFin_Analysis_Log.txt              log of the run behind the reported survey results
  outputs/                                  Word and RTF tables written by the do-file
  docs/Survey_sampling_methodology.docx     screening and stratified selection of the 500 responses
```

## Reproducing the results

The cost model (Python 3.10+, standard library only):

```
python cost/cost_model/build.py      # writes cost/cost_model/out/options_costs.csv, tiers.json, fragments.json
python cost/cost_model/assemble.py   # writes cost/cost_model/out/lowest_cost_model_by_task.md (text of the cost file)
```

The regenerated `options_costs.csv` matches `cost/options_costs.csv` row for row (940 rows; checked 4 Dec 2026).

Paper figures derived from it (needs `pandas` and `matplotlib`):

```
cd cost
python scripts/paper_numbers.py options_costs.csv     # writes paper_task_summary.csv
python scripts/derived_figures.py options_costs.csv   # prints Tables 4 and 8 inputs, writes fig1_both_routes_pass.png
```

Survey figures (Stata 17): copy `survey/data/Data Set AIFin.xlsx` into the working directory and run `survey/stata/AIFin_analysis.do`. The do-file installs `estout`, `firthlogit` and `oparallel` from SSC.

## Notes

- All costs use the cost file's basis: hardware spread over 36 months plus electricity at Tk 15.36 per kWh, Tk 123.75 per US$. Loan interest and repairs are added only in the sensitivity test (+55% on the hardware line). Staff, backup power and import mark-up are not costed.
- Two inputs used in the paper are derived rather than stated in the cost file: about 400,000 Bangla chat turns a month per T3 machine (half the English capacity) and 18% payment friction (15% VAT plus a 3% currency spread).
- Nothing in `options_costs.csv` is simulated. Prices, power figures, speeds and quality scores come from the published sources listed in the cost file, and each cost per 1,000 tasks is deterministic arithmetic on those inputs (cost file, Section 3.3): machine price / 36 + electricity, one more machine each time a machine passes 70% busy, and the cheapest tier at each volume. `cost/cost_model` carries out that arithmetic. Its only change from the authors' working copy is that file paths are relative to the script folder instead of fixed paths.
- The log shows that some `putdocx` caption lines, the `label define` continuation lines and one `intreg` line failed in the recorded run. The reported estimates come from the commands that ran; check these lines before re-running.
- The survey was anonymous: no names, contact details or payment details were collected. Respondents consented to the use of their answers for research.
- Licence: code under the MIT License (`LICENSE`); data, documents and figures under CC BY 4.0 (`LICENSE-data`).

## Authors

Nazmus Sakib Ahmed (BRAC University), K M Wahiduzzaman Fahad (BRAC University), Nabib Arafah Tamim (University of Dhaka) and MD Toufiq (University of Dhaka). To cite, use the "Cite this repository" button, `CITATION.cff`, or the archived version: https://doi.org/10.5281/zenodo.24824629 (v1.0.1).
