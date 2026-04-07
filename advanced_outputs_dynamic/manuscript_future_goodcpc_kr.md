# 동적 예측모델 결과 원고(국문)

## Methods
2015-2023년 SALS 시행 성인 비외상성 OHCA 환자를 대상으로 후향적 코호트 분석을 수행하였다. 시간경과 기반 의사결정을 반영하기 위해 0-60분(5분 간격) landmark stacked dataset을 구축하였다. 예측변수는 Utstein 핵심변수(연령, 목격, bystander CPR, 초기 리듬), 시간변수(RTI, TTI, call-to-compression), 현장 처치 시점(에피네프린/아미오다론/IV/제세동의 landmark 이전 시행 여부), 개인화 변수(장소 세분화 place2, 가족 최초반응자, 지역, 과거력)로 구성하였다.

모델은 CatBoost를 사용하였고, 2015-2021년을 개발군, 2022-2023년을 시간적 검증군으로 분리했다. 연구계획 취지에 맞춰 downstream 변수(ED/입원 후 변수)는 제외했다.

## Results
최대 성능 모델(maximal_with_proxies_0_60_catboost)에서 검증군 기준 Future prehospital ROSC AUROC는 **0.941**, Good CPC AUROC는 **0.911**였다. AUPRC는 Future prehospital ROSC **0.878**, Good CPC **0.504**였다.

Strict personalized 모델 대비 maximal(no downstream) 모델에서 두 outcome 모두 분별력이 향상되었다(Table 1, Figure 1).

## Table 1. Main Performance for Future ROSC and Good CPC (No Downstream Variables)

     outcome           outcome_label                         model_name             model_label  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc Future prehospital ROSC  strict_personalized_0_60_catboost     Strict personalized    44174    22421          0.153428   0.767225     0.414673     0.117446
future_frosc Future prehospital ROSC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44174    22421          0.153428   0.941032     0.878185     0.037449
 goodcpc_bin                Good CPC  strict_personalized_0_60_catboost     Strict personalized    44169    22421          0.028768   0.876090     0.353108     0.028305
 goodcpc_bin                Good CPC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44169    22421          0.028768   0.911121     0.504106     0.022946

Table 1 caption: 시간적 검증군(2022-2023) 기준으로 strict personalized 모델과 maximal(no downstream) 모델의 성능을 비교하였다.

## Figure 1. AUROC Comparison Between Models

![Figure 1](figure_future_goodcpc_auc_compare.png)

Figure 1 caption: Future prehospital ROSC와 Good CPC에서 maximal(no downstream) 모델이 strict personalized 모델보다 높은 AUROC를 보였다.
