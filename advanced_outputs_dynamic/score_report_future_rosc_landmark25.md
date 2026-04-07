# Future ROSC Scoring System (Landmark 25 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.784438 0.179643 0.194711    0.055054 3324        25 regularized_logistic_onehot_scorecard
validation_2022_2023 0.566514 0.083458 0.186679    0.052734 1024        25 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
