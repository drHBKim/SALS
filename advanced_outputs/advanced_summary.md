# Advanced SALS Analysis Summary

## Models
- Outcome: goodcpc (1 vs 2)
- Cohorts: Main(SALS=1 & shockable), ECPR(Main & ECMO=1)
- Covariates candidates: g_age, YEAR, RTI, TTI, REGION, g_sex, x_public, x_wit, x_bcpr, and comorbidities(hypertension/diabetes/stroke/Puldz/heart_disease/LC/cancer/CRF) with stability fallback
- Exposure models: linear logit + restricted cubic spline (df=4)

## Table 2 Highlights
### Main
- x_defib_num: n=2428, OR=0.789 (0.755-0.824), p=5.88e-26, LRT(spline vs linear) p=0.0208
- STI: n=1931, OR=0.867 (0.851-0.884), p=2.26e-48, LRT(spline vs linear) p=0.000109
- CPRtime: n=2368, OR=0.838 (0.824-0.853), p=1.62e-87, LRT(spline vs linear) p=0.000801

### ECPR
- x_defib_num: n=120, OR=0.925 (0.781-1.095), p=0.363, LRT(spline vs linear) p=0.00429
- STI: n=137, OR=0.897 (0.837-0.961), p=0.00199, LRT(spline vs linear) p=0.328
- CPRtime: n=116, OR=0.882 (0.822-0.945), p=0.000385, LRT(spline vs linear) p=0.103

