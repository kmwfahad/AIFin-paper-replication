* ==============================================================================

* STATA DO-FILE: AI FINANCIAL MONETIZATION & WTP EMPIRICAL STUDY

* Dataset: Data Set AIFin.xlsx (500 Respondents)

* Covers All Eight Analyses (1 to 8)

* ==============================================================================

clear all

set more off

capture log close

* ------------------------------------------------------------------------------

* STEP 0: INSTALL REQUIRED PACKAGES (IF NOT ALREADY INSTALLED)

* ------------------------------------------------------------------------------

capture ssc install estout, replace

capture ssc install firthlogit, replace

capture ssc install oparallel, replace

* ------------------------------------------------------------------------------

* STEP 1: IMPORT DATASET & INITIAL CLEANING

* ------------------------------------------------------------------------------

* Set your working directory if needed:

* cd "C:/Users/MD Taufiq/Downloads"

log using "AIFin_Full_Analysis_Log.txt", text replace

* Import raw Excel responses

import excel using "Data Set AIFin.xlsx", sheet("Form responses 1") firstrow clear

* Drop formatted empty rows exported by Google Forms/Excel

drop if missing(Column2) | Column2 == ""

* Drop header artifact row containing questionnaire text

drop in 1

* Rename raw variables to clean identifiers

rename Column3 freq_raw

rename Column6 lang_raw

rename Column7 pays_raw

rename Column8 spend_raw

rename Column9 route_raw

rename Column10 barrier_raw

rename Column11 trigger_raw

rename Column12 lk_base_raw

rename Column13 field_raw

rename Column14 wtp_raw

rename Column15 lk_taka_raw

* ------------------------------------------------------------------------------

* STEP 2: VARIABLE CODING & TRANSFORMATION

* ------------------------------------------------------------------------------

* 1. Paying status indicator (1 = Pays/Shares, 0 = Free only)

gen pays = .

replace pays = 0 if strpos(pays_raw, "No, I use only free") > 0

replace pays = 1 if strpos(pays_raw, "Yes") > 0 | strpos(pays_raw, "share") > 0

label define lbl_pays 0 "Free only" 1 "Pays/Shares"

label values pays lbl_pays

* 2. Daily AI usage indicator (1 = Daily user, 0 = Non-daily)

gen daily_use = 0 if !missing(freq_raw)

replace daily_use = 1 if freq_raw == "Daily"

label define lbl_daily 0 "Non-daily" 1 "Daily user"

label values daily_use lbl_daily

* 3. Interaction Language (1 = English, 2 = Bangla/Voice, 3 = Mixed/Banglish)

gen lang_c = .

replace lang_c = 1 if lang_raw == "English"

replace lang_c = 2 if strpos(lang_raw, "Bangla (Bengali") > 0 | strpos(lang_raw, "Voice") > 0

replace lang_c = 3 if strpos(lang_raw, "Banglish") > 0 | strpos(lang_raw, "mix") > 0

label define lbl_lang 1 "English" 2 "Bangla/Voice" 3 "Mixed/Banglish"

label values lang_c lbl_lang

* 4. Likelihood Scales (1 = Very unlikely to 5 = Very likely)

gen lk_base = .

replace lk_base = 1 if lk_base_raw == "Very Unlikely" | lk_base_raw == "Very unlikely"

replace lk_base = 2 if lk_base_raw == "Unlikely"

replace lk_base = 3 if lk_base_raw == "Neutral"

replace lk_base = 4 if lk_base_raw == "Likely"

replace lk_base = 5 if lk_base_raw == "Very Likely" | lk_base_raw == "Very likely"

gen lk_taka = .

replace lk_taka = 1 if lk_taka_raw == "Very Unlikely" | lk_taka_raw == "Very unlikely"

replace lk_taka = 2 if lk_taka_raw == "Unlikely"

replace lk_taka = 3 if lk_taka_raw == "Neutral" | lk_taka_raw == "Neutral / not sure"

replace lk_taka = 4 if lk_taka_raw == "Likely"

replace lk_taka = 5 if lk_taka_raw == "Very Likely" | lk_taka_raw == "Very likely"

label define lbl_lk 1 "Very unlikely" 2 "Unlikely" 3 "Neutral" 4 "Likely" 5 "Very likely"

label values lk_base lbl_lk

label values lk_taka lbl_lk

* Binary indicators for McNemar's test (1 = Likely/Very likely)

gen lk_base_bin = (lk_base >= 4) if !missing(lk_base)

gen lk_taka_bin = (lk_taka >= 4) if !missing(lk_taka)

* 5. Interval Regression Bounds for WTP (intreg)

gen wtp_lower = .

gen wtp_upper = .

replace wtp_lower = 0 if strpos(wtp_raw, "Nothing") > 0

replace wtp_upper = 0 if strpos(wtp_raw, "Nothing") > 0

