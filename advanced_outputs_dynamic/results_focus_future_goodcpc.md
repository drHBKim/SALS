# Focused Results: Future ROSC and Good CPC

## Methods (focused)
- Cohort: 2015-2023 SALS-treated adults, temporal split 2015-2021(train) vs 2022-2023(validation).
- Model: CatBoost with 0-60 min (5-min bins) time features + personalized factors (place2, fam responder, witnessed relation proxies, region, rhythm, comorbidities).
- Downstream variables excluded (no ED/hospital treatment variables).

## Performance

     outcome                             model_name  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc focused_no_downstream_maximal_catboost    44174    22421          0.153428   0.945811     0.880357     0.036813
 goodcpc_bin focused_no_downstream_maximal_catboost    44169    22421          0.028768   0.880973     0.466373     0.025392

## Figures
- ROC/PR: `figure_focus_future_goodcpc_roc_pr.png`
- Feature importance: `figure_focus_future_goodcpc_feature_importance.png`
