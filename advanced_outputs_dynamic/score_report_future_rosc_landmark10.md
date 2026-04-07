# Future ROSC Scoring System (Landmark 10 min)

## Model performance

             dataset      auc    auprc    brier  event_rate    n  landmark                                 model
derivation_2015_2021 0.805654 0.367706 0.185879    0.135846 6500        10 regularized_logistic_onehot_scorecard
validation_2022_2023 0.663963 0.278753 0.196145    0.157262 4661        10 regularized_logistic_onehot_scorecard

## How to use
- Sum points from scorecard according to patient categories at the landmark.
- Convert total score to predicted risk using score-risk lookup table.
