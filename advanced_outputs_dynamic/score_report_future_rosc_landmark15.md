# Future ROSC Scoring System (Landmark 15 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.802650 0.292126 0.188363    0.101452 5924        15 regularized_logistic_onehot_scorecard
validation_2022_2023 0.639657 0.205883 0.199426    0.115312 3729        15 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
