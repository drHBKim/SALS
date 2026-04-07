# Dynamic Prediction Manuscript Draft (English)

## Methods
We performed a retrospective cohort study of adult non-traumatic OHCA patients treated with SALS from 2015 to 2023. To align with dynamic prehospital decision-making, we constructed a 0-60 minute landmark-stacked dataset (5-minute intervals). Candidate predictors included Utstein core factors (age, witnessed arrest, bystander CPR, initial rhythm), time variables (RTI, TTI, call-to-compression), treatment-timing indicators up to each landmark (epinephrine/amiodarone/IV/defibrillation by landmark), and personalization factors (detailed location place2, family first responder, region, comorbidities).

CatBoost was used for model development. Temporal split was 2015-2021 for derivation and 2022-2023 for validation. Consistent with the study aim, downstream variables (ED/in-hospital variables) were excluded.

## Results
In the best no-downstream model (maximal_with_proxies_0_60_catboost), validation AUROC was **0.941** for future prehospital ROSC and **0.911** for Good CPC. Validation AUPRC was **0.878** for future prehospital ROSC and **0.504** for Good CPC.

Compared with the strict personalized model, the maximal (no downstream) model showed improved discrimination for both outcomes (Table 1, Figure 1).

## Table 1. Main Performance for Future ROSC and Good CPC (No Downstream Variables)

     outcome           outcome_label                         model_name             model_label  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc Future prehospital ROSC  strict_personalized_0_60_catboost     Strict personalized    44174    22421          0.153428   0.767225     0.414673     0.117446
future_frosc Future prehospital ROSC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44174    22421          0.153428   0.941032     0.878185     0.037449
 goodcpc_bin                Good CPC  strict_personalized_0_60_catboost     Strict personalized    44169    22421          0.028768   0.876090     0.353108     0.028305
 goodcpc_bin                Good CPC maximal_with_proxies_0_60_catboost Maximal (no downstream)    44169    22421          0.028768   0.911121     0.504106     0.022946

Table 1 caption: Performance comparison between strict personalized and maximal (no downstream) models in temporal validation (2022-2023).

## Figure 1. AUROC Comparison Between Models

![Figure 1](figure_future_goodcpc_auc_compare.png)

Figure 1 caption: The maximal (no downstream) model demonstrated higher AUROC than the strict personalized model for both future prehospital ROSC and Good CPC.
