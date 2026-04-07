# Full vs Reduced Model Comparison (SALS overall)

## Performance

| outcome | model | n_model | event_rate | auc_apparent | auc_cv_5fold | brier_apparent | brier_cv_5fold |
| --- | --- | --- | --- | --- | --- | --- | --- |
| goodcpc | full | 3455.0 | 0.205 | 0.873 | 0.869 | 0.108 | 0.110 |
| goodcpc | reduced | 16045.0 | 0.059 | 0.936 | 0.934 | 0.034 | 0.035 |
| survadm | full | 3452.0 | 0.386 | 0.817 | 0.813 | 0.166 | 0.168 |
| survadm | reduced | 16033.0 | 0.198 | 0.759 | 0.758 | 0.127 | 0.127 |

## Variable Effects (focused)

| outcome | variable | OR_full | LCL_full | UCL_full | p_full | OR_reduced | LCL_reduced | UCL_reduced | p_reduced |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| goodcpc | RTI | 0.895 | 0.867 | 0.924 | 0.000 | 0.900 | 0.876 | 0.924 | 0.000 |
| goodcpc | STI | 0.879 | 0.865 | 0.894 | 0.000 | 0.874 | 0.863 | 0.885 | 0.000 |
| goodcpc | TTI | 1.029 | 1.014 | 1.044 | 0.000 | 1.034 | 1.022 | 1.046 | 0.000 |
| goodcpc | defib_success | 1.636 | 1.286 | 2.082 | 0.000 |  |  |  |  |
| goodcpc | female | 0.637 | 0.475 | 0.853 | 0.002 | 0.724 | 0.580 | 0.903 | 0.004 |
| goodcpc | g_age | 0.954 | 0.947 | 0.961 | 0.000 | 0.957 | 0.952 | 0.963 | 0.000 |
| goodcpc | hx_dm | 0.698 | 0.517 | 0.943 | 0.019 | 0.756 | 0.596 | 0.959 | 0.021 |
| goodcpc | hx_heart | 1.458 | 1.146 | 1.853 | 0.002 | 1.517 | 1.237 | 1.860 | 0.000 |
| goodcpc | shockable | 7.824 | 5.167 | 11.847 | 0.000 | 18.316 | 14.893 | 22.526 | 0.000 |
| goodcpc | witnessed | 1.794 | 1.421 | 2.265 | 0.000 | 2.123 | 1.758 | 2.564 | 0.000 |
| goodcpc | x_defib_num | 0.955 | 0.905 | 1.008 | 0.092 |  |  |  |  |
| survadm | RTI | 0.906 | 0.884 | 0.929 | 0.000 | 0.930 | 0.917 | 0.942 | 0.000 |
| survadm | STI | 0.909 | 0.899 | 0.920 | 0.000 | 0.937 | 0.931 | 0.942 | 0.000 |
| survadm | TTI | 1.035 | 1.021 | 1.049 | 0.000 | 1.034 | 1.027 | 1.041 | 0.000 |
| survadm | defib_success | 1.690 | 1.393 | 2.051 | 0.000 |  |  |  |  |
| survadm | female | 0.737 | 0.592 | 0.917 | 0.006 | 1.026 | 0.932 | 1.130 | 0.603 |
| survadm | g_age | 0.967 | 0.961 | 0.972 | 0.000 | 0.974 | 0.971 | 0.977 | 0.000 |
| survadm | hx_dm | 0.910 | 0.730 | 1.136 | 0.405 | 0.966 | 0.869 | 1.074 | 0.521 |
| survadm | hx_heart | 1.460 | 1.202 | 1.775 | 0.000 | 1.228 | 1.099 | 1.373 | 0.000 |
| survadm | shockable | 3.139 | 2.539 | 3.882 | 0.000 | 3.518 | 3.173 | 3.901 | 0.000 |
| survadm | witnessed | 1.775 | 1.488 | 2.116 | 0.000 | 2.092 | 1.913 | 2.289 | 0.000 |
| survadm | x_defib_num | 0.931 | 0.893 | 0.970 | 0.001 |  |  |  |  |

원본 파일:
- sals_overall_full_vs_reduced_performance.csv
- sals_overall_full_vs_reduced_variables.csv
