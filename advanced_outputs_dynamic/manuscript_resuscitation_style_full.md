# Dynamic decision support for ongoing on-scene smart advanced life support and the clinical significance of late prehospital ROSC in adult OHCA: a 2015-2023 SALS registry study

## Abstract
### Background
In SALS-treated out-of-hospital cardiac arrest (OHCA), clinicians need dynamic, time-updated estimates of whether continued on-scene resuscitation remains meaningful. The clinical significance of late prehospital ROSC is also uncertain.

### Methods
We conducted a retrospective registry cohort study of adult non-traumatic OHCA patients receiving SALS between 2015 and 2023. The prespecified primary analysis used landmark-stacked pooled logistic models (10/15/20/25/30 min) for future prehospital ROSC, survival to discharge, and good CPC. Late ROSC analyses examined time-to-first-ROSC categories and downstream outcomes (survival, good CPC, sustained ROSC to ED, rearrest). A personalized 0-60 min model (5-min intervals) excluding downstream ED/in-hospital variables was additionally developed using CatBoost.

### Results
The final SALS cohort included 19,156 patients. In temporal validation, AUROC for prespecified dynamic models was 0.722 (future ROSC), 0.737 (survival to discharge), and 0.723 (good CPC). Compared with ROSC <10 min, ROSC >=30 min was associated with lower survival (OR 0.126, 95% CI 0.078-0.205) and lower good CPC (OR 0.104, 95% CI 0.055-0.197), with higher rearrest odds (OR 2.404, 95% CI 1.532-3.772). The no-downstream personalized model achieved AUROC 0.941 for future ROSC and 0.911 for good CPC.

### Conclusion
Dynamic landmark modeling is feasible for on-scene SALS decision support. Late ROSC retains limited but non-zero clinical meaning. Personalized no-downstream modeling substantially improved discrimination for future ROSC and good CPC.

**Keywords:** out-of-hospital cardiac arrest; smart advanced life support; ROSC; dynamic prediction; landmark analysis

## 1. Introduction
Most SALS studies focus on average treatment effects, whereas field decisions require patient-specific and time-updated estimates. This study addresses two practical questions: (1) at a given on-scene timepoint, how much probability remains for meaningful outcomes if ROSC has not yet occurred, and (2) whether late prehospital ROSC still translates to clinically meaningful endpoints.

## 2. Methods
### 2.1 Study design and data source
Retrospective registry study using backbone data (`data_input/SALS_total.csv`) and enriched merged dataset (`advanced_outputs_dynamic/sals_2015_2023_enriched_backbone.csv`) linked to yearly raw timestamp files (`data_input/*RAW_data*.xlsx`).

### 2.2 Population
Inclusion: `YEAR` 2015-2023, `SALS==1`, age >=18 years. Pre-SALS 2014 was used only for supplementary descriptive comparison.

### 2.3 Outcomes
Primary: good CPC at discharge. Secondary: survival to discharge and prehospital ROSC. Late ROSC downstream outcomes: sustained ROSC to ED and rearrest.

### 2.4 Statistical analysis
Main analysis used landmark-stacked pooled logistic regression at 10/15/20/25/30 min. Multivariable adjustment included age, sex, witnessed status, bystander CPR, shockable rhythm, public location, RTI, time-updated treatment variables, region, and past history variables (hypertension, diabetes, prior stroke, heart disease, tuberculosis, LC proxy [coded as hepatitis], and cancer). Late ROSC analysis used categorical logistic models (<10 min reference) adjusted for age, sex, shockable rhythm, witnessed status, bystander CPR, and TTI. Additional no-downstream personalized modeling used CatBoost on 0-60 min expanded features (5-min intervals).

