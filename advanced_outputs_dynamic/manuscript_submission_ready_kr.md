# Dynamic decision support for ongoing on-scene smart advanced life support and the clinical significance of late prehospital ROSC in adult OHCA: 2015-2023 SALS registry study

## Structured Abstract (<=250 words)
**Background:** In SALS-treated out-of-hospital cardiac arrest (OHCA), clinicians need time-updated estimates of whether continued on-scene resuscitation remains meaningful. The clinical significance of late prehospital ROSC is also unclear.

**Methods:** We conducted a retrospective registry cohort study of adult non-traumatic OHCA patients receiving SALS (2015-2023). The primary analysis used a landmark-stacked framework (10/15/20/25/30 min) with pooled logistic regression to predict future prehospital ROSC, survival to discharge, and good CPC. Late ROSC analyses used time-to-first-ROSC categories (<10, 10-14, 15-19, 20-24, 25-29, >=30 min) for survival, good CPC, sustained ROSC to ED, and rearrest. We also developed personalized 0-60 min models (5-min intervals) using CatBoost, excluding downstream ED/in-hospital variables.

**Results:** The SALS cohort included 19,156 patients. In temporal validation (2022-2023), AUROC from prespecified dynamic pooled logistic models was 0.722 for future prehospital ROSC, 0.737 for survival to discharge, and 0.723 for good CPC. Compared with ROSC <10 min, late ROSC >=30 min was associated with lower survival (OR 0.126, 95% CI 0.078-0.205) and lower good CPC (OR 0.104, 95% CI 0.055-0.197), with increased rearrest odds (OR 2.404, 95% CI 1.532-3.772). In the no-downstream personalized model, AUROC was 0.941 for future prehospital ROSC and 0.911 for good CPC.

**Conclusions:** Dynamic landmark modeling is practical for on-scene SALS decision support. Late ROSC retains limited but non-zero clinical meaning. Personalized no-downstream models substantially improved discrimination for future ROSC and good CPC.

---
**Keywords:** out-of-hospital cardiac arrest; smart advanced life support; ROSC; dynamic prediction; landmark analysis

## Methods
### Study design and data source
This was a retrospective registry-based cohort study. We used backbone data (`data_input/SALS_total.csv`) and an enriched merged dataset (`advanced_outputs_dynamic/sals_2015_2023_enriched_backbone.csv`) linked to yearly raw timestamp files (`data_input/*RAW_data*.xlsx`). Code harmonization referenced `SALS2022_codebook_mapping.tsv`.

### Study population
Inclusion criteria were: (1) `YEAR` 2015-2023, (2) `SALS==1`, (3) `g_age>=18`. The 2014 pre-SALS cohort was excluded from inferential modeling and used only for supplementary descriptive comparison.

### Outcomes
Primary outcome: good CPC at discharge.
Secondary outcomes: survival to discharge and prehospital ROSC.
Late ROSC downstream outcomes: sustained ROSC to ED and rearrest.

### Variable definitions and preprocessing
Binary variables were recoded as `1->1`, `2->0`, others missing. This rule was applied to outcome and key exposure/covariate fields (`any_frosc`, `surdc`, `goodcpc`, `any_edrose`, `Rearrest`, `x_wit`, `x_bcpr`, `x_shkble`, `x_public`, `x_famresp`).

Time intervals were coalesced as `RTI_use/RTI`, `STI_use/STI`, and `TTI_use/TTI`, with impossible values (<0 or >300 min) set missing. Time to first ROSC was defined as `first_rosc_time_raw` (if valid) or fallback `CPRtime`.

### Main dynamic landmark model
Landmarks were prespecified at 10, 15, 20, 25, and 30 minutes. At landmark `t`, the risk set included patients still on scene (`STI>=t`) with known ROSC status and no ROSC by `t`. The landmark-specific target was future ROSC after `t`.

Pooled logistic regression (binomial GLM) used:
```text
outcome ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI
```
Temporal split: derivation 2015-2021, validation 2022-2023.

### Late ROSC analysis
Among patients with prehospital ROSC and valid time-to-ROSC, we modeled outcomes by ROSC-time categories with `<10 min` as reference. Adjusted models included `g_age`, `female`, `shockable`, `witnessed`, `bcpr`, and `TTI`.

### Personalized no-downstream model
We built a 0-60 min (5-min) landmark-expanded CatBoost model (`analysis_dynamic_model_challenge90.py`) excluding ED/in-hospital downstream variables. Key hyperparameters: `iterations=700`, `learning_rate=0.03`, `depth=8`, `l2_leaf_reg=6`, `auto_class_weights='Balanced'`, `eval_metric='AUC'`, `random_seed=2026`.

### Reproducibility command order
1. `python3 build_enriched_dataset_from_raw.py`
2. `python3 analysis_dynamic_sals_registry.py`
3. `python3 analysis_dynamic_model_tuning.py`
4. `python3 analysis_dynamic_model_challenge90.py`
5. `python3 build_future_rosc_score.py --landmark 20` (optional)

---

## Results
### Cohort and baseline
The final SALS analysis cohort included 19,156 patients. Baseline and split-specific characteristics are provided in Table 1.

### Dynamic landmark model performance
In temporal validation, AUROC was 0.722 for future prehospital ROSC, 0.737 for survival to discharge, and 0.723 for good CPC (Table 2).

### Late ROSC and downstream meaning
Relative to ROSC <10 minutes, ROSC >=30 minutes was associated with lower survival (OR 0.126, 95% CI 0.078-0.205) and lower good CPC (OR 0.104, 95% CI 0.055-0.197), while rearrest odds increased (OR 2.404, 95% CI 1.532-3.772) (Table 3).

### Personalized no-downstream model
For the predefined no-downstream maximal model, AUROC was 0.941 for future prehospital ROSC and 0.911 for good CPC (Table 4, Figure 5).

---

## Limitations
Potential residual confounding and selection bias are inherent to observational design. Late landmark strata had event sparsity. Interaction models may be unstable in sparse cells. External validation using 2024 complete data remains pending.

---

## Table/Figure Captions
**Table 1.** Baseline characteristics of the 2015-2023 SALS cohort overall and by temporal split (derivation vs validation). Source: `table1_baseline.csv`.

**Table 2.** Temporal validation performance of prespecified dynamic pooled logistic models for future ROSC, survival to discharge, and good CPC. Source: `table3_dynamic_model_performance.csv`.

**Table 3.** Adjusted odds ratios for outcomes by time-to-first-ROSC category (reference: <10 min). Source: `table4_late_rosc_adjusted_or.csv`.

**Table 4.** Performance comparison of strict personalized vs maximal no-downstream models for future ROSC and good CPC. Source: `table_future_goodcpc_main_results.csv`.

**Figure 1.** Cohort flow diagram. File: `figure1_flow_diagram.png`.

**Figure 2.** Observed landmark-wise outcome rates over scene-time landmarks. File: `figure2_observed_landmark_rates.png`.

**Figure 3.** Dynamic heatmap for predicted good CPC probability by key time dimensions. File: `figure3_dynamic_heatmap_goodcpc.png`.

**Figure 4.** Spline curves for time-to-first-ROSC and downstream outcomes. File: `figure4_late_rosc_spline.png`.

**Figure 5.** AUROC comparison between strict personalized and maximal no-downstream models for future ROSC and good CPC. File: `figure_future_goodcpc_auc_compare.png`.

**Supplementary Figure 1.** Yearly trend plots (2014-2023). File: `supp_figure_yearly_trend.png`.