replace wtp_lower = 0 if strpos(wtp_raw, "Up to BDT 500") > 0

replace wtp_upper = 500 if strpos(wtp_raw, "Up to BDT 500") > 0

replace wtp_lower = 501 if strpos(wtp_raw, "501 to 1,000") > 0

replace wtp_upper = 1000 if strpos(wtp_raw, "501 to 1,000") > 0

replace wtp_lower = 1001 if strpos(wtp_raw, "1,001 to 2,000") > 0

replace wtp_upper = 2000 if strpos(wtp_raw, "1,001 to 2,000") > 0

replace wtp_lower = 2001 if strpos(wtp_raw, "More than BDT 2,000") > 0

replace wtp_upper = . if strpos(wtp_raw, "More than BDT 2,000") > 0

* 6. Bracket Midpoints for Spend and WTP

gen spend_mid = .

replace spend_mid = 0 if strpos(spend_raw, "BDT 0") > 0

replace spend_mid = 250 if strpos(spend_raw, "Less than BDT 500") > 0

replace spend_mid = 1000 if strpos(spend_raw, "500 to 1,500") > 0

replace spend_mid = 2250 if strpos(spend_raw, "1,501 to 3,000") > 0

replace spend_mid = 3500 if strpos(spend_raw, "More than BDT 3,000") > 0

gen wtp_mid = .

replace wtp_mid = 0 if strpos(wtp_raw, "Nothing") > 0

replace wtp_mid = 250 if strpos(wtp_raw, "Up to BDT 500") > 0

replace wtp_mid = 750 if strpos(wtp_raw, "501 to 1,000") > 0

replace wtp_mid = 1500 if strpos(wtp_raw, "1,001 to 2,000") > 0

replace wtp_mid = 2500 if strpos(wtp_raw, "More than BDT 2,000") > 0

* 7. Categorical Payment Route and Friction Barrier

gen route_c = .

replace route_c = 1 if strpos(route_raw, "bKash") > 0

replace route_c = 2 if strpos(route_raw, "International") > 0

replace route_c = 3 if strpos(route_raw, "Virtual") > 0

replace route_c = 4 if strpos(route_raw, "abroad") > 0

replace route_c = 5 if strpos(route_raw, "employer") > 0

replace route_c = 6 if route_raw == "Other"

label define lbl_route 1 "MFS Reseller (bKash/Nagad)" 2 "Dual-Currency Card" 3 "Virtual USD Card" 4 "Abroad Contact" 5 "Employer Account" 6 "Other"

label values route_c lbl_route

gen barrier_c = .

replace barrier_c = 1 if strpos(barrier_raw, "price is too high") > 0

replace barrier_c = 2 if strpos(barrier_raw, "free version is good enough") > 0

replace barrier_c = 3 if strpos(barrier_raw, "international card") > 0

replace barrier_c = 4 if strpos(barrier_raw, "unsure whether") > 0

replace barrier_c = 5 if strpos(barrier_raw, "Bank charges") > 0

replace barrier_c = 6 if barrier_raw == "Other"

label define lbl_barr 1 "Price Too High" 2 "Free Version Sufficient" 3 "Card/Dollar Limit Issues" 4 "Uncertain Value" 5 "VAT/Bank Charges" 6 "Other"

label values barrier_c lbl_barr

* 8. Contradictory Data Flag (for Robustness checks)

gen flag_inconsistent = 0 if !missing(pays) & !missing(spend_mid)

replace flag_inconsistent = 1 if (pays == 0 & spend_mid > 0) | (pays == 1 & spend_mid == 0)

* ==============================================================================

* ANALYSIS 1: PROFILE & FISHER'S EXACT TEST

* ==============================================================================

tabulate lang_c pays, row exact

tabulate daily_use pays, row exact

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 1: Respondent Profile & Fisher's Exact Test")

putdocx table t1_lang = etable, title("Cross-Tab: Language by Payment Status")

putdocx save "Analysis1_Profile_Tables.docx", replace

* ==============================================================================

* ANALYSIS 2: PAYMENT FRICTION & BAR CHART

* ==============================================================================

tabulate route_c barrier_c, V

* Grouped horizontal bar chart

graph hbar (percent), over(barrier_c, label(labsize(vsmall))) ///

over(route_c, label(labsize(small))) ///

title("Payment Friction: Primary Barrier by Payment Route", size(medium)) ///

ytitle("Percentage of Respondents (%)", size(small)) ///

blabel(bar, format(%3.0f) size(tiny))

graph export "figure_payment_friction.png", as(png) width(2400) replace

* ==============================================================================

* ANALYSIS 3: THE TAKA EFFECT

* ==============================================================================

ttest lk_taka == lk_base

signrank lk_taka = lk_base

mcc lk_taka_bin lk_base_bin

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 3: Taka Effect on Subscription Likelihood")

