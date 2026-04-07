# Methods and Results (Future ROSC and Good CPC)

## Methods
2015-2023 SALS 시행 성인 비외상성 OHCA 환자를 대상으로 후향적 코호트 분석을 수행하였다. 동적 예측을 위해 0-60분(5분 간격) landmark 기반 stacked dataset을 구성하였고, 각 landmark 시점까지 이용 가능한 변수만 사용하였다. 변수는 (1) Utstein 핵심변수(연령, 목격, bystander CPR, 초기 리듬, 장소), (2) 시간변수(RTI, TTI, call-to-compression), (3) 처치 시점 기반 변수(에피네프린/아미오다론/IV/제세동의 landmark 이전 시행 여부), (4) 개인화 변수(발생장소 세분화 place2, 가족 최초반응자, 지역, 과거력)로 구성하였다.

모델은 CatBoost를 사용했으며, 시간적 검증을 위해 2015-2021년을 개발군, 2022-2023년을 검증군으로 분리하였다. 본 분석은 연구계획의 동적 의사결정 목적에 맞춰 downstream 변수(ED/입원 후 변수)는 제외하였다.

## Results
No-downstream 최대성능 모델(`maximal_with_proxies_0_60_catboost`)에서 검증군 기준 Future prehospital ROSC AUROC는 **0.941**, Good CPC AUROC는 **0.911**였다.

Strict personalized 모델 대비 maximal(no downstream) 모델은 두 outcome 모두 분별력이 향상되었다(Figure 1).

## Table 1. Main Performance (No Downstream Variables)

     outcome           outcome_label                         model_name             model_label  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc Future prehospital ROSC  strict_personalized_0_60_catboost     Strict personalized    44174    22421          0.153428   0.767225     0.414673     0.117446
future_frosc Future prehospital ROSC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44174    22421          0.153428   0.941032     0.878185     0.037449
 goodcpc_bin                Good CPC  strict_personalized_0_60_catboost     Strict personalized    44169    22421          0.028768   0.876090     0.353108     0.028305
 goodcpc_bin                Good CPC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44169    22421          0.028768   0.911121     0.504106     0.022946

## Figure 1. AUROC Comparison
![Figure 1](figure_future_goodcpc_auc_compare.png)
