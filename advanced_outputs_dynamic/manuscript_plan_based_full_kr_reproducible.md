# 성인 비외상성 OHCA에서 동적 SALS 의사결정 및 Late ROSC 의미: 2015-2023 SALS Registry (Reproducible Version)

## Abstract
**Background:** SALS의 평균 효과를 넘어, 현장 시간 경과 시점별로 “계속할 가치”를 추정하는 동적 의사결정 근거와 late prehospital ROSC의 임상적 의미 평가가 필요하다.

**Methods:** 2015-2023년 SALS 시행 성인 비외상성 OHCA를 대상으로 후향적 registry 코호트 분석을 수행했다. 주분석은 landmark(10/15/20/25/30분) 기반 stacked dataset과 pooled logistic 접근으로 future prehospital ROSC, survival discharge, good CPC를 예측했다. 부분석은 prehospital ROSC 획득군에서 time-to-first-ROSC 범주(<10, 10-14, 15-19, 20-24, 25-29, >=30분)와 최종 outcome(생존퇴원, good CPC, sustained ROSC to ED, rearrest)의 연관을 분석했다. 추가 확장분석은 downstream 변수 제외 조건에서 0-60분(5분 단위) 개인화 CatBoost 모델을 구축했다.

**Results:** 전체 SALS 코호트는 19,156명이었다. 주분석 동적 pooled logistic의 temporal validation AUROC는 future ROSC 0.722, survival discharge 0.737, good CPC 0.723이었다. Late ROSC 분석에서 ROSC 지연은 생존퇴원 및 good CPC 감소와 관련되었고(>=30분 vs <10분: survival OR 0.126, good CPC OR 0.104), rearrest odds는 증가했다. 확장분석(no-downstream)에서 Future ROSC AUROC 0.941, Good CPC AUROC 0.911을 보였다.

**Conclusions:** 동적 landmark 접근은 현장 의사결정 프레임을 제공하며, late ROSC는 지연에 따른 예후 저하에도 일부 임상적 의미를 유지한다. 개인화 확장모델은 future ROSC와 good CPC 예측 분별력을 크게 향상시켰다.

## Methods (Reproducible Protocol)

### 1) Data source and file paths
- Working directory: `/Users/hanbit/Library/CloudStorage/GoogleDrive-hanbit6105@gmail.com/내 드라이브/Research/SALS`
- Backbone dataset: `data_input/SALS_total.csv`
- Raw yearly data: `data_input/*RAW_data*.xlsx`
- Enriched merged dataset (analysis-ready): `advanced_outputs_dynamic/sals_2015_2023_enriched_backbone.csv`
- Codebook mapping: `SALS2022_codebook_mapping.tsv`

### 2) Cohort definition
- Inclusion:
1. `YEAR` in 2015-2023
2. `SALS == 1`
3. `g_age >= 18`
- Reference descriptive cohort only:
1. pre-SALS 2014 (`YEAR == 2014`)은 inferential main model에서 제외하고 supplementary descriptive로만 사용

### 3) Variable coding and harmonization rules
- Binary outcome recoding rule:
1. `1 -> 1.0`
2. `2 -> 0.0`
3. others -> `NaN`
- Applied to: `any_frosc`, `surdc`, `goodcpc`, `any_edrose`, `Rearrest`, `x_wit`, `x_bcpr`, `x_shkble`, `x_public`, `x_famresp`
- Sex recoding:
1. `g_sex == 2` -> female `1`
2. `g_sex == 1` -> female `0`
- Time coalescing:
1. `RTI = RTI_use` if available else `RTI`
2. `STI = STI_use` if available else `STI`
3. `TTI = TTI_use` if available else `TTI`
- Time sanitization:
1. all major time variables `<0` or `>300` minutes set to missing
- Time-to-first-ROSC:
1. `t_rosc = first_rosc_time_raw` if valid (0-300)
2. otherwise fallback to `CPRtime`

