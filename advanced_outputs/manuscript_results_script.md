# Results Script (Draft)

## 1) Cohort construction
Main 코호트(SALS 시행 + shockable)는 2,982명이었고, 좋은 신경학적 예후(`goodcpc=1`) 비율은 27.7%였다. ECPR 서브그룹은 147명이었고, 좋은 신경학적 예후 비율은 31.3%였다.

## 2) Baseline characteristics (Table 1)
Table 1에는 `YEAR`를 제외하고, Utstein 스타일 핵심 변수(`g_age`, `g_sex`, `x_public`, `x_wit`, `x_bcpr`, `RTI`[신고→현장도착 시간], `TTI`[현장출발→병원도착 시간])와 과거력(`hypertension`, `diabetes`, `stroke`, `Puldz`, `heart_disease`, `LC`, `cancer`, `CRF`)을 포함하였다.

Main 코호트에서 좋은 예후군은 나이가 더 낮았고, 제세동 횟수/현장 체류 시간/현장 CPR 시간이 더 짧은 경향을 보였다.

## 3) Multivariable models (Table 2)
공변량 후보(`g_age`, `YEAR`, `RTI`[신고→현장도착 시간], `TTI`[현장출발→병원도착 시간], `REGION`, `g_sex`, `x_public`, `x_wit`, `x_bcpr`, 과거력 변수들)를 포함해 모델을 적합했고, 수렴 안정성을 위해 단계적 fallback을 적용했다.

### Main cohort
- `x_defib_num`: OR 0.790 (0.757-0.824), p=1.91e-27
- `STI`: OR 0.866 (0.853-0.879), p=2.13e-79
- `CPRtime`: OR 0.839 (0.825-0.853), p=8.71e-92

### ECPR subgroup
- `x_defib_num`: OR 0.892 (0.763-1.043), p=0.153
- `STI`: OR 0.898 (0.838-0.961), p=0.00206
- `CPRtime`: OR 0.880 (0.824-0.941), p=0.000169

## 4) Non-linearity
Main 코호트에서 세 노출 모두 spline 기반 비선형성이 관찰되었고(LRT p: `x_defib_num`=0.0309, `STI`=0.00938, `CPRtime`=0.00014), ECPR에서는 `x_defib_num`에서 비선형 신호가 관찰되었으나(`p=0.0175`) `STI`와 `CPRtime`에서는 뚜렷한 비선형 근거가 약했다(`p=0.335`, `p=0.157`).

## 5) Interpretation
Main 코호트에서는 제세동 횟수, STI, CPRtime이 증가할수록 좋은 신경학적 예후의 오즈가 감소하는 일관된 방향을 보였다. ECPR에서도 유사한 방향성을 보였으나, 일부 노출은 통계적 유의성이 제한적이었다.

## 6) Caution
본 연구는 관찰자료 분석으로 confounding by indication 가능성이 있으며, 인과효과로 직접 해석할 수 없다.
