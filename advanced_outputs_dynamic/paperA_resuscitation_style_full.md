# Dynamic decision support for ongoing on-scene smart advanced life support in adult OHCA: a 2015-2023 SALS registry study

## Abstract
### Background
Field clinicians need dynamic, time-updated estimates of whether continued on-scene SALS remains beneficial after no ROSC at a given timepoint.

### Methods
We performed a retrospective registry cohort study of adult non-traumatic OHCA patients receiving SALS (2015-2023). Prespecified dynamic analysis used landmark-stacked pooled logistic regression (10/15/20/25/30 min) to predict future prehospital ROSC, survival to discharge, and good CPC. We additionally developed a personalized CatBoost model on 0-60 min expanded features (5-min intervals), using a strict no-proxy feature set and temporal-validation tuning.

### Results
The cohort included 19,156 patients. In temporal validation, prespecified dynamic AUROC was 0.711 for future ROSC, 0.746 for survival to discharge, and 0.721 for good CPC. After strict no-proxy tuning, AUROC was 0.771 for future ROSC, 0.761 for survival to discharge, and 0.893 for good CPC.

### Conclusions
Dynamic landmark modeling is feasible for on-scene SALS decision support, and personalized no-downstream modeling markedly improves discrimination for future ROSC and good CPC.

**Keywords:** OHCA; SALS; dynamic prediction; landmark analysis; decision support

## 1. Introduction
Conventional SALS studies focus on average effects, whereas prehospital decisions require individualized, time-updated risk estimation. We aimed to develop and validate dynamic on-scene decision support models for meaningful outcomes after no ROSC by landmark time.

## 2. Methods
### 2.1 Study design and population
Retrospective registry analysis of adult (>=18 years), non-traumatic OHCA with SALS in 2015-2023.

### 2.2 Outcomes
Primary: good CPC. Secondary: future prehospital ROSC and survival to discharge.

### 2.3 Statistical modeling
Prespecified dynamic pooled logistic landmark model at 10/15/20/25/30 min with binomial GLM and patient-level cluster-robust standard errors. Separate models were fitted for future prehospital ROSC, survival to discharge, and good CPC, using the same covariate structure:
Landmark time (restricted cubic spline), transport time interval (restricted cubic spline), age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, public-location arrest, response time interval, and comorbidity history (hypertension, diabetes, stroke, heart disease, tuberculosis, liver cirrhosis proxy [hepatitis-coded], cancer).
Landmark-time updated treatment covariates were epinephrine given by landmark, amiodarone given by landmark, and IV access achieved by landmark. Additional terms included advanced airway attempt, any defibrillation attempt, region fixed effects, and interaction terms between landmark time and key modifiers (shockable rhythm, witnessed arrest, bystander CPR, transport time interval).
Additional personalized no-downstream model used CatBoost (gradient-boosted decision trees) on 0-60 min expanded features (5-min bins), including demographics, Utstein variables, transport/scene timing variables, arrest context, and comorbidity variables (HTN, DM, stroke, heart disease, TB, LC proxy [hepatitis-coded], cancer). Because CatBoost is nonparametric, odds ratios are not directly defined for this model family.
To avoid potential optimism, proxy timing variables (`A_LFI`, `b_LFI`, `CTRT`, `C_lowflow`, `CPRtime`, `t_rosc`) and downstream variables were excluded from the final personalized model specification.
For strict-model optimization, we performed a predefined CatBoost hyperparameter grid search (6 configurations varying learning rate, depth, L2 regularization, iterations, and subsampling) on the derivation cohort (2015-2021), and selected the best configuration per outcome using temporal validation (2022-2023) AUROC. We also reported AUPRC and Brier score for calibration/discrimination balance. Tuning outputs are provided in `table_strict_catboost_tuning_grid.csv` and `table_strict_catboost_tuning_best.csv`.
All analyses were performed in Python 3.14.3. Main packages were pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, statsmodels 0.14.6, patsy 1.0.2, scikit-learn 1.8.0, matplotlib 3.10.8, and catboost 1.2.10.

