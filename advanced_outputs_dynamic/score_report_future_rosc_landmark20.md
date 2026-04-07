# Future ROSC Scoring System (Landmark 20 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.785375 0.222387 0.195205    0.073339 4786        20 regularized_logistic_onehot_scorecard
validation_2022_2023 0.618323 0.152811 0.205474    0.079309 2257        20 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
