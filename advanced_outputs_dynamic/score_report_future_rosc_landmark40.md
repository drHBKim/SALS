# Future ROSC Scoring System (Landmark 40 min)

## Model performance

             dataset      auc   auprc    brier  event_rate   n  landmark                                 model
derivation_2015_2021 0.930833 0.28476 0.123502    0.034667 375        40 regularized_logistic_onehot_scorecard
validation_2022_2023      NaN 0.00000 0.084857    0.000000  51        40 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
