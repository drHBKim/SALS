# Future ROSC Scoring System (Landmark 55 min)

## Model performance

             dataset  auc  auprc    brier  event_rate  n  landmark                                 model
derivation_2015_2021  1.0    1.0 0.035708    0.068966 29        55 regularized_logistic_onehot_scorecard
validation_2022_2023  NaN    0.0 0.023594    0.000000  6        55 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