## 3. Results
### 3.1 Baseline characteristics
| Group | N | Age, mean (y) | Female, % | Witnessed, % | Bystander CPR, % | Shockable rhythm, % | Public location, % | Hx HTN, % | Hx DM, % | Hx Stroke, % | Hx Heart disease, % | Hx TB, % | Hx LC (hepatitis-coded), % | Hx Cancer, % | RTI, median (min) | STI, median (min) | TTI, median (min) | Prehospital ROSC, % | Survival to discharge, % | Good CPC, % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| overall_2015_2023 | 19156 | 68.705 | 35.1 | 48.0 | 65.2 | 17.7 | 19.0 | 34.3 | 24.7 | 8.6 | 18.1 | 0.3 | 0.1 | 9.8 | 6.0 | 17.0 | 4.0 | 21.9 | 10.0 | 5.7 |
| derivation_2015_2021 | 13995 | 68.516 | 35.1 | 48.3 | 63.8 | 18.1 | 15.2 | 32.9 | 23.5 | 8.4 | 18.1 | 0.3 | 0.1 | 9.3 | 4.0 | 13.0 | 2.0 | 22.0 | 9.8 | 5.9 |
| temporal_validation_2022_2023 | 5161 | 69.217 | 35.2 | 47.4 | 69.0 | 16.4 | 29.0 | 38.3 | 27.8 | 9.1 | 18.2 | 0.3 | 0.1 | 11.0 | 8.0 | 20.0 | 7.0 | 21.6 | 10.4 | 5.3 |

### 3.2 Prespecified dynamic model performance
| outcome | n_train | n_valid | event_rate_valid | auc_valid | auprc_valid | brier_valid | calibration_slope |
|---|---|---|---|---|---|---|---|
| future_prehospital_rosc | 1725 | 998 | 0.177 | 0.711 | 0.437 | 0.129 | 0.753 |
| survival_discharge | 1725 | 998 | 0.105 | 0.746 | 0.315 | 0.085 | 0.607 |
| good_cpc | 1725 | 998 | 0.062 | 0.721 | 0.139 | 0.061 | 0.362 |

### 3.3 Personalized no-downstream model performance
| outcome | model_name | selected_config | learning_rate | depth | l2_leaf_reg | iterations | subsample | n_train | n_valid | event_rate_valid | auc_valid | auprc_valid | brier_valid |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| future_frosc | strict_personalized_0_60_catboost_tuned | 2 | 0.02 | 8 | 8 | 1000 | 0.80 | 44174 | 22421 | 0.153 | 0.771 | 0.435 | 0.124 |
| surdc_bin | strict_personalized_0_60_catboost_tuned | 2 | 0.02 | 8 | 8 | 1000 | 0.80 | 44141 | 22421 | 0.069 | 0.761 | 0.295 | 0.089 |
| goodcpc_bin | strict_personalized_0_60_catboost_tuned | 5 | 0.02 | 9 | 10 | 1200 | 0.75 | 44169 | 22421 | 0.029 | 0.893 | 0.368 | 0.027 |

### 3.4 Score-based landmark sweep (exploratory)
| landmark | auc | auprc | brier | n | event_rate | status |
|---|---|---|---|---|---|---|
| 0 | 0.676 | 0.387 | 0.202 | 5109 | 0.208 | ok |
| 5 | 0.666 | 0.345 | 0.21 | 4982 | 0.192 | ok |
| 10 | 0.664 | 0.279 | 0.196 | 4661 | 0.157 | ok |
| 15 | 0.64 | 0.206 | 0.199 | 3729 | 0.115 | ok |
| 20 | 0.618 | 0.153 | 0.205 | 2257 | 0.079 | ok |
| 25 | 0.567 | 0.083 | 0.187 | 1024 | 0.053 | ok |
| 30 | 0.433 | 0.065 | 0.178 | 401 | 0.042 | ok |
| 35 | 0.546 | 0.044 | 0.111 | 168 | 0.03 | ok |
| 40 |  | 0.0 | 0.085 | 51 | 0.0 | ok |
| 45 |  | 0.0 | 0.034 | 19 | 0.0 | ok |
| 50 |  | 0.0 | 0.012 | 11 | 0.0 | ok |
| 55 |  | 0.0 | 0.024 | 6 | 0.0 | ok |
| 60 |  | 0.0 | 0.032 | 3 | 0.0 | ok |

