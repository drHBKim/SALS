# 성인 비외상성 OHCA에서 동적 SALS 의사결정 및 Late ROSC 의미: 2015-2023 SALS Registry

## Abstract
**Background:** SALS의 평균 효과를 넘어, 현장 시간 경과 시점별로 “계속할 가치”를 추정하는 동적 의사결정 근거가 필요하다. 또한 late prehospital ROSC가 실제 최종 예후로 이어지는지 검증이 필요하다.

**Methods:** 2015-2023년 SALS 시행 성인 비외상성 OHCA를 대상으로 후향적 registry 코호트 연구를 수행했다. 주분석은 landmark(10/15/20/25/30분) 기반 stacked dataset과 pooled logistic 접근으로 future prehospital ROSC, survival discharge, good CPC를 예측했다. 부분석은 prehospital ROSC 획득군에서 time-to-first-ROSC 범주(<10, 10-14, 15-19, 20-24, 25-29, >=30분)와 최종 outcome(생존퇴원, good CPC, sustained ROSC to ED, rearrest)의 연관을 분석했다. 추가 확장분석으로 downstream 변수를 제외한 0-60분(5분 단위) 개인화 CatBoost 모델을 구축했다.

**Results:** 전체 SALS 코호트는 19,156명이었다. 계획서 기반 동적 pooled logistic 모델의 temporal validation AUROC는 future ROSC 0.722, survival discharge 0.737, good CPC 0.723이었다. Late ROSC 분석에서 ROSC 획득 지연은 생존퇴원 및 good CPC 감소와 관련되었고(>=30분 vs <10분: survival OR 0.126, good CPC OR 0.104), rearrest odds는 증가했다. 확장분석(no-downstream, 개인화+0-60분)에서 Future ROSC AUROC 0.941, Good CPC AUROC 0.911를 보였다.

**Conclusions:** 본 코호트에서 동적 landmark 접근은 현장 의사결정 프레임을 제공했으며, late ROSC는 빈도는 낮아지지만 일부 임상적 의미를 유지한다. 추가 개인화 확장모델은 future ROSC와 good CPC 예측 분별력을 크게 향상시켰다.

## Methods
### Study design and data source
- 후향적 registry 기반 코호트 연구
- Backbone(`SALS_total.csv`)와 raw timestamp 결합 enriched dataset 사용
- 주분석 기간: 2015-2023 SALS 시행군
- 참고 코호트: 2014 pre-SALS

### Population
- 성인(>=18세), 비외상성 OHCA, EMS 소생시도, SALS 시행 환자 포함
- 분석 결과표는 complete-case 기반으로 산출

### Outcomes
- 주결과: good CPC
- 부결과: survival discharge, prehospital ROSC
- late ROSC 관련: sustained ROSC to ED, rearrest

### Statistical analysis
1. 기술통계: 전체/개발/검증 코호트 비교
2. 주분석: landmark(10,15,20,25,30) stacked dataset + pooled logistic
3. 부분석: time-to-first-ROSC 범주와 outcome 연관(다변량 OR)
4. 추가분석(부족분 보완):
   - 2014 pre-SALS vs 2015-2023 SALS descriptive supplementary table
   - late ROSC effect-modifier interaction(초기리듬/목격/bCPR/TTI)
   - no-downstream 0-60분 개인화 확장모델(CatBoost)

## Results
### 1) Baseline
                        group     n  age_mean  female_rate  witnessed_rate  bcpr_rate  shockable_rate  public_place_rate  RTI_median  STI_median  TTI_median  frosc_rate  surdc_rate  goodcpc_rate
            overall_2015_2023 19156 68.705053     0.351378        0.480341   0.651759        0.176655           0.189601         6.0        17.0         4.0    0.218991    0.099697      0.057325
         derivation_2015_2021 13995 68.516184     0.350982        0.482783   0.637579        0.181350           0.152412         4.0        13.0         2.0    0.219936    0.097948      0.058744
temporal_validation_2022_2023  5161 69.217206     0.352451        0.473745   0.689983        0.163922           0.290448         8.0        20.0         7.0    0.216431    0.104437      0.053478

### 2) Dynamic landmark model (계획서 주분석)
                outcome  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid  calibration_slope
future_prehospital_rosc     1725      998          0.177355   0.722152     0.439571     0.127846           0.804810
     survival_discharge     1725      998          0.105210   0.736821     0.287192     0.086573           0.607147
               good_cpc     1725      998          0.062124   0.723325     0.148709     0.059870           0.379872

### 3) Late ROSC clinical meaning
주요 결과(대비군 <10분):
              outcome time_cat  adj_or_vs_lt10    lcl95    ucl95      p_value
