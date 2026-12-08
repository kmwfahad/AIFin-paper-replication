# Cloud API or own machine? Replication files

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24980528.svg)](https://doi.org/10.5281/zenodo.24980528)

Data, scripts and outputs for the paper *"Cloud API or own machine? The cost of AI at a fixed quality bar in Bangladesh and a two-track subsidy framework"* (manuscript in preparation, December 2026).

The paper rests on two repositories. This one holds everything the paper's tables and figures are computed from. The second, Nazmus Sakib Ahmed's [33sakib33/AI_FIN](https://github.com/33sakib33/AI_FIN), holds the model benchmark (`model_c_rtx3080ti_benchmark`) and the earlier four-option cost model from which the task list and machine tiers were developed; it documents how the inputs were built but is not needed to reproduce the reported numbers.

## Contents

```
cost/
  options_costs.csv / options_costs.xlsx   every option x task x monthly volume (prices of 9-10 Nov 2026)
  Lowest-cost_model_above_a_quality_bar_API_or_own_machine.docx
                                            cost file: machine tiers, API prices, token sizes, scores,
                                            evidence grades and the source of every number
  cost_model/                               the cost model that computes options_costs.csv and the cost file's tables
                                            (data.py inputs, engine.py formulas, tasks.py tasks, refs.py sources,
                                            build.py runs it, assemble.py fills template.md)
  research_notes/                           notes behind every input: listings, URLs and checks (files A-H, C2, B3,
                                            V1 price check, V2 score check, V3 check that their corrections
                                            are in the cost data)
  cost_model/review_fixes.py                scenario figures added in revision: staff cost and fine-tuning
                                            break-evens, T3 speed x API price grid, Bangla score interval,
                                            pooling overhead (Sections 4.3 and 4.4)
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
  stata/AIFin_analysis.do                   Stata 17 do-file (run this one)
  stata/STATA_DO_original.docx              the authors' original copy of the same code, as a Word file
  stata/AIFin_Analysis_Log.txt              log of the run behind the reported survey results
  outputs/                                  Word and RTF tables written by the do-file
  docs/Survey_sampling_methodology.docx     screening and stratified selection of the 500 responses
  python/check_survey_numbers.py            independent Python check of the main survey figures, plus the
                                            lognormal and lower-bound willingness-to-pay estimates
  python/check_survey_numbers_output.txt    its output
docs/
  scopus_search_log.md                      Scopus strings, counts and screening record (Section 2)
```

## Reproducing the results

The cost model (Python 3.10+, standard library only):

```
python cost/cost_model/build.py      # writes cost/cost_model/out/options_costs.csv, tiers.json, fragments.json
python cost/cost_model/assemble.py   # writes cost/cost_model/out/lowest_cost_model_by_task.md (text of the cost file)
```

The regenerated `options_costs.csv` is numerically identical to `cost/options_costs.csv`: same 940 rows and columns, every number and label equal. The two files are not byte-identical, because number formatting differs in some rows (checked 8 Dec 2026).

Scenario figures added in revision:

```
cd cost/cost_model
python review_fixes.py               # prints the staff-cost, fine-tuning, T3-speed, interval and pooling-overhead figures
```

Paper figures derived from it (needs `pandas` and `matplotlib`):

```
cd cost
python scripts/paper_numbers.py options_costs.csv     # writes paper_task_summary.csv
python scripts/derived_figures.py options_costs.csv   # prints Tables 4 and 8 inputs, writes fig1_both_routes_pass.png
```

Survey figures (Stata 17): copy `survey/data/Data Set AIFin.xlsx` into the working directory and run `survey/stata/AIFin_analysis.do`. The do-file installs `estout`, `firthlogit` and `oparallel` from SSC.

Without Stata, `python survey/python/check_survey_numbers.py` (needs `pandas`, `numpy` and `scipy`) reproduces the main survey figures from the CSV: payer share, mean spending, the interval-regression willingness to pay (Tk 703), the taka-billing tests (paired t = 13.92, McNemar chi2 = 56.0) and the paired spend-versus-WTP test (t = 10.95), and adds the lognormal and lower-bound estimates reported in Section 4.2.

## Notes

- All costs use the cost file's basis: hardware spread over 36 months plus electricity at Tk 15.36 per kWh, Tk 123.75 per US$. Loan interest and repairs are added only in the sensitivity test (+55% on the hardware line). Staff time and fine-tuning are tested only as scenarios (`review_fixes.py`); backup power and import mark-up are not costed.
- Two inputs used in the paper are derived rather than stated in the cost file: about 400,000 Bangla chat turns a month per T3 machine (half the English capacity) and 18% payment friction (15% VAT plus a 3% currency spread).
- Nothing in `options_costs.csv` is simulated. Prices, power figures, speeds and quality scores come from the published sources listed in the cost file, and each cost per 1,000 tasks is deterministic arithmetic on those inputs (cost file, Section 3.3): machine price / 36 + electricity, one more machine each time a machine passes 70% busy, and the cheapest tier at each volume. `cost/cost_model` carries out that arithmetic. Its only change from the authors' working copy is that file paths are relative to the script folder instead of fixed paths.
- The log shows that some `putdocx` caption lines, the `label define` continuation lines and one `intreg` line failed in the recorded run. The reported estimates come from the commands that ran, and the Python check above reproduces them; check these lines before re-running in Stata.
- The survey was anonymous: no names, contact details or payment details were collected. Respondents consented to the use of their answers for research.
- Licence: code under the MIT License (`LICENSE`); data, documents and figures under CC BY 4.0 (`LICENSE-data`).

## Authors

Nazmus Sakib Ahmed (BRAC University), K M Wahiduzzaman Fahad (BRAC University), Nabib Arafah Tamim (University of Dhaka) and MD Toufiq (University of Dhaka). To cite, use the "Cite this repository" button, `CITATION.cff`, or the archived version: https://doi.org/10.5281/zenodo.24980528 (v1.1.0; v1.0.1 is https://doi.org/10.5281/zenodo.24824629).