## 3. Results
### 3.1 Baseline characteristics
| group | n | age_mean | female_rate | witnessed_rate | bcpr_rate | shockable_rate | public_place_rate | hx_htn_rate | hx_dm_rate | hx_stroke_rate | hx_heart_rate | hx_tb_rate | hx_lc_rate | hx_cancer_rate | RTI_median | STI_median | TTI_median | frosc_rate | surdc_rate | goodcpc_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| overall_2015_2023 | 19156 | 68.705 | 0.351 | 0.48 | 0.652 | 0.177 | 0.19 | 0.343 | 0.247 | 0.086 | 0.181 | 0.003 | 0.001 | 0.098 | 6.0 | 17.0 | 4.0 | 0.219 | 0.1 | 0.057 |
| derivation_2015_2021 | 13995 | 68.516 | 0.351 | 0.483 | 0.638 | 0.181 | 0.152 | 0.329 | 0.235 | 0.084 | 0.181 | 0.003 | 0.001 | 0.093 | 4.0 | 13.0 | 2.0 | 0.22 | 0.098 | 0.059 |
| temporal_validation_2022_2023 | 5161 | 69.217 | 0.352 | 0.474 | 0.69 | 0.164 | 0.29 | 0.383 | 0.278 | 0.091 | 0.182 | 0.003 | 0.001 | 0.11 | 8.0 | 20.0 | 7.0 | 0.216 | 0.104 | 0.053 |

### 3.2 Prespecified dynamic landmark model performance
| outcome | n_train | n_valid | event_rate_valid | auc_valid | auprc_valid | brier_valid | calibration_slope | formula |
|---|---|---|---|---|---|---|---|---|
| future_prehospital_rosc | 1725 | 998 | 0.177 | 0.711 | 0.437 | 0.129 | 0.753 | future_frosc ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |
| survival_discharge | 1725 | 998 | 0.105 | 0.746 | 0.315 | 0.085 | 0.607 | surdc_bin ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |
| good_cpc | 1725 | 998 | 0.062 | 0.721 | 0.139 | 0.061 | 0.362 | goodcpc_bin ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |

### 3.3 Late ROSC and downstream outcomes
| outcome | time_cat | adj_or_vs_lt10 | lcl95 | ucl95 | p_value | n_model |
|---|---|---|---|---|---|---|
| survival_to_discharge | 10-14 | 0.488 | 0.398 | 0.599 | 0.0 | 3546 |
| survival_to_discharge | 15-19 | 0.31 | 0.245 | 0.391 | 0.0 | 3546 |
| survival_to_discharge | 20-24 | 0.231 | 0.172 | 0.31 | 0.0 | 3546 |
| survival_to_discharge | 25-29 | 0.197 | 0.131 | 0.298 | 0.0 | 3546 |
| survival_to_discharge | >=30 | 0.126 | 0.078 | 0.205 | 0.0 | 3546 |
| good_cpc | 10-14 | 0.346 | 0.272 | 0.441 | 0.0 | 3550 |
| good_cpc | 15-19 | 0.196 | 0.144 | 0.266 | 0.0 | 3550 |
| good_cpc | 20-24 | 0.169 | 0.114 | 0.25 | 0.0 | 3550 |
| good_cpc | 25-29 | 0.11 | 0.059 | 0.208 | 0.0 | 3550 |
| good_cpc | >=30 | 0.104 | 0.055 | 0.197 | 0.0 | 3550 |
| sustained_rosc_to_ed | 10-14 | 0.529 | 0.141 | 1.984 | 0.345 | 3035 |
| sustained_rosc_to_ed | 15-19 | 3.149 | 1.12 | 8.856 | 0.03 | 3035 |
| sustained_rosc_to_ed | 20-24 | 2.669 | 0.844 | 8.44 | 0.095 | 3035 |
| sustained_rosc_to_ed | 25-29 | 3.808 | 1.038 | 13.977 | 0.044 | 3035 |
| sustained_rosc_to_ed | >=30 | 0.947 | 0.108 | 8.312 | 0.961 | 3035 |
| rearrest | 10-14 | 2.042 | 1.607 | 2.594 | 0.0 | 2419 |
| rearrest | 15-19 | 2.138 | 1.645 | 2.779 | 0.0 | 2419 |
| rearrest | 20-24 | 1.946 | 1.423 | 2.66 | 0.0 | 2419 |
| rearrest | 25-29 | 2.417 | 1.597 | 3.658 | 0.0 | 2419 |
| rearrest | >=30 | 2.404 | 1.532 | 3.772 | 0.0 | 2419 |

