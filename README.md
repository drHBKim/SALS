# SALS

SALS 데이터셋을 이용한 병원전 심정지 분석 작업 저장소입니다. 현재 저장소에는 원본 데이터, 변수 사전, 분석 스크립트, 스크리닝 결과, 다변량 회귀 결과, 장면 의사결정 모델 결과가 함께 포함되어 있습니다.

## Repository overview

- `SALS2022_ver1.0.csv`, `SALS2022_ver1.0.recovered.csv`: 원본 분석 데이터
- `SALS2022_data_dictionary.csv`, `SALS2022_codebook_mapping.tsv`: 변수 사전 및 매핑
- `analysis_sals_advanced.py`: shockable 코호트와 ECPR subgroup의 주요 다변량 분석
- `analysis_sals_shockable.py`: 초기 shockable 분석 스크립트
- `analysis_scene_decision_model.py`: 현장 의사결정용 점수 모델 개발
- `analysis_scene_model_validation.py`: 장면 모델 내부 검증
- `advanced_outputs/`: 표, 그림, 요약 문서, 모델 결과 파일

## Main analyses

1. Main cohort: `SALS=1` and `x_shkble=1`
2. ECPR subgroup: main cohort 중 `ECMO=1`
3. Primary outcome: `goodcpc` (1 vs 2)
4. Main exposures: `x_defib_num`, `STI`, `CPRtime`
5. Modeling: multivariable logistic regression and restricted cubic spline

대표 결과 요약은 다음 문서에서 확인할 수 있습니다.

- `research_prelim_results.md`
- `advanced_outputs/advanced_summary.md`
- `advanced_outputs/manuscript_methods_draft.md`
- `advanced_outputs/manuscript_results_display.md`

## Running the analysis

권장 환경은 Python 3 계열입니다. 주요 패키지는 아래와 같습니다.

- `pandas`
- `numpy`
- `statsmodels`
- `scipy`
- `matplotlib`
- `patsy`

예시 실행:

```bash
python analysis_sals_advanced.py
python analysis_scene_decision_model.py
python analysis_scene_model_validation.py
```

분석 결과는 주로 `advanced_outputs/` 아래에 생성됩니다.

## Data sensitivity

이 저장소는 현재 원본 데이터 파일을 포함하고 있습니다. 데이터 사전과 원본 CSV를 기준으로 보면 케이스 식별에 활용될 수 있는 열이 포함되어 있습니다. 예시는 아래와 같습니다.

- `NUM`
- `YRNUM`
- `g_call_day`
- `g_call_time`
- `key_sn`
- `gugub_n`

또한 환자 단위 예측 결과 파일인 `advanced_outputs/scene_model_scored_patients.csv`도 개별 환자 행 단위 정보를 포함합니다. 저장소를 공개 전환하거나 외부 공유할 계획이 있다면, 식별 가능 변수 제거 또는 비식별화 버전 분리가 필요합니다.

세부 검토 메모는 `DATA_SENSITIVITY_REVIEW.md`에 정리했습니다.

## Current recommendation

- 현재처럼 private 저장소로 유지하는 편이 안전합니다.
- public 전환 전에는 원본 데이터와 환자 단위 결과 파일을 분리하거나 제거하는 편이 좋습니다.
- 재현성 공개가 목적이면 비식별 샘플 데이터 또는 분석용 파생 테이블만 별도 공개하는 구성이 적절합니다.