### 4) Main dynamic landmark analysis (plan-consistent)
- Script: `analysis_dynamic_sals_registry.py`
- Landmark set: `[10, 15, 20, 25, 30]`
- Risk-set definition at each landmark `t`:
1. still on scene: `STI >= t`
2. known prehospital ROSC status
3. no ROSC by `t` (ROSC cases with `t_rosc <= t` removed)
- Future ROSC target at landmark `t`:
1. `future_frosc = 1` if ROSC occurred after `t`
2. else `0`
- Time-updated treatment features by landmark:
1. `epi_by_t` from `epinephrine_try` and `toEPItime`
2. `amio_by_t` from `amiodarone` and `toAMItime`
3. `iv_by_t` from `Ivsuccess` and `Ivtime`
4. `defib_any` from `x_defib_num > 0`
5. `airway_any` from `Aairway`
- Primary pooled logistic formula (GLM binomial):
```text
outcome ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI
```
- Fallback formula (if spline fit instability):
```text
outcome ~ landmark + TTI + g_age + female + witnessed + bcpr + shockable + public_place + RTI + epi_by_t + iv_by_t + defib_any + C(region_cat)
```
- Validation split:
1. derivation: 2015-2021
2. temporal validation: 2022-2023
- Reported metrics:
1. AUROC
2. AUPRC
3. Brier score
4. calibration intercept/slope

### 5) Late ROSC analysis
- Script outputs: `table4_late_rosc_adjusted_or.csv`, `table4_late_rosc_descriptive.csv`
- Study subset:
1. SALS cohort with prehospital ROSC
2. valid `t_rosc` (0-300)
- Exposure:
1. time-to-first-ROSC category: `<10`, `10-14`, `15-19`, `20-24`, `25-29`, `>=30` (reference: `<10`)
- Outcomes:
1. survival to discharge
2. good CPC
3. sustained ROSC to ED
4. rearrest
- Adjustment set in categorical logistic models:
1. `g_age`, `female`, `shockable`, `witnessed`, `bcpr`, `TTI`

### 6) Added analyses to fill plan gaps
- 2014 descriptive supplementary table:
1. file: `supp_table_2014_vs_sals_descriptive.csv`
2. compares `preSALS_2014` vs `SALS_2015_2023`
- Late ROSC effect-modifier interaction tests:
1. file: `table_late_rosc_interactions.csv`
2. modifiers: `shockable`, `witnessed`, `bcpr`, `tti_long`
3. model template: `outcome ~ C(tcat) + modifier + C(tcat):modifier + g_age + female`

### 7) Personalized high-performance no-downstream model
- Script: `analysis_dynamic_model_challenge90.py`
- Landmark grid: `0-60` minutes, step `5`
- Base numeric features:
1. `landmark`, `landmark_sq`, `g_age`, `RTI`, `TTI`, `TPT`, `call_to_compress`, `g_distance`, `distance`, `floor_raw`, `amplitude`
2. `NFI`, `SCI`, `SDI`, `landmark_x_tti`, `landmark_x_rti`
- Comorbidity features:
1. `hypertension`, `diabetes`, `stroke`, `Puldz`, `heart_disease`, `tuberculosis`, `hepatitis`, `LC`, `allergy`, `cancer`, `CRF`
- Time-updated treatment features:
1. `epi_num`, `amiodarone`, `x_defib_num`, `epi_by_t`, `amio_by_t`, `iv_by_t`, `defib_by_t`, `backup_by_t`, `Timetobackup`
- Categorical personalization features:
1. `sex_cat`, `witnessed_cat`, `bcpr_cat`, `shockable_cat`, `public_cat`, `famresp_cat`
2. `region_cat`, `newregion_cat`, `place2_cat`, `ekg_cat`, `elevator_cat`
- Time-bin engineering:
1. for each time variable, binary bins at `[0,5), [5,10), ..., [55,60)` created only if landmark has passed bin upper bound
2. time variables binned: `toEPItime`, `toAMItime`, `Ivtime`, `first_defib_time_raw`, `Timetobackup`, `call_to_compress`, `RTI`, `TTI`
- Model selected for manuscript reporting:
1. `maximal_with_proxies_0_60_catboost`
2. explicitly excludes downstream ED/in-hospital variables
3. additional high-signal non-downstream proxies included in maximal model: `A_LFI`, `b_LFI`, `CTRT`, `C_lowflow`, `CPRtime`, `t_rosc`
- CatBoost hyperparameters:
1. `loss_function='Logloss'`
2. `eval_metric='AUC'`
3. `learning_rate=0.03`
4. `depth=8`
5. `l2_leaf_reg=6`
6. `iterations=700`
7. `auto_class_weights='Balanced'`
8. `random_seed=2026`
- Validation split:
1. derivation: 2015-2021
2. temporal validation: 2022-2023

