# Dynamic On-Scene SALS Decision Model and Late ROSC Study

## Methods
본 연구는 `data_input/SALS_total.csv` backbone과 연도별 raw data(`data_input/*RAW_data*.xlsx`)를 병합한 enriched dataset을 사용한 후향적 registry cohort 연구로 수행했다. 재난번호(key_sn↔재난번호) 우선 매칭과 구급보고서번호(gugub_n↔구급보고서번호) 보조 매칭을 적용했고, raw timestamp로 RTI/STI/TTI를 재계산 후 backbone 값과 병합(coalescing)했다. 주분석 대상은 2015-2023년 SALS 시행(`SALS=1`) 성인(`g_age>=18`) 환자였다. 주요 결과는 good CPC, 생존퇴원, prehospital ROSC였으며, 2014년은 pre-SALS 참고 코호트로 분리했다. 2024년 자료는 향후 temporal external validation 용도로 보존했다.

동적 의사결정 모델은 landmark(10/15/20/25/30분) 기반 pooled logistic으로 개발했다. 각 landmark risk set은 해당 시점까지 prehospital ROSC가 없고(STI 기준) 현장 소생이 지속된 환자로 정의했다. 예측변수는 Utstein 핵심변수와 시간변수(RTI/STI/TTI), 그리고 landmark 시점까지의 처치 누적(예: epinephrine/IV/amiodarone)을 포함했다. 개발 코호트는 2015-2021, 시간검증 코호트는 2022-2023으로 분리했다.

Late ROSC 분석은 prehospital ROSC 획득 환자에서 time-to-first-ROSC proxy(`CPRtime`)를 이용해 수행했다. 결과는 생존퇴원, good CPC, ED 도착 시 ROSC 유지, rearrest였다. 연속형 spline 및 범주형(<10, 10-14, 15-19, 20-24, 25-29, >=30분) 회귀를 병행했다.

## Results
주분석 코호트는 총 19,156명이었다. (Prehospital ROSC 0.219, 생존퇴원 0.100, good CPC 0.057).

- future_prehospital_rosc: AUROC 0.711, AUPRC 0.437, Brier 0.129, calibration slope 0.753.
- survival_discharge: AUROC 0.746, AUPRC 0.315, Brier 0.085, calibration slope 0.607.
- good_cpc: AUROC 0.721, AUPRC 0.139, Brier 0.061, calibration slope 0.362.

Late ROSC 범주 분석에서 시간 지연에 따라 outcome gradient가 관찰되었으며, spline 곡선에서 일부 late 구간에서도 비영(0)이 아닌 임상적으로 의미 있는 예측확률이 유지되었다(Figure 4).

## Tables
### Table 1. Baseline characteristics

| group | n | age_mean | female_rate | witnessed_rate | bcpr_rate | shockable_rate | public_place_rate | hx_htn_rate | hx_dm_rate | hx_stroke_rate | hx_heart_rate | hx_tb_rate | hx_lc_rate | hx_cancer_rate | RTI_median | STI_median | TTI_median | frosc_rate | surdc_rate | goodcpc_rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| overall_2015_2023 | 19156 | 68.7051 | 0.351378 | 0.480341 | 0.651759 | 0.176655 | 0.189601 | 0.34313 | 0.246868 | 0.0860305 | 0.180988 | 0.00318438 | 0.00125287 | 0.0976717 | 6 | 17 | 4 | 0.218991 | 0.0996971 | 0.0573248 |
| derivation_2015_2021 | 13995 | 68.5162 | 0.350982 | 0.482783 | 0.637579 | 0.18135 | 0.152412 | 0.328546 | 0.235298 | 0.08403 | 0.180564 | 0.00335834 | 0.00121472 | 0.0929618 | 4 | 13 | 2 | 0.219936 | 0.0979481 | 0.0587437 |
| temporal_validation_2022_2023 | 5161 | 69.2172 | 0.352451 | 0.473745 | 0.689983 | 0.163922 | 0.290448 | 0.382678 | 0.278241 | 0.0914551 | 0.182135 | 0.00271265 | 0.00135633 | 0.110444 | 8 | 20 | 7 | 0.216431 | 0.104437 | 0.053478 |

