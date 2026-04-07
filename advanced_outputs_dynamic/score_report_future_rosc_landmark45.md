# Future ROSC Scoring System (Landmark 45 min)

## Model performance

             dataset     auc    auprc    brier  event_rate   n  landmark                                 model
derivation_2015_2021 0.96558 0.505944 0.097227    0.054795 146        45 regularized_logistic_onehot_scorecard
validation_2022_2023     NaN 0.000000 0.033718    0.000000  19        45 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
