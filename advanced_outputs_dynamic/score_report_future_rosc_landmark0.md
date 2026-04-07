# Future ROSC Scoring System (Landmark 0 min)

## Model performance

             dataset      auc    auprc    brier  event_rate     n  landmark                                 model
derivation_2015_2021 0.790368 0.470422 0.187423    0.187766 13405         0 regularized_logistic_onehot_scorecard
validation_2022_2023 0.675619 0.386746 0.201962    0.208456  5109         0 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
