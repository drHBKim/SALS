# Future ROSC Scoring System (Landmark 30 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.832110 0.176528 0.176173    0.041515 1927        30 regularized_logistic_onehot_scorecard
validation_2022_2023 0.432828 0.065182 0.178227    0.042394  401        30 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