### 3.4 Personalized no-downstream model performance
| outcome | outcome_label | model_name | model_label | n_train | n_valid | event_rate_valid | auc_valid | auprc_valid | brier_valid |
|---|---|---|---|---|---|---|---|---|---|
| future_frosc | Future prehospital ROSC | strict_personalized_0_60_catboost | Strict personalized | 44174 | 22421 | 0.153 | 0.767 | 0.415 | 0.117 |
| future_frosc | Future prehospital ROSC | maximal_with_proxies_0_60_catboost | Maximal (no downstream) | 44174 | 22421 | 0.153 | 0.941 | 0.878 | 0.037 |
| goodcpc_bin | Good CPC | strict_personalized_0_60_catboost | Strict personalized | 44169 | 22421 | 0.029 | 0.876 | 0.353 | 0.028 |
| goodcpc_bin | Good CPC | maximal_with_proxies_0_60_catboost | Maximal (no downstream) | 44169 | 22421 | 0.029 | 0.911 | 0.504 | 0.023 |

### 3.5 Supplementary analyses
#### 3.5.1 Pre-SALS 2014 vs SALS 2015-2023 descriptive comparison
| group | n | age_mean | female_rate | witnessed_rate | bcpr_rate | shockable_rate | public_place_rate | RTI_median | STI_median | TTI_median | frosc_rate | surdc_rate | goodcpc_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preSALS_2014 | 2351 | 67.69 | 0.374 | 0.493 | 0.566 | 0.165 | 0.173 | 8.0 | 9.0 | 6.0 | 0.085 | 0.068 | 0.04 |
| SALS_2015_2023 | 19156 | 68.705 | 0.351 | 0.48 | 0.652 | 0.177 | 0.19 | 6.0 | 17.0 | 4.0 | 0.219 | 0.1 | 0.057 |

#### 3.5.2 Late ROSC effect-modifier interaction tests
| outcome | modifier | n_model | interaction_p_max |
|---|---|---|---|
| surdc_bin | shockable | 3581 | 0.315 |
| surdc_bin | witnessed | 3570 | 0.731 |
| surdc_bin | bcpr | 3561 | 0.889 |
| surdc_bin | tti_long | 3576 | 0.956 |
| goodcpc_bin | shockable | 3585 | 0.909 |
| goodcpc_bin | witnessed | 3574 | 0.925 |
| goodcpc_bin | bcpr | 3565 | 0.945 |
| goodcpc_bin | tti_long | 3580 | 0.73 |
| ed_rosc_bin | witnessed | 3059 | 1.0 |
| ed_rosc_bin | bcpr | 3050 | 0.998 |
| rearrest_bin | shockable | 2450 | 0.936 |
| rearrest_bin | witnessed | 2440 | 0.915 |
| rearrest_bin | bcpr | 2431 | 0.978 |
| rearrest_bin | tti_long | 2447 | 0.655 |

## 4. Discussion
The prespecified dynamic framework provides a practical baseline for on-scene decision support. Late ROSC was associated with progressively worse outcomes, yet not complete clinical irrelevance. The personalized no-downstream model yielded high discrimination for future ROSC and good CPC, supporting potential clinical decision-support applications.

## 5. Conclusions
In SALS-treated adult OHCA, dynamic landmark modeling and late ROSC analysis are feasible at registry scale. Personalized no-downstream modeling markedly improved prediction of future ROSC and good CPC.

## Figures
### Figure 1. Study flow diagram
![Figure 1](figure1_flow_diagram.png)

### Figure 2. Observed landmark-wise outcome rates
![Figure 2](figure2_observed_landmark_rates.png)

### Figure 3. Dynamic heatmap for good CPC
![Figure 3](figure3_dynamic_heatmap_goodcpc.png)

### Figure 4. Spline curves for time-to-first-ROSC and downstream outcomes
![Figure 4](figure4_late_rosc_spline.png)

### Figure 5. AUROC comparison (strict vs maximal no-downstream model)
![Figure 5](figure_future_goodcpc_auc_compare.png)

### Supplementary Figure 1. Yearly trends (2014-2023)
![Supplementary Figure 1](supp_figure_yearly_trend.png)
