# Results (Display Version)

이 문서는 표/그림을 본문에 직접 포함한 결과 확인용 문서입니다.

## Table 1A. Baseline characteristics (continuous, YEAR 제외)

| cohort | variable | overall | goodcpc_1 | goodcpc_0 | missing |
| --- | --- | --- | --- | --- | --- |
| main | g_age | 59.49 (14.99) | 53.39 (13.22) | 61.83 (14.97) | 0 |
| main | x_defib_num | 3.71 (2.65) | 2.95 (2.09) | 4.01 (2.78) | 459 |
| main | STI | 22.24 (9.16) | 16.61 (6.83) | 24.41 (9.01) | 77 |
| main | CPRtime | 18.30 (9.69) | 10.88 (6.97) | 21.15 (9.06) | 500 |
| main | RTI (신고→현장도착, min) | 8.35 (3.68) | 7.58 (3.10) | 8.65 (3.84) | 2 |
| main | TTI (현장출발→병원도착, min) | 8.66 (6.78) | 9.71 (7.61) | 8.25 (6.39) | 80 |
| ecpr | g_age | 54.97 (13.09) | 52.50 (13.68) | 56.10 (12.71) | 0 |
| ecpr | x_defib_num | 4.61 (3.02) | 4.16 (2.26) | 4.80 (3.28) | 19 |
| ecpr | STI | 20.96 (7.58) | 18.60 (7.02) | 21.98 (7.62) | 7 |
| ecpr | CPRtime | 17.03 (8.07) | 12.87 (7.28) | 18.83 (7.76) | 21 |
| ecpr | RTI (신고→현장도착, min) | 8.31 (3.64) | 7.28 (2.60) | 8.78 (3.95) | 0 |
| ecpr | TTI (현장출발→병원도착, min) | 8.53 (6.46) | 8.98 (6.68) | 8.34 (6.38) | 7 |

## Table 1B. Baseline characteristics (Utstein/comorbidity selected)

| cohort | variable | overall | goodcpc_1 | goodcpc_0 | missing |
| --- | --- | --- | --- | --- | --- |
| main | female (g_sex=2) | 527 (17.7%) | 109 (13.2%) | 418 (19.4%) | 0 |
| ecpr | female (g_sex=2) | 15 (10.2%) | 4 (8.7%) | 11 (10.9%) | 0 |
| main | public place (x_public=1) | 1102 (37.0%) | 355 (42.9%) | 747 (34.7%) | 0 |
| ecpr | public place (x_public=1) | 55 (37.4%) | 17 (37.0%) | 38 (37.6%) | 0 |
| main | witnessed (x_wit=1) | 2058 (69.0%) | 661 (79.9%) | 1397 (64.8%) | 0 |
| ecpr | witnessed (x_wit=1) | 109 (74.1%) | 35 (76.1%) | 74 (73.3%) | 0 |
| main | bystander CPR (x_bcpr=1) | 2094 (70.2%) | 625 (75.6%) | 1469 (68.2%) | 0 |
| ecpr | bystander CPR (x_bcpr=1) | 110 (74.8%) | 36 (78.3%) | 74 (73.3%) | 0 |
| main | hypertension=yes | 806 (27.0%) | 191 (23.1%) | 615 (28.5%) | 0 |
| ecpr | hypertension=yes | 38 (25.9%) | 10 (21.7%) | 28 (27.7%) | 0 |
| main | diabetes=yes | 478 (16.0%) | 91 (11.0%) | 387 (18.0%) | 0 |
| ecpr | diabetes=yes | 20 (13.6%) | 2 (4.3%) | 18 (17.8%) | 0 |
| main | stroke=yes | 116 (3.9%) | 21 (2.5%) | 95 (4.4%) | 0 |
| ecpr | stroke=yes | 5 (3.4%) | 2 (4.3%) | 3 (3.0%) | 0 |
| main | Puldz=yes | 47 (1.6%) | 4 (0.5%) | 43 (2.0%) | 509 |
| ecpr | Puldz=yes | 2 (1.4%) | 1 (2.2%) | 1 (1.0%) | 20 |
| main | heart_disease=yes | 734 (24.6%) | 199 (24.1%) | 535 (24.8%) | 0 |
| ecpr | heart_disease=yes | 38 (25.9%) | 10 (21.7%) | 28 (27.7%) | 0 |
| main | LC=yes | 9 (0.3%) | 1 (0.1%) | 8 (0.4%) | 509 |
| main | cancer=yes | 114 (3.8%) | 26 (3.1%) | 88 (4.1%) | 0 |
| ecpr | cancer=yes | 4 (2.7%) | 1 (2.2%) | 3 (3.0%) | 0 |
| main | CRF=yes | 74 (2.5%) | 12 (1.5%) | 62 (2.9%) | 440 |
| ecpr | CRF=yes | 6 (4.1%) | 0 (0.0%) | 6 (5.9%) | 18 |

원본 전체 Table 1: [table1_all.csv](./table1_all.csv)

## Table 2. Multivariable model results

| cohort | exposure | n | events | linear_OR | linear_LCL | linear_UCL | linear_p | lrt_p | used_covariates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main | x_defib_num | 2428 | 680 | 0.789 | 0.755 | 0.824 | 5.88e-26 | 0.021 | g_age,YEAR,RTI,TTI,REGION,g_sex,x_public,x_wit,x_bcpr,hypertension,diabetes,stroke,heart_disease,cancer |
| main | STI | 1931 | 548 | 0.867 | 0.851 | 0.884 | 2.26e-48 | 0.000109 | g_age,YEAR,RTI,TTI,REGION,g_sex,x_public,x_wit,x_bcpr,hypertension,diabetes,stroke,Puldz,heart_disease,LC,cancer,CRF |
| main | CPRtime | 2368 | 655 | 0.838 | 0.824 | 0.853 | 1.62e-87 | 0.000801 | g_age,YEAR,RTI,TTI,REGION,g_sex,x_public,x_wit,x_bcpr,hypertension,diabetes,stroke,heart_disease,cancer |
| ecpr | x_defib_num | 120 | 34 | 0.925 | 0.781 | 1.095 | 0.363 | 0.004 | g_age,YEAR,RTI,TTI,g_sex,x_wit,x_bcpr,hypertension,diabetes,stroke,heart_disease,cancer |
| ecpr | STI | 137 | 42 | 0.897 | 0.837 | 0.961 | 0.002 | 0.328 | g_age,YEAR,RTI,TTI,g_sex,x_wit,x_bcpr,hypertension,diabetes,stroke,heart_disease,cancer |
| ecpr | CPRtime | 116 | 34 | 0.882 | 0.822 | 0.945 | 0.000385 | 0.103 | g_age,YEAR,RTI,TTI,g_sex,x_wit,x_bcpr,hypertension,diabetes,stroke,heart_disease,cancer |

원본 Table 2: [table2_all.csv](./table2_all.csv)

## Figure 1. Main cohort: x_defib_num

![Main x_defib_num](./figure_main_x_defib_num.png)

## Figure 2. Main cohort: STI

![Main STI](./figure_main_STI.png)

## Figure 3. Main cohort: CPRtime

![Main CPRtime](./figure_main_CPRtime.png)

## Figure 4. ECPR subgroup: x_defib_num

![ECPR x_defib_num](./figure_ecpr_x_defib_num.png)

## Figure 5. ECPR subgroup: STI

![ECPR STI](./figure_ecpr_STI.png)

## Figure 6. ECPR subgroup: CPRtime

![ECPR CPRtime](./figure_ecpr_CPRtime.png)

