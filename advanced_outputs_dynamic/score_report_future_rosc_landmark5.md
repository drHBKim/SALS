# Future ROSC Scoring System (Landmark 5 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.811774 0.441611 0.181007    0.160802 6735         5 regularized_logistic_onehot_scorecard
validation_2022_2023 0.666001 0.345235 0.209655    0.192092 4982         5 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