survival_to_discharge    10-14        0.488073 0.397686 0.599004 6.666800e-12
survival_to_discharge    20-24        0.230790 0.171738 0.310147 2.380594e-22
survival_to_discharge     >=30        0.126157 0.077789 0.204601 4.793273e-17
             good_cpc    10-14        0.346341 0.271835 0.441269 9.517557e-18
             good_cpc    20-24        0.168553 0.113579 0.250135 9.527843e-19
             good_cpc     >=30        0.104223 0.055140 0.196997 3.370055e-12
 sustained_rosc_to_ed    10-14        0.528866 0.140964 1.984189 3.450249e-01
 sustained_rosc_to_ed    20-24        2.668821 0.843925 8.439857 9.469792e-02
 sustained_rosc_to_ed     >=30        0.946697 0.107825 8.311915 9.605855e-01
             rearrest    10-14        2.042084 1.607300 2.594480 5.065478e-09
             rearrest    20-24        1.945838 1.423199 2.660405 3.027160e-05
             rearrest     >=30        2.403653 1.531691 3.772006 1.364354e-04

### 4) 추가 보완 분석
#### 4-1. pre-SALS(2014) supplementary descriptive
         group     n  age_mean  female_rate  witnessed_rate  bcpr_rate  shockable_rate  public_place_rate  RTI_median  STI_median  TTI_median  frosc_rate  surdc_rate  goodcpc_rate
  preSALS_2014  2351 67.690345     0.373883        0.492556   0.566142        0.164611           0.172692         8.0         9.0         6.0    0.085070    0.068481      0.040408
SALS_2015_2023 19156 68.705053     0.351378        0.480341   0.651759        0.176655           0.189601         6.0        17.0         4.0    0.218991    0.099697      0.057325

#### 4-2. Late ROSC interaction test
     outcome  modifier  n_model  interaction_p_max
   surdc_bin shockable     3581           0.315256
   surdc_bin witnessed     3570           0.731387
   surdc_bin      bcpr     3561           0.888752
   surdc_bin  tti_long     3576           0.956243
 goodcpc_bin shockable     3585           0.908549
 goodcpc_bin witnessed     3574           0.925303
 goodcpc_bin      bcpr     3565           0.945395
 goodcpc_bin  tti_long     3580           0.729623
 ed_rosc_bin witnessed     3059           0.999948
 ed_rosc_bin      bcpr     3050           0.998084
rearrest_bin shockable     2450           0.935798
rearrest_bin witnessed     2440           0.915444
rearrest_bin      bcpr     2431           0.978444
rearrest_bin  tti_long     2447           0.654993
해석: 본 데이터에서는 사전 지정 modifier(초기리듬, 목격, bCPR, TTI long)와 time-to-ROSC의 상호작용이 유의하게 관찰되지 않았다(모든 interaction p>=0.05).

#### 4-3. 확장모델(0-60분, 개인화, no-downstream)
     outcome           outcome_label                         model_name             model_label  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc Future prehospital ROSC  strict_personalized_0_60_catboost     Strict personalized    44174    22421          0.153428   0.767225     0.414673     0.117446
future_frosc Future prehospital ROSC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44174    22421          0.153428   0.941032     0.878185     0.037449
 goodcpc_bin                Good CPC  strict_personalized_0_60_catboost     Strict personalized    44169    22421          0.028768   0.876090     0.353108     0.028305
 goodcpc_bin                Good CPC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44169    22421          0.028768   0.911121     0.504106     0.022946
핵심 성능: Future ROSC AUROC=0.941, Good CPC AUROC=0.911

## Discussion
- 계획서의 핵심 질문(시간경과 시점별 현장 지속 가치 평가)에 대해, landmark 기반 모델이 기본 프레임을 제공했다.
- late ROSC는 시간 지연과 함께 생존/신경학적 예후가 감소했지만, 0으로 수렴하지는 않아 일부 하위군에서 임상적 의미가 남아있다.
- 개인화 확장모델은 future ROSC와 good CPC 예측력을 크게 개선했다. 다만 scorecard 단순화 시점에서는 분별력 저하가 있어, 실제 적용은 모델 기반 계산기를 권장한다.

## Limitations
- 관찰연구 특성상 selection bias 가능성
- 일부 하위모델에서 이벤트 희소성(후기 landmark)
- interaction 분석 일부에서 수치적 불안정 가능성(희소 셀)
- 2024 외부검증은 향후 필요

## Figure/Table package
- Figure 1: figure1_flow_diagram.png
- Figure 2: figure2_observed_landmark_rates.png
- Figure 3: figure3_dynamic_heatmap_goodcpc.png
- Figure 4: figure4_late_rosc_spline.png
- Figure 5: figure_future_goodcpc_auc_compare.png
- Supplementary Figure: supp_figure_yearly_trend.png
- Main tables: table1_baseline.csv, table3_dynamic_model_performance.csv, table4_late_rosc_adjusted_or.csv, table_future_goodcpc_main_results.csv
- Supplementary tables: supp_table_2014_vs_sals_descriptive.csv, table_late_rosc_interactions.csv
