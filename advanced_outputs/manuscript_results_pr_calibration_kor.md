# Results Script (Overall SALS: Good CPC / Survival to Admission)

## Main Results Paragraph (Korean draft)
전체 SALS 코호트에서 현장/이송 초기 변수 기반 예측모형을 구축한 결과, 5-fold 교차검증 기준으로 good CPC 예측성능은 full 모델(AUC 0.868, PR-AUC 0.629, Brier 0.110)과 reduced 모델(AUC 0.934, PR-AUC 0.570, Brier 0.035)에서 모두 양호하였다. 생존입원(survival to admission) 예측에서는 full 모델(AUC 0.813, PR-AUC 0.742, Brier 0.168)과 reduced 모델(AUC 0.758, PR-AUC 0.529, Brier 0.127)로 확인되었다. 보정(calibration) 지표는 네 모델 모두에서 절편이 -0.03 이내, 기울기가 0.96~0.99 범위로 관찰되어 과대/과소추정 편향이 크지 않았다(intercept -0.030~-0.009, slope 0.963~0.993).

다변량 분석에서 공통적으로 나이 증가, STI 증가, RTI 증가가 불량 예후와 연관되었고(good CPC 및 생존입원 모두 OR<1, 모두 p<0.001), 목격심정지(witnessed)와 shockable rhythm은 유리한 예후와 강하게 연관되었다(각 outcome 모두 p<0.001). good CPC 모형에서 여성(OR 0.637, p=0.002), 당뇨 과거력(OR 0.698, p=0.019)은 불리한 방향이었고, 제세동 성공(defib_success)은 유의한 예후 개선과 연관되었다(OR 1.636, p<0.001). 생존입원 모형에서도 제세동 성공은 유의한 개선 인자였다(OR 1.690, p<0.001).

## Figure Legend Draft
Figure 1. Discrimination and calibration of prediction models for good CPC in overall SALS cohort.
A, Precision-Recall curve of full model (`sals_overall_goodcpc_full_pr_curve.png`).
B, Calibration plot of full model (`sals_overall_goodcpc_full_calibration_plot.png`).
C, Precision-Recall curve of reduced model (`sals_overall_goodcpc_reduced_pr_curve.png`).
D, Calibration plot of reduced model (`sals_overall_goodcpc_reduced_calibration_plot.png`).

Figure 2. Discrimination and calibration of prediction models for survival to admission in overall SALS cohort.
A, Precision-Recall curve of full model (`sals_overall_survadm_full_pr_curve.png`).
B, Calibration plot of full model (`sals_overall_survadm_full_calibration_plot.png`).
C, Precision-Recall curve of reduced model (`sals_overall_survadm_reduced_pr_curve.png`).
D, Calibration plot of reduced model (`sals_overall_survadm_reduced_calibration_plot.png`).

## Table Legend Draft
Table 1. Predictive performance of overall SALS models (5-fold cross-validation).
Values are presented as n, event rate, ROC AUC, PR-AUC, and Brier score for each outcome (good CPC, survival to admission) and model strategy (full vs reduced).
Data source: `sals_overall_pr_calibration_summary.csv`.

Table 2. Adjusted associations in multivariable models.
Odds ratios with 95% confidence intervals and p-values for key predictors (RTI, STI, TTI, witnessed arrest, shockable rhythm, age, sex, comorbidity, and defibrillation-related factors).
Data source: `sals_overall_full_vs_reduced_variables.csv`.

## Results-ready Numeric Snippet (for manuscript insertion)
- Good CPC, full model: n=3,455; event rate=20.5%; AUC=0.868; PR-AUC=0.629; Brier=0.110; calibration intercept/slope=-0.030/0.963.
- Good CPC, reduced model: n=16,045; event rate=5.9%; AUC=0.934; PR-AUC=0.570; Brier=0.035; calibration intercept/slope=-0.015/0.989.
- Survival to admission, full model: n=3,452; event rate=38.6%; AUC=0.813; PR-AUC=0.742; Brier=0.168; calibration intercept/slope=-0.009/0.974.
- Survival to admission, reduced model: n=16,033; event rate=19.8%; AUC=0.758; PR-AUC=0.529; Brier=0.127; calibration intercept/slope=-0.009/0.993.