putdocx table t3_mcc = etable, title("McNemar & Paired Comparative Tests")

putdocx save "Analysis3_Taka_Effect.docx", replace

* ==============================================================================

* ANALYSIS 4: WTP REGRESSION & TASK PURCHASING POWER

* ==============================================================================

intreg wtp_lower wtp_upper i.lang_c daily_use

* Extract median constant

qui intreg wtp_lower wtp_upper

matrix b_wtp = e(b)

scalar median_wtp = b_wtp[1,1]

scalar cost_task1 = 0.04

scalar cost_task2 = 0.89

scalar tasks_low = median_wtp / cost_task1

scalar tasks_high = median_wtp / cost_task2

di as text "Estimated Latent Median WTP: BDT " as result %8.2f median_wtp

di as text "Tasks purchased at BDT 0.04: " as result %10.0f tasks_low

di as text "Tasks purchased at BDT 0.89: " as result %10.0f tasks_high

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 4: Willingness to Pay Interval Regression")

putdocx table t4_reg = etable, title("Maximum Likelihood Interval Regression (intreg)")

putdocx save "Analysis4_WTP_Regression.docx", replace

* ==============================================================================

* ANALYSIS 5: STATED WTP AGAINST ACTUAL SPEND

* ==============================================================================

ttest wtp_mid == spend_mid

signrank wtp_mid = spend_mid

tabstat wtp_mid spend_mid, by(pays) stat(mean p50 sd n) columns(statistics)

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 5: Stated WTP vs Actual Spend")

putdocx table t5_sum = etable, title("Mean and Median Spend vs Stated WTP")

putdocx save "Analysis5_WTP_vs_Spend.docx", replace

* ==============================================================================

* ANALYSIS 6: WHO PAYS (LOGIT, MARGINS, ROC, & FIRTH LOGIT)

* ==============================================================================

* 1. Binary Logistic Regression with Odds Ratios

logit pays i.lang_c daily_use, or

estat classification

lroc

* 2. Average Marginal Effects

margins, dydx(*)

* 3. Firth penalized logit

tabulate lang_c, gen(d_lang)

firthlogit pays d_lang2 d_lang3 daily_use, or

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 6: Determinants of Paying (Logit & Firth)")

putdocx table t6_logit = etable, title("Binary Logit Regression Models")

putdocx save "Analysis6_Who_Pays.docx", replace

* ==============================================================================

* ANALYSIS 7: LIKELIHOOD TO PAY (ORDERED LOGIT & OPARALLEL)

* ==============================================================================

* 1. Non-robust ordered logit for parallel-lines test

ologit lk_taka i.lang_c daily_use

oparallel

* 2. Robust ordered logit reporting Proportional Odds Ratios

ologit lk_taka i.lang_c daily_use, or vce(robust)

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Analysis 7: Likelihood to Pay (Ordered Logit)")

putdocx table t7_ologit = etable, title("Ordered Logistic Regression with Robust SE")

putdocx save "Analysis7_Likelihood_to_Pay.docx", replace

* ==============================================================================

* ANALYSIS 8: ROBUSTNESS CHECKS & BOOTSTRAPPING

* ==============================================================================

estimates clear

* Model 1: WTP Interval Regression on clean sample

intreg wtp_lower wtp_upper i.lang_c daily_use if flag_inconsistent == 0

estimates store WTP_Clean

* Model 2: Logit on clean sample

logit pays i.lang_c daily_use if flag_inconsistent == 0

estimates store Logit_Clean

* Model 3: Logit with 1,000 Bootstrap Resamples

bootstrap, reps(1000) seed(12345): logit pays i.lang_c daily_use

estimates store Logit_Boot

* Export side-by-side table to RTF (opens directly in Word)

esttab WTP_Clean Logit_Clean Logit_Boot using "table_robustness_models.rtf", ///

replace b(%9.3f) se(%9.3f) star(* 0.10 ** 0.05 *** 0.01) ///

title("Table 8: Robustness Checks and Bootstrap Re-estimations") ///

mtitle("Intreg (Clean)" "Logit (Clean)" "Logit (1000 Bootstraps)") ///

scalars(N ll r2_p)

* Alternative Word .docx export

putdocx clear

putdocx begin

putdocx paragraph, style(Heading1)

putdocx text ("Table 8: Robustness Checks and Bootstrap Re-estimations")

putdocx table tab_rob = etable, title("Side-by-Side Model Estimates")

putdocx save "table_robustness_models.docx", replace

* ------------------------------------------------------------------------------

* STEP 9: SAVE FINAL CLEANED DATASET & CLOSE LOG

* ------------------------------------------------------------------------------

compress

save "AIFin_Cleaned_Dataset.dta", replace

capture log close

di as text _newline "=== ALL EIGHT ANALYSES COMPLETED SUCCESSFULLY ==="