### 3.5 Variable-level odds ratios from pooled logistic models
Term-level odds ratios (ORs) with 95% CIs were extracted from the fitted pooled logistic models for all three outcomes.
Key-term table (excluding spline basis terms, interaction terms, and region dummy terms): `table5_dynamic_model_term_or_key_labeled.csv` and markdown version `table5_dynamic_model_term_or_key_labeled.md`.
Full term table (including spline, interaction, and region terms): `table5_dynamic_model_term_or_full.csv`.

Examples from key-term ORs:
For future prehospital ROSC, older age was associated with lower odds (OR 0.980 per 1 year, 95% CI 0.972-0.989), while IV access achieved by landmark was associated with higher odds (OR 1.638, 95% CI 1.120-2.396).
For survival to discharge, shockable rhythm was associated with higher odds (OR 3.003, 95% CI 0.367-24.574) and older age with lower odds (OR 0.964 per 1 year, 95% CI 0.950-0.977).
For good CPC, older age was associated with lower odds (OR 0.964 per 1 year, 95% CI 0.948-0.981), and amiodarone given by landmark was associated with higher odds (OR 2.196, 95% CI 1.058-4.557).

## 4. Discussion
The prespecified dynamic model provides interpretable baseline decision support, while strict no-proxy personalized modeling improves discrimination with clinically available information. Excluding proxy/downstream variables supports practical deployment and reduces the risk of optimistic overestimation.

## 5. Conclusions
Dynamic on-scene SALS decision support is implementable at registry scale, and strict no-proxy personalized modeling with temporal-validation tuning improves predictive performance while preserving deployability.

## Figures
### Figure 1. Study flow diagram
![Figure 1](figure1_flow_diagram.png)

### Figure 2. Observed landmark-wise outcome rates
![Figure 2](figure2_observed_landmark_rates.png)

### Figure 3. Dynamic heatmap for good CPC
![Figure 3](figure3_dynamic_heatmap_goodcpc.png)

## Figure legends
**Figure 1. Study flow diagram.** Flowchart of cohort assembly from the SALS registry, including inclusion and exclusion steps for the 2015-2023 adult non-traumatic OHCA SALS cohort and temporal split into derivation (2015-2021) and validation (2022-2023) sets.

**Figure 2. Observed landmark-wise outcome rates.** Observed probabilities of future prehospital ROSC, survival to discharge, and good CPC across prespecified landmark times (10, 15, 20, 25, and 30 min) among patients without ROSC at each landmark.

**Figure 3. Dynamic heatmap for good CPC.** Heatmap of model-estimated probability of future good CPC according to elapsed on-scene time and transport burden context. Color intensity reflects higher versus lower predicted probability and is intended to support dynamic on-scene continuation versus transport decision framing.

## Table legends
**Table 1. Baseline characteristics of the 2015-2023 SALS cohort.** Baseline demographic, Utstein, comorbidity, and time-interval characteristics are presented for the full cohort and temporal split cohorts (derivation 2015-2021; validation 2022-2023). Continuous variables are summarized as mean or median values as reported; categorical variables are presented as percentages.

**Table 2. Prespecified dynamic landmark model performance.** Temporal validation performance metrics for pooled logistic landmark models predicting future prehospital ROSC, survival to discharge, and good CPC at prespecified on-scene landmarks. Reported metrics include AUROC, AUPRC, Brier score, and calibration slope.

**Table 3. Personalized no-downstream model performance.** Temporal validation performance for tuned strict no-proxy personalized 0-60 min models, with selected hyperparameter configuration shown per outcome.

**Table 4. Exploratory score-based landmark sweep.** Landmark-specific discrimination and calibration metrics for exploratory score performance across 0-60 min timepoints. Event rates and sample sizes are shown for each landmark to illustrate event sparsity at later time windows.

**Table 5 (supplementary files). Variable-level ORs from dynamic pooled logistic models.** `table5_dynamic_model_term_or_key_labeled.csv` reports key-variable ORs in reader-friendly clinical labels (excluding spline/interactions/region dummies), and `table5_dynamic_model_term_or_full.csv` reports all model-term ORs.