### Table 2. Variable dictionary and missingness

| variable | description | source | missing_rate | harmonization_rule |
| --- | --- | --- | --- | --- |
| g_age | Age | backbone csv | 0 | adult filter >=18 |
| female | Sex (female) | backbone csv | 0 | g_sex 1/2 recode |
| witnessed | Witnessed arrest | backbone csv | 0.00287116 | x_wit 1/2 recode |
| bcpr | Bystander CPR | backbone csv | 0.00433285 | x_bcpr 1/2 recode |
| shockable | Initial shockable rhythm | backbone csv | 0 | x_shkble 1/2 recode |
| public_place | Public location | backbone csv | 0 | x_public 1/2 recode |
| RTI | Response time interval | backbone csv | 0.000313218 | negative/impossible->missing |
| STI | Scene time interval | backbone csv | 0.00167049 | negative/impossible->missing |
| TTI | Transport time interval | backbone csv | 0.0018271 | negative/impossible->missing |
| future_frosc | Future prehospital ROSC after landmark | derived |  | any_frosc + CPRtime proxy |
| epi_by_t | Epinephrine by landmark | derived |  | epinephrine_try + toEPItime |
| amio_by_t | Amiodarone by landmark | derived |  | amiodarone + toAMItime |
| iv_by_t | IV success by landmark | derived |  | Ivsuccess + Ivtime |
| surdc_bin | Survival to discharge | backbone csv | 0.000417624 | surdc 1/2 recode |
| goodcpc_bin | Good CPC | backbone csv | 0.000104406 | goodcpc 1/2 recode |
| ed_rosc_bin | Sustained ROSC to ED | backbone csv | 0.0290248 | any_edrose 1/2 recode |
| rearrest_bin | Rearrest | backbone csv | 0.832063 | Rearrest 1/2 recode |

### Table 3. Dynamic landmark model performance (temporal validation 2022-2023)

| outcome | n_train | n_valid | event_rate_valid | auc_valid | auprc_valid | brier_valid | calibration_intercept | calibration_slope | formula |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| future_prehospital_rosc | 1725 | 998 | 0.177355 | 0.711279 | 0.437011 | 0.128962 | -0.457484 | 0.753349 | future_frosc ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |
| survival_discharge | 1725 | 998 | 0.10521 | 0.745843 | 0.315343 | 0.0854657 | -0.473667 | 0.606729 | surdc_bin ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |
| good_cpc | 1725 | 998 | 0.0621242 | 0.720878 | 0.139416 | 0.0609335 | -1.35347 | 0.361785 | goodcpc_bin ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI |

### Table 4A. Late ROSC descriptive outcomes by category

| outcome | time_cat | n | event_rate |
| --- | --- | --- | --- |
| survival_to_discharge | <10 | 1058 | 0.646503 |
| survival_to_discharge | 10-14 | 959 | 0.360792 |
| survival_to_discharge | 15-19 | 738 | 0.247967 |
| survival_to_discharge | 20-24 | 421 | 0.211401 |
| survival_to_discharge | 25-29 | 207 | 0.173913 |
| survival_to_discharge | >=30 | 163 | 0.147239 |
| good_cpc | <10 | 1059 | 0.518414 |
| good_cpc | 10-14 | 960 | 0.191667 |
| good_cpc | 15-19 | 738 | 0.105691 |
| good_cpc | 20-24 | 421 | 0.0973872 |
| good_cpc | 25-29 | 207 | 0.0628019 |
| good_cpc | >=30 | 165 | 0.0787879 |
| sustained_rosc_to_ed | <10 | 913 | 0.00657174 |
| sustained_rosc_to_ed | 10-14 | 821 | 0.00487211 |
| sustained_rosc_to_ed | 15-19 | 619 | 0.0258481 |
| sustained_rosc_to_ed | 20-24 | 358 | 0.0223464 |
| sustained_rosc_to_ed | 25-29 | 179 | 0.027933 |
| sustained_rosc_to_ed | >=30 | 145 | 0.00689655 |
| rearrest | <10 | 647 | 0.485317 |
| rearrest | 10-14 | 686 | 0.658892 |
| rearrest | 15-19 | 525 | 0.678095 |
| rearrest | 20-24 | 296 | 0.668919 |
| rearrest | 25-29 | 147 | 0.707483 |
| rearrest | >=30 | 118 | 0.711864 |

