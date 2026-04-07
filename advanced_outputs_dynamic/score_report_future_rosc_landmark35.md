# Future ROSC Scoring System (Landmark 35 min)

## Model performance

             dataset      auc    auprc    brier  event_rate   n  landmark                                 model
derivation_2015_2021 0.870261 0.182825 0.157720    0.039320 941        35 regularized_logistic_onehot_scorecard
validation_2022_2023 0.546012 0.043832 0.111371    0.029762 168        35 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
