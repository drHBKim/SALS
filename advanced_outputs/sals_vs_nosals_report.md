# SALS vs No-SALS adjusted comparison

## Crude event rates

| outcome | group | n | event_rate |
| --- | --- | --- | --- |
| goodcpc | SALS | 16473 | 0.0590664 |
| goodcpc | No-SALS | 15814 | 0.0531807 |
| survadm | SALS | 16461 | 0.198408 |
| survadm | No-SALS | 15825 | 0.176493 |
| surdc | SALS | 16467 | 0.100443 |
| surdc | No-SALS | 15823 | 0.0886052 |

## Adjusted effect of SALS (OR for SALS vs No-SALS)

| outcome_name | model | n_model | event_rate | or_sals_vs_nosals | lcl95 | ucl95 | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| goodcpc | multivariable_base | 22832 | 0.0578136 | 0.707409 | 0.615604 | 0.812904 | 1.05677e-06 |
| goodcpc | multivariable_extended_with_RTI_STI_TTI | 21220 | 0.0579642 | 1.27369 | 1.08087 | 1.5009 | 0.00387104 |
| goodcpc | IPTW_sensitivity | 22832 | 0.0578136 | 0.731735 | 0.643333 | 0.832285 | 1.98889e-06 |
| survadm | multivariable_base | 22832 | 0.194508 | 1.02106 | 0.945018 | 1.10322 | 0.597605 |
| survadm | multivariable_extended_with_RTI_STI_TTI | 21220 | 0.196795 | 1.44379 | 1.31744 | 1.58226 | 3.83458e-15 |
| survadm | IPTW_sensitivity | 22832 | 0.194508 | 1.00279 | 0.934238 | 1.07638 | 0.938459 |
| surdc | multivariable_base | 22832 | 0.0967064 | 0.922271 | 0.829692 | 1.02518 | 0.133812 |
| surdc | multivariable_extended_with_RTI_STI_TTI | 21220 | 0.0975495 | 1.57505 | 1.38877 | 1.78633 | 1.50681e-12 |
| surdc | IPTW_sensitivity | 22832 | 0.0967064 | 0.927325 | 0.841599 | 1.02178 | 0.127366 |

## Extended model only (requested)

| outcome_name | n_model | event_rate | or_sals_vs_nosals | lcl95 | ucl95 | p_value |
| --- | --- | --- | --- | --- | --- | --- |
| goodcpc | 21220 | 0.0579642 | 1.27369 | 1.08087 | 1.5009 | 0.00387104 |
| survadm | 21220 | 0.196795 | 1.44379 | 1.31744 | 1.58226 | 3.83458e-15 |
| surdc | 21220 | 0.0975495 | 1.57505 | 1.38877 | 1.78633 | 1.50681e-12 |

## 1:1 Propensity Score Matching (extended covariates)

| outcome_name | n_pairs | event_rate_treat | event_rate_ctrl | or_matched | lcl95 | ucl95 | p_mcnemar | mean_abs_ps_diff | caliper |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| goodcpc | 10057 | 0.058765 | 0.0581684 | 1.0112 | 0.897352 | 1.1395 | 0.878859 | 0.000266652 | 0.325052 |
| survadm | 10057 | 0.203838 | 0.192702 | 1.07191 | 1.00039 | 1.14854 | 0.0506492 | 0.000266652 | 0.325052 |

### Matched cohort re-adjusted OR (extended covariates)

| outcome_name | n_pairs | n_model | or_matched_adjusted | lcl95 | ucl95 | p_value |
| --- | --- | --- | --- | --- | --- | --- |
| goodcpc | 10057 | 20114 | 1.24263 | 1.04664 | 1.47531 | 0.0131178 |
| survadm | 10057 | 20114 | 1.45797 | 1.29955 | 1.6357 | 1.32276e-10 |

### Matching balance (SMD)

| outcome_name | variable | smd_before | smd_after |
| --- | --- | --- | --- |
| goodcpc | g_age | -0.0972746 | -0.0975046 |
| goodcpc | RTI | -0.239875 | -0.238926 |
| goodcpc | STI | 0.948965 | 0.988205 |
| goodcpc | TTI | -0.120088 | -0.118573 |
| survadm | g_age | -0.0972746 | -0.0975046 |
| survadm | RTI | -0.239875 | -0.238926 |
| survadm | STI | 0.948965 | 0.988205 |
| survadm | TTI | -0.120088 | -0.118573 |

## Interpretation (Extended model + PSM)
- goodcpc (확장모델): SALS군 OR 1.274 (95% CI 1.081-1.501, p=0.004)로 유리한 방향.
- goodcpc (PSM 1:1, pair-level): OR 1.011 (95% CI 0.897-1.140, McNemar p=0.879)로 유리한 방향.
- goodcpc (PSM 1:1 후 재보정): OR 1.243 (95% CI 1.047-1.475, p=0.013)로 유리한 방향.
- survadm (확장모델): SALS군 OR 1.444 (95% CI 1.317-1.582, p=<0.001)로 유리한 방향.
- survadm (PSM 1:1, pair-level): OR 1.072 (95% CI 1.000-1.149, McNemar p=0.051)로 유리한 방향.
- survadm (PSM 1:1 후 재보정): OR 1.458 (95% CI 1.300-1.636, p=<0.001)로 유리한 방향.
- surdc (확장모델): SALS군 OR 1.575 (95% CI 1.389-1.786, p=<0.001)로 유리한 방향.
