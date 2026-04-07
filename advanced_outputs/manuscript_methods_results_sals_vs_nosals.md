# Methods and Results: SALS vs No-SALS

## Methods
본 연구는 SALS registry(`SALS2022_ver1.0.recovered.csv`) 기반 후향적 관찰연구이다. 노출군은 SALS 시행군(`SALS=1`), 대조군은 SALS 비시행군(`SALS=2`)으로 정의하였다. 평가 결과는 생존입원(`survadm`), 생존퇴원(`surdc`), 좋은 신경학적 예후(`goodcpc`)로 정의했고, 각 결과는 코드 1(사건)과 2(비사건)만 포함했다.

주 분석은 확장 다변량 로지스틱 회귀로 수행했다. 보정 공변량은 연령, 성별, 발생장소, 목격 여부, 목격자 CPR, shockable rhythm, 연도, 지역, 과거력(고혈압/당뇨/뇌졸중/폐질환/심질환/간질환/암/신부전), 시간변수(RTI/STI/TTI)였다. 민감도 분석으로 strict PSM 1:1(무복원, caliper=0.1*SD(logit PS), exact matching on shockable/witnessed/REGION)을 적용했고, pair-level OR(McNemar)와 matched cohort 재보정 OR를 산출했다.

## Results
전체 34,651건 중 SALS 코드가 1/2인 환자 32,300건이 비교 코호트에 포함되었다. goodcpc 분석 가능 32,287건(SALS 16,473, No-SALS 15,814), survadm 분석 가능 32,286건(SALS 16,461, No-SALS 15,825), surdc 분석 가능 32,290건(SALS 16,467, No-SALS 15,823)이었다.

확장 다변량 모델에서 SALS군은 세 outcome 모두에서 유의하게 높은 odds를 보였다: goodcpc OR 1.274 (95% CI 1.081-1.501, p=0.004), survadm OR 1.444 (95% CI 1.317-1.582, p=<0.001), surdc OR 1.575 (95% CI 1.389-1.786, p=<0.001).

Strict PSM 1:1 후 pair-level OR는 goodcpc 1.270 (95% CI 1.060-1.520, p=0.010), survadm 1.428 (95% CI 1.280-1.592, p=<0.001), surdc 1.512 (95% CI 1.311-1.744, p=<0.001)였다.

매칭 후 재보정 OR는 goodcpc 1.365 (95% CI 1.124-1.658, p=0.002), survadm 1.496 (95% CI 1.337-1.674, p=<0.001), surdc 1.667 (95% CI 1.432-1.941, p=<0.001)였다.

Figure 3에서 확장 공변량 중 매칭 전후 차이가 크게 줄어든 변수들을 중심으로 제시했으며, 대부분의 변수에서 |SMD|가 감소했다.

## Tables
- Table 1: `table1_flow_counts.csv`
- Table 2: `table2_effect_estimates.csv`
- Table 3: `table3_balance_smd.csv`

### Table 2 (embedded)

| analysis | outcome_name | n_model | OR | lcl95 | ucl95 | p_value |
| --- | --- | --- | --- | --- | --- | --- |
| Extended multivariable | goodcpc | 21220 | 1.27369 | 1.08087 | 1.5009 | 0.00387104 |
| Extended multivariable | survadm | 21220 | 1.44379 | 1.31744 | 1.58226 | 3.83458e-15 |
| Extended multivariable | surdc | 21220 | 1.57505 | 1.38877 | 1.78633 | 1.50681e-12 |
| Strict PSM pair-level | goodcpc | 9606 | 1.2695 | 1.06017 | 1.52017 | 0.0104315 |
| Strict PSM pair-level | survadm | 9606 | 1.42766 | 1.28019 | 1.59213 | 1.31528e-10 |
| Strict PSM pair-level | surdc | 9606 | 1.512 | 1.31065 | 1.74428 | 1.21422e-08 |
| Strict PSM re-adjusted | goodcpc | 9606 | 1.36537 | 1.12429 | 1.65814 | 0.00167832 |
| Strict PSM re-adjusted | survadm | 9606 | 1.49609 | 1.33728 | 1.67375 | 1.97269e-12 |
| Strict PSM re-adjusted | surdc | 9606 | 1.66713 | 1.43205 | 1.9408 | 4.37985e-11 |

### Table 3 (embedded)

| variable | smd_before | smd_after | abs_before | abs_after | reduction |
| --- | --- | --- | --- | --- | --- |
| STI | 0.948965 | 0.0392615 | 0.948965 | 0.0392615 | 0.909704 |
| YEAR | -0.301805 | 0.064266 | 0.301805 | 0.064266 | 0.237539 |
| RTI | -0.239875 | 0.0259087 | 0.239875 | 0.0259087 | 0.213966 |
| shockable | 0.150303 | 0 | 0.150303 | 0 | 0.150303 |
| witnessed | -0.129208 | 0 | 0.129208 | 0 | 0.129208 |
| bystander_cpr | 0.148121 | -0.0299797 | 0.148121 | 0.0299797 | 0.118141 |
| TTI | -0.120088 | 0.0296297 | 0.120088 | 0.0296297 | 0.0904584 |
| public_place | -0.112088 | 0.0261717 | 0.112088 | 0.0261717 | 0.0859161 |
| g_age | -0.0972746 | -0.0127191 | 0.0972746 | 0.0127191 | 0.0845555 |
| hx_heart | 0.072024 | 0 | 0.072024 | 0 | 0.072024 |
| hx_cancer | -0.0753943 | 0.00392574 | 0.0753943 | 0.00392574 | 0.0714686 |
| female | -0.0546713 | 0.0154917 | 0.0546713 | 0.0154917 | 0.0391796 |
| hx_htn | 0.0377034 | -0.0113484 | 0.0377034 | 0.0113484 | 0.0263549 |
| hx_dm | 0.0268229 | 0.00095779 | 0.0268229 | 0.00095779 | 0.0258651 |
| hx_lc | -0.0199212 | 0.0113521 | 0.0199212 | 0.0113521 | 0.00856915 |
| hx_pulm | -0.00383201 | 0.00601736 | 0.00383201 | 0.00601736 | -0.00218534 |
| hx_crf | -0.00345579 | 0.0169995 | 0.00345579 | 0.0169995 | -0.0135437 |
| hx_stroke | 0.00804311 | -0.0221595 | 0.00804311 | 0.0221595 | -0.0141163 |

## Figures
### Figure 1. Enrollment/Exclusion Flowchart
![Figure 1](figure1_sals_vs_nosals_flowchart.png)

### Figure 2. Core Effect Estimates
![Figure 2](figure2_sals_vs_nosals_forest.png)

### Figure 3. Largest Balance Improvements Before/After Matching
![Figure 3](figure3_sals_vs_nosals_loveplot.png)
