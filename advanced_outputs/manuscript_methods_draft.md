# Methods (Draft)

## Study design and data source
본 연구는 SALS 통합 데이터(`SALS2022_ver1.0.recovered.csv`)를 이용한 후향적 관찰연구이다. 분석 단위는 환자 단위 케이스이며, 결과변수는 신경학적 예후(`goodcpc`)로 정의하였다.

## Study population
1. Main cohort: `SALS=1` 이면서 `x_shkble=1`(shockable rhythm)인 환자.
2. ECPR subgroup: Main cohort 중 `ECMO=1` 환자.
3. 결과변수는 `goodcpc`가 1(좋은 신경학적 예후) 또는 2(나쁜 신경학적 예후)인 경우만 포함하였다.

## Variables
- Outcome: `goodcpc` (1 vs 2)
- Exposures:
  - `x_defib_num` (현장 제세동 횟수)
  - `STI` (Scene Time Interval, 분)
  - `CPRtime` (현장 CPR 시간, 분)
- Baseline characteristics(Table 1): `g_age`, `g_sex`, `REGION`, `x_public`, `x_wit`, `x_bcpr`, `RTI`(신고→현장도착 시간), `TTI`(현장출발→병원도착 시간), 과거력(`hypertension`, `diabetes`, `stroke`, `Puldz`, `heart_disease`, `LC`, `cancer`, `CRF`)을 포함하였다. 요청에 따라 `YEAR`는 baseline 표에서 제외하였다.
- Multivariable model candidate covariates:
  - 연속형: `g_age`, `YEAR`, `RTI`(신고→현장도착 시간), `TTI`(현장출발→병원도착 시간)
  - 범주형: `REGION`, `g_sex`, `x_public`, `x_wit`, `x_bcpr`
  - 과거력: `hypertension`, `diabetes`, `stroke`, `Puldz`, `heart_disease`, `LC`, `cancer`, `CRF`

`x_ecg`는 이미 코호트 정의에서 shockable로 제한했기 때문에 중복 조정 가능성을 고려해 보정 변수에서 제외하였다.

## Statistical analysis
1. 기술통계(Table 1): 연속형 변수는 평균(표준편차), 범주형 변수는 빈도(%)로 제시하였다.
2. 주 분석(Table 2): 노출별 다변량 로지스틱 회귀로 adjusted OR(95% CI) 산출.
3. 비선형성 평가: restricted cubic spline(df=4) 모델을 적합하고 선형모델 대비 likelihood ratio test(LRT) 수행.
4. 시각화(Figure): spline 기반 예측 확률 곡선(95% CI) 제시.
5. 모델 안정성: 소표본/희귀 범주/수렴 실패 시 공변량을 단계적으로 축소하는 fallback 전략을 사용.

## Missing data
결측치는 대치하지 않고 노출별 complete-case 분석을 수행했다.

## Software
Python(`pandas`, `statsmodels`, `scipy`, `matplotlib`, `patsy`) 기반으로 분석했다.
