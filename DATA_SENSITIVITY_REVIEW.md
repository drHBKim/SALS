# Data Sensitivity Review

## Scope

현재 저장소에는 분석 코드뿐 아니라 원본 데이터와 환자 단위 파생 결과 파일이 함께 포함되어 있습니다. 이 문서는 GitHub 업로드 상태를 기준으로 식별 가능성 위험을 빠르게 점검하기 위한 메모입니다.

## Files reviewed

- `SALS2022_ver1.0.csv`
- `SALS2022_ver1.0.recovered.csv`
- `SALS2022_data_dictionary.csv`
- `advanced_outputs/scene_model_scored_patients.csv`

## Potentially identifying fields in raw data

데이터 사전과 원본 헤더 기준으로 아래 열은 직접 식별자 또는 준식별자로 해석될 수 있습니다.

- `NUM`: 아이디
- `YRNUM`: 연도+일련번호(케이스 ID)
- `g_call_day`: 신고년월일
- `g_call_time`: 신고시간
- `key_sn`: 재난번호
- `gugub_n`: 구급일지 일련번호
- `g_fs`: 지역소방서

이 조합은 이름이나 주민번호가 없더라도 사건 시점과 기관 정보를 통해 재식별 위험을 높일 수 있습니다.

## Patient-level derived output

`advanced_outputs/scene_model_scored_patients.csv`는 직접 식별자는 보이지 않지만, 환자 단위 행을 유지한 채 연령, 시간 변수, 제세동 수, 예측확률을 포함하고 있습니다. 원본 데이터와 연결 가능한 환경에서는 재식별 위험이 남습니다.

## Risk assessment

- Private repository: 상대적으로 수용 가능하지만 접근 권한 관리 필요
- Public repository: 현재 상태로는 권장하지 않음

## Recommended actions before public release

1. 원본 CSV/XLSX를 저장소에서 제거하거나 별도 비공개 저장소로 분리
2. 식별 가능 열을 제거한 비식별 분석용 데이터셋 별도 생성
3. 환자 단위 결과 파일 대신 집계 테이블과 figure만 공개
4. README에 데이터 공개 제한 및 사용 조건 명시

## Current status

현재 GitHub 저장소는 private로 업로드되어 있으며, 공개 전환 전 추가 정리가 필요합니다.