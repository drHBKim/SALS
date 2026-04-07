# Methods and Results (Overall SALS)

## Methods
본 연구는 SALS registry 기반 후향적 관찰연구이며, 분석 데이터는 `SALS2022_ver1.0.recovered.csv`를 사용하였다. 전체 SALS 대상자 중 분석 변수와 결과 변수가 정의된 환자를 포함해, 두 임상 결과를 각각 모델링하였다: (1) 좋은 신경학적 예후(`goodcpc`), (2) 생존입원(`survadm`).

예측변수는 임상 적용 가능성을 고려하여 현장 및 초기 이송 단계에서 획득 가능한 변수로 구성하였다. 주요 시간 변수는 신고-현장도착 시간(`RTI`), 현장 체류 시간(`STI`), 현장출발-병원도착 시간(`TTI`)으로 정의하였다. 임상 공변량으로 연령(`g_age`), 성별(`female`), 목격심정지(`witnessed`), 제세동 가능 리듬(`shockable`), 제세동 성공(`defib_success`), 과거력(`hx_dm`, `hx_heart` 등)을 포함하였다. 결측치는 대치하지 않고 complete-case로 처리하였다.

모델은 로지스틱 회귀를 이용했으며, 5-fold 교차검증으로 분별력과 보정을 평가하였다. 분별력은 ROC AUC와 PR-AUC, 정확도는 Brier score로 평가하였다. 보정 평가는 calibration intercept와 slope를 사용하였다. 본 분석에서는 결측으로 인한 표본 손실을 고려해 `full model`과 결측이 적은 변수 중심의 `reduced model`을 병행 제시하였다.

## Results
### 1) Model Performance

| Outcome | Model | N | Event rate | ROC AUC (CV) | PR-AUC (CV) | Brier (CV) | Calib intercept | Calib slope |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Good CPC | Full | 3,455 | 0.205 | 0.868 | 0.629 | 0.110 | -0.030 | 0.963 |
| Good CPC | Reduced | 16,045 | 0.059 | 0.934 | 0.570 | 0.035 | -0.015 | 0.989 |
| Survival to admission | Full | 3,452 | 0.386 | 0.813 | 0.742 | 0.168 | -0.009 | 0.974 |
| Survival to admission | Reduced | 16,033 | 0.198 | 0.758 | 0.529 | 0.127 | -0.009 | 0.993 |

전체적으로 calibration intercept는 0에 근접하고 slope는 1에 가까워, 교차검증 기준에서 큰 보정 왜곡은 관찰되지 않았다.

### 2) Key Multivariable Associations (Full models)
공통적으로 `RTI`와 `STI` 증가는 두 결과 모두에서 불량 예후와 유의하게 연관되었다(OR<1, p<0.001). `witnessed`와 `shockable`은 일관되게 유리한 예후와 연관되었고, `defib_success` 역시 good CPC와 생존입원 모두에서 유의한 개선 인자였다. `TTI`는 통계적으로 유의했으나(각 outcome p<0.001), 해석 시 selection 및 transport-system bias 가능성을 고려해야 한다.

대표 OR (full model):
- Good CPC: shockable OR 7.82, witnessed OR 1.79, defib_success OR 1.64, STI OR 0.88/min, RTI OR 0.90/min.
- Survival to admission: shockable OR 3.14, witnessed OR 1.77, defib_success OR 1.69, STI OR 0.91/min, RTI OR 0.91/min.

## Figures
### Figure 1. Overall model performance (ROC AUC and PR-AUC, 5-fold CV)
![Figure 1: Overall SALS model performance](figure_overall_model_performance.png)

### Figure 2. Key predictor effects in full models (adjusted OR with 95% CI)
![Figure 2: Key predictors forest plot](figure_overall_key_predictors_full.png)

### Figure 3. Good CPC model diagnostics (PR and calibration)
![Figure 3A: Good CPC full PR curve](sals_overall_goodcpc_full_pr_curve.png)
![Figure 3B: Good CPC full calibration](sals_overall_goodcpc_full_calibration_plot.png)
![Figure 3C: Good CPC reduced PR curve](sals_overall_goodcpc_reduced_pr_curve.png)
![Figure 3D: Good CPC reduced calibration](sals_overall_goodcpc_reduced_calibration_plot.png)

### Figure 4. Survival to admission model diagnostics (PR and calibration)
![Figure 4A: SurvAdm full PR curve](sals_overall_survadm_full_pr_curve.png)
![Figure 4B: SurvAdm full calibration](sals_overall_survadm_full_calibration_plot.png)
![Figure 4C: SurvAdm reduced PR curve](sals_overall_survadm_reduced_pr_curve.png)
![Figure 4D: SurvAdm reduced calibration](sals_overall_survadm_reduced_calibration_plot.png)

## Data Sources
- `sals_overall_pr_calibration_summary.csv`
- `sals_overall_full_vs_reduced_variables.csv`
- `sals_overall_full_vs_reduced_comparison.md`
