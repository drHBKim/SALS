# Scene Decision Model (SALS+shockable)

- Cohort n: 2982
- Model dataset n (complete-case): 2432
- Event rate (goodcpc=1): 0.280
- In-sample AUC: 0.832
- Selected variables (L1 + refit): g_age, RTI, STI, TTI, x_defib_num, defib_success, female, public_place, witnessed, bystander_cpr, hx_dm, hx_heart

## Files
- scene_model_variable_importance.csv
- scene_model_score_table.csv
- scene_model_risk_by_score.csv
- scene_model_scored_patients.csv

## Internal Validation
- 5-fold CV AUC: 0.826
- Bootstrap optimism-corrected AUC: 0.828
- 5-fold CV Brier: 0.145
- Bootstrap optimism-corrected Brier: 0.144
- Validation summary: `scene_model_validation_summary.md`
- Calibration plot: `scene_model_calibration_plot.png`