### Table 4B. Late ROSC adjusted OR by category

| outcome | time_cat | adj_or_vs_lt10 | lcl95 | ucl95 | p_value | n_model |
| --- | --- | --- | --- | --- | --- | --- |
| survival_to_discharge | 10-14 | 0.488073 | 0.397686 | 0.599004 | 6.6668e-12 | 3546 |
| survival_to_discharge | 15-19 | 0.309866 | 0.245342 | 0.391359 | 7.9435e-23 | 3546 |
| survival_to_discharge | 20-24 | 0.23079 | 0.171738 | 0.310147 | 2.38059e-22 | 3546 |
| survival_to_discharge | 25-29 | 0.197489 | 0.130701 | 0.298407 | 1.33729e-14 | 3546 |
| survival_to_discharge | >=30 | 0.126157 | 0.0777888 | 0.204601 | 4.79327e-17 | 3546 |
| good_cpc | 10-14 | 0.346341 | 0.271835 | 0.441269 | 9.51756e-18 | 3550 |
| good_cpc | 15-19 | 0.195562 | 0.143638 | 0.266257 | 3.57657e-25 | 3550 |
| good_cpc | 20-24 | 0.168553 | 0.113579 | 0.250135 | 9.52784e-19 | 3550 |
| good_cpc | 25-29 | 0.110267 | 0.0585568 | 0.207642 | 8.61016e-12 | 3550 |
| good_cpc | >=30 | 0.104223 | 0.0551399 | 0.196997 | 3.37005e-12 | 3550 |
| sustained_rosc_to_ed | 10-14 | 0.528866 | 0.140964 | 1.98419 | 0.345025 | 3035 |
| sustained_rosc_to_ed | 15-19 | 3.14944 | 1.12006 | 8.85577 | 0.0296339 | 3035 |
| sustained_rosc_to_ed | 20-24 | 2.66882 | 0.843925 | 8.43986 | 0.0946979 | 3035 |
| sustained_rosc_to_ed | 25-29 | 3.80815 | 1.03753 | 13.9774 | 0.0438485 | 3035 |
| sustained_rosc_to_ed | >=30 | 0.946697 | 0.107825 | 8.31192 | 0.960585 | 3035 |
| rearrest | 10-14 | 2.04208 | 1.6073 | 2.59448 | 5.06548e-09 | 2419 |
| rearrest | 15-19 | 2.13805 | 1.64502 | 2.77884 | 1.33392e-08 | 2419 |
| rearrest | 20-24 | 1.94584 | 1.4232 | 2.66041 | 3.02716e-05 | 2419 |
| rearrest | 25-29 | 2.41704 | 1.5972 | 3.65769 | 2.97573e-05 | 2419 |
| rearrest | >=30 | 2.40365 | 1.53169 | 3.77201 | 0.000136435 | 2419 |

## Figures
### Figure 1. Study flow
![Figure 1](figure1_flow_diagram.png)

### Figure 2. Observed outcome rates by landmark
![Figure 2](figure2_observed_landmark_rates.png)

### Figure 3. Dynamic heatmap (good CPC probability)
![Figure 3](figure3_dynamic_heatmap_goodcpc.png)

### Figure 4. Time-to-first-ROSC spline curves
![Figure 4](figure4_late_rosc_spline.png)

### Supplementary Figure. Yearly trends (2014-2023)
![Supp Figure](supp_figure_yearly_trend.png)