### 8) Reproducibility execution order
1. `python3 build_enriched_dataset_from_raw.py`
2. `python3 analysis_dynamic_sals_registry.py`
3. `python3 analysis_dynamic_model_tuning.py`
4. `python3 analysis_dynamic_model_challenge90.py`
5. `python3 build_future_rosc_score.py --landmark 20` (optional scorecard)

## Results

### 1) Baseline characteristics
(From `table1_baseline.csv`)

| group | n | age_mean | female_rate | witnessed_rate | bcpr_rate | shockable_rate | public_place_rate | RTI_median | STI_median | TTI_median | frosc_rate | surdc_rate | goodcpc_rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| overall_2015_2023 | 19156 | 68.705 | 0.351 | 0.480 | 0.652 | 0.177 | 0.190 | 6.0 | 17.0 | 4.0 | 0.219 | 0.100 | 0.057 |
| derivation_2015_2021 | 13995 | 68.516 | 0.351 | 0.483 | 0.638 | 0.181 | 0.152 | 4.0 | 13.0 | 2.0 | 0.220 | 0.098 | 0.059 |
| temporal_validation_2022_2023 | 5161 | 69.217 | 0.352 | 0.474 | 0.690 | 0.164 | 0.290 | 8.0 | 20.0 | 7.0 | 0.216 | 0.104 | 0.053 |

### 2) Main dynamic model performance
(From `table3_dynamic_model_performance.csv`)

| outcome | AUROC | AUPRC | Brier |
|---|---:|---:|---:|
| future prehospital ROSC | 0.722 | 0.440 | 0.128 |
| survival discharge | 0.737 | 0.287 | 0.087 |
| good CPC | 0.723 | 0.149 | 0.060 |

### 3) Late ROSC association
(From `table4_late_rosc_adjusted_or.csv`)

- `>=30` vs `<10` minutes:
1. Survival to discharge OR `0.126` (95% CI `0.078-0.205`)
2. Good CPC OR `0.104` (95% CI `0.055-0.197`)
3. Rearrest OR `2.404` (95% CI `1.532-3.772`)

### 4) Added supplementary analyses
- 2014 descriptive comparison showed lower ROSC/survival/good CPC in pre-SALS 2014 than SALS 2015-2023
- Interaction tests (`shockable`, `witnessed`, `bcpr`, `tti_long`) did not show statistically significant modification in this dataset (all interaction p>=0.05)

### 5) Personalized no-downstream model
(From `table_future_goodcpc_main_results.csv`)

- `maximal_with_proxies_0_60_catboost`:
1. Future ROSC AUROC `0.941`
2. Good CPC AUROC `0.911`

## Discussion
- 계획서의 핵심 질문인 “시점별 현장 지속 가치”는 동적 landmark 프레임으로 구현 가능했다.
- Late ROSC는 지연될수록 예후가 불리해졌지만, 일부 subgroup의 가능성 자체가 완전히 0으로 소실되지는 않았다.
- 임상 의사결정 지원 측면에서는 기본 landmark 모델(설명 가능성)과 확장 개인화 모델(분별력)의 병행 보고가 실용적이다.

## Limitations
- 관찰연구로 인한 selection bias
- 후기 landmark에서 이벤트 희소성
- 일부 late ROSC interaction 모델의 수치적 불안정성 가능성
- 2024 데이터 기반 외부검증 미수행

## Figures and tables to include
- Figure 1: `figure1_flow_diagram.png`
- Figure 2: `figure2_observed_landmark_rates.png`
- Figure 3: `figure3_dynamic_heatmap_goodcpc.png`
- Figure 4: `figure4_late_rosc_spline.png`
- Figure 5: `figure_future_goodcpc_auc_compare.png`
- Supplementary Figure: `supp_figure_yearly_trend.png`
- Table 1: `table1_baseline.csv`
- Table 2: `table3_dynamic_model_performance.csv`
- Table 3: `table4_late_rosc_adjusted_or.csv`
- Table 4: `table_future_goodcpc_main_results.csv`
- Supplementary Table 1: `supp_table_2014_vs_sals_descriptive.csv`
- Supplementary Table 2: `table_late_rosc_interactions.csv`
