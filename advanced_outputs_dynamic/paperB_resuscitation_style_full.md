# The clinical significance of late prehospital ROSC in adult OHCA: a 2015-2023 SALS registry study

## Abstract
### Background
Prehospital return of spontaneous circulation (ROSC) is a widely used intermediate endpoint in out-of-hospital cardiac arrest (OHCA), but its clinical meaning may differ according to when ROSC is achieved. We aimed to evaluate whether late prehospital ROSC retains meaningful downstream prognostic value for survival, neurological recovery, and circulatory stability.

### Methods
We performed a retrospective registry study of adult non-traumatic OHCA patients treated with smart advanced life support (SALS) between 2015 and 2023. The analysis was restricted to patients with prehospital ROSC and valid time-to-first-ROSC data. Time to first ROSC was categorized as <10, 10-14, 15-19, 20-24, 25-29, and >=30 min. Outcomes were survival to discharge, good neurological recovery (cerebral performance category [CPC] 1-2), sustained ROSC to emergency department arrival, and prehospital rearrest. Multivariable logistic regression models adjusted for age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, transport time interval, and region.

### Results
Later ROSC was associated with progressively lower odds of favorable outcomes. Compared with ROSC achieved within <10 min, ROSC at >=30 min was associated with markedly lower odds of survival to discharge (OR 0.126, 95% CI 0.078-0.205) and good neurological recovery (OR 0.104, 95% CI 0.055-0.197). In contrast, later ROSC was associated with higher odds of prehospital rearrest (OR 2.404, 95% CI 1.532-3.772). Across interaction analyses, the direction of association was broadly consistent without strong evidence of major effect modification.

### Conclusions
Late prehospital ROSC is not uniformly futile, but its clinical value is substantially attenuated as ROSC is delayed. ROSC timing should therefore be interpreted together with downstream stability and neurological outcomes rather than as an isolated binary endpoint.

**Keywords:** OHCA; ROSC; time-to-ROSC; neurological outcome; rearrest; prehospital resuscitation

## 1. Introduction
Prehospital return of spontaneous circulation (ROSC) is one of the most frequently reported intermediate endpoints in out-of-hospital cardiac arrest (OHCA) research and quality assessment. In both clinical care and registry analyses, achievement of ROSC is often regarded as a sign of successful field resuscitation. However, ROSC is not a uniform endpoint. Some patients achieve early and durable ROSC with favorable downstream recovery, whereas others achieve ROSC only after prolonged resuscitation and remain vulnerable to rearrest, in-hospital death, or poor neurological outcome.

This distinction is clinically important. In practice, any ROSC may be interpreted as a favorable turning point, but the timing of ROSC probably carries prognostic information beyond the simple presence or absence of circulation. A late ROSC may still represent partial clinical success, but its implications for sustained stabilization and neurologically favorable survival may differ substantially from those of early ROSC.

Although prolonged resuscitation is generally associated with worse outcomes, fewer studies have specifically examined the downstream clinical meaning of time to first prehospital ROSC among patients who actually achieve ROSC in the field. In particular, it remains important to determine whether late ROSC still carries clinically meaningful potential, or whether it more often reflects transient circulation return with limited neurological benefit and greater physiological instability.

Accordingly, we examined the association between time to first prehospital ROSC and multiple downstream outcomes in a large SALS-treated adult OHCA registry. We hypothesized that later ROSC would be associated with progressively lower survival and good neurological recovery, while being associated with greater rearrest vulnerability. Our objective was not to label late ROSC as futile, but to clarify how ROSC timing should be interpreted clinically beyond the binary ROSC endpoint itself.

## 2. Methods
### 2.1 Study design and population
This was a retrospective registry-based cohort study of adult patients (>=18 years) with non-traumatic OHCA treated with smart advanced life support (SALS) between 2015 and 2023. For the present analysis, we restricted the cohort to patients who achieved prehospital ROSC and had valid data for time to first ROSC.

### 2.2 Exposure and outcomes
The primary exposure was time to first prehospital ROSC, categorized a priori as <10, 10-14, 15-19, 20-24, 25-29, and >=30 min, using <10 min as the reference category. These intervals were selected to preserve clinical interpretability and to reflect progressively delayed ROSC in a way that remains intuitive for prehospital resuscitation decision-making and reporting.

The primary outcomes were survival to hospital discharge and good neurological recovery, defined as cerebral performance category (CPC) 1-2 at discharge. Additional outcomes were sustained ROSC to emergency department arrival and prehospital rearrest. Sustained ROSC to emergency department arrival was intended to reflect stability of field ROSC through transfer of care, whereas rearrest captured recurrent loss of circulation after initial ROSC during the prehospital phase.

### 2.3 Statistical analysis
Primary inferential analyses used multivariable logistic regression models with binomial likelihood and logit link for each outcome: survival to discharge, good neurological recovery, sustained ROSC to emergency department arrival, and prehospital rearrest. Covariates included time-to-first prehospital ROSC category, age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, transport time interval, and region fixed effects.

Because the main clinical question concerned how delayed ROSC categories compared with early ROSC, categorical models were prespecified as the primary inferential approach. To complement these analyses and visualize the continuous relationship between ROSC timing and downstream outcomes, we additionally fitted exploratory restricted cubic spline models using `bs(t_rosc, df=4)`.

Effect-modifier analyses tested interactions between ROSC-time category and key clinical modifiers including initial shockable rhythm, witnessed arrest, bystander CPR, and long transport time interval. To preserve clinical interpretability and reduce optimism from future-state information, the primary inferential models did not use proxy-augmented or downstream-augmented machine-learning features.

All analyses were performed in Python 3.14.3. Main packages were pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, statsmodels 0.14.6, patsy 1.0.2, scikit-learn 1.8.0, matplotlib 3.10.8, and catboost 1.2.10.

## 3. Results
### 3.1 Baseline characteristics (overall SALS cohort context)
Table 1 provides overall cohort context for the SALS registry across the full study period and temporal subperiods.

| Cohort | Patients, n | Age, mean (y) | Female, % | Witnessed arrest, % | Bystander CPR, % | Initial shockable rhythm, % | Public location, % | Hypertension, % | Diabetes, % | Prior stroke, % | Heart disease, % | Tuberculosis, % | Liver cirrhosis proxy, % | Cancer, % | Response time interval, median (min) | Scene time interval, median (min) | Transport time interval, median (min) | Prehospital ROSC, % | Survival to discharge, % | Good CPC, % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Overall cohort, 2015-2023 | 19,156 | 68.705 | 35.1 | 48.0 | 65.2 | 17.7 | 19.0 | 34.3 | 24.7 | 8.6 | 18.1 | 0.3 | 0.1 | 9.8 | 6.0 | 17.0 | 4.0 | 21.9 | 10.0 | 5.7 |
| Derivation period, 2015-2021 | 13,995 | 68.516 | 35.1 | 48.3 | 63.8 | 18.1 | 15.2 | 32.9 | 23.5 | 8.4 | 18.1 | 0.3 | 0.1 | 9.3 | 4.0 | 13.0 | 2.0 | 22.0 | 9.8 | 5.9 |
| Temporal validation period, 2022-2023 | 5,161 | 69.217 | 35.2 | 47.4 | 69.0 | 16.4 | 29.0 | 38.3 | 27.8 | 9.1 | 18.2 | 0.3 | 0.1 | 11.0 | 8.0 | 20.0 | 7.0 | 21.6 | 10.4 | 5.3 |

### 3.2 Downstream outcomes according to time to first prehospital ROSC
A graded pattern was observed across time-to-first-ROSC categories. As ROSC was achieved later, crude rates of survival to discharge and good neurological recovery decreased, whereas crude rearrest frequency increased.

| Outcome | Time to first ROSC | Patients in analysis, n | Event rate |
|---|---|---:|---:|
| Survival to discharge | <10 min | 1,058 | 0.647 |
| Survival to discharge | 10-14 min | 959 | 0.361 |
| Survival to discharge | 15-19 min | 738 | 0.248 |
| Survival to discharge | 20-24 min | 421 | 0.211 |
| Survival to discharge | 25-29 min | 207 | 0.174 |
| Survival to discharge | >=30 min | 163 | 0.147 |
| Good neurological recovery (CPC 1-2) | <10 min | 1,059 | 0.518 |
| Good neurological recovery (CPC 1-2) | 10-14 min | 960 | 0.192 |
| Good neurological recovery (CPC 1-2) | 15-19 min | 738 | 0.106 |
| Good neurological recovery (CPC 1-2) | 20-24 min | 421 | 0.097 |
| Good neurological recovery (CPC 1-2) | 25-29 min | 207 | 0.063 |
| Good neurological recovery (CPC 1-2) | >=30 min | 165 | 0.079 |
| Sustained ROSC to emergency department arrival | <10 min | 913 | 0.007 |
| Sustained ROSC to emergency department arrival | 10-14 min | 821 | 0.005 |
| Sustained ROSC to emergency department arrival | 15-19 min | 619 | 0.026 |
| Sustained ROSC to emergency department arrival | 20-24 min | 358 | 0.022 |
| Sustained ROSC to emergency department arrival | 25-29 min | 179 | 0.028 |
| Sustained ROSC to emergency department arrival | >=30 min | 145 | 0.007 |
| Prehospital rearrest | <10 min | 647 | 0.485 |
| Prehospital rearrest | 10-14 min | 686 | 0.659 |
| Prehospital rearrest | 15-19 min | 525 | 0.678 |
| Prehospital rearrest | 20-24 min | 296 | 0.669 |
| Prehospital rearrest | 25-29 min | 147 | 0.707 |
| Prehospital rearrest | >=30 min | 118 | 0.712 |

### 3.3 Adjusted association between later ROSC and clinically relevant outcomes
In multivariable analyses, later ROSC remained strongly associated with lower probabilities of favorable outcomes. Relative to ROSC within <10 min, progressively delayed ROSC categories showed stepwise attenuation in the odds of survival to discharge and good neurological recovery. In contrast, delayed ROSC was associated with higher odds of rearrest. Associations for sustained ROSC to emergency department arrival were less stable and should be interpreted cautiously because of sparse events.

| Outcome | Time to first ROSC | Adjusted OR vs <10 min | 95% CI, lower | 95% CI, upper | P value | Model n |
|---|---|---:|---:|---:|---:|---:|
| Survival to discharge | 10-14 min | 0.488 | 0.398 | 0.599 | 0.000 | 3,546 |
| Survival to discharge | 15-19 min | 0.310 | 0.245 | 0.391 | 0.000 | 3,546 |
| Survival to discharge | 20-24 min | 0.231 | 0.172 | 0.310 | 0.000 | 3,546 |
| Survival to discharge | 25-29 min | 0.197 | 0.131 | 0.298 | 0.000 | 3,546 |
| Survival to discharge | >=30 min | 0.126 | 0.078 | 0.205 | 0.000 | 3,546 |
| Good neurological recovery (CPC 1-2) | 10-14 min | 0.346 | 0.272 | 0.441 | 0.000 | 3,550 |
| Good neurological recovery (CPC 1-2) | 15-19 min | 0.196 | 0.144 | 0.266 | 0.000 | 3,550 |
| Good neurological recovery (CPC 1-2) | 20-24 min | 0.169 | 0.114 | 0.250 | 0.000 | 3,550 |
| Good neurological recovery (CPC 1-2) | 25-29 min | 0.110 | 0.059 | 0.208 | 0.000 | 3,550 |
| Good neurological recovery (CPC 1-2) | >=30 min | 0.104 | 0.055 | 0.197 | 0.000 | 3,550 |
| Sustained ROSC to emergency department arrival | 10-14 min | 0.529 | 0.141 | 1.984 | 0.345 | 3,035 |
| Sustained ROSC to emergency department arrival | 15-19 min | 3.149 | 1.120 | 8.856 | 0.030 | 3,035 |
| Sustained ROSC to emergency department arrival | 20-24 min | 2.669 | 0.844 | 8.440 | 0.095 | 3,035 |
| Sustained ROSC to emergency department arrival | 25-29 min | 3.808 | 1.038 | 13.977 | 0.044 | 3,035 |
| Sustained ROSC to emergency department arrival | >=30 min | 0.947 | 0.108 | 8.312 | 0.961 | 3,035 |
| Prehospital rearrest | 10-14 min | 2.042 | 1.607 | 2.594 | 0.000 | 2,419 |
| Prehospital rearrest | 15-19 min | 2.138 | 1.645 | 2.779 | 0.000 | 2,419 |
| Prehospital rearrest | 20-24 min | 1.946 | 1.423 | 2.660 | 0.000 | 2,419 |
| Prehospital rearrest | 25-29 min | 2.417 | 1.597 | 3.658 | 0.000 | 2,419 |
| Prehospital rearrest | >=30 min | 2.404 | 1.532 | 3.772 | 0.000 | 2,419 |

### 3.4 Effect-modifier analysis
Across tested modifiers, we found no convincing evidence that the relationship between delayed ROSC and major outcomes differed substantially by initial shockable rhythm, witnessed status, bystander CPR, or transport burden. These findings support the overall consistency of the main association across clinically relevant subgroups.

| Outcome model | Potential modifier | Model n | Maximum interaction P value |
|---|---|---:|---:|
| Survival to discharge | Initial shockable rhythm | 3,581 | 0.315 |
| Survival to discharge | Witnessed arrest | 3,570 | 0.731 |
| Survival to discharge | Bystander CPR | 3,561 | 0.889 |
| Survival to discharge | Long transport time interval | 3,576 | 0.956 |
| Good neurological recovery | Initial shockable rhythm | 3,585 | 0.909 |
| Good neurological recovery | Witnessed arrest | 3,574 | 0.925 |
| Good neurological recovery | Bystander CPR | 3,565 | 0.945 |
| Good neurological recovery | Long transport time interval | 3,580 | 0.730 |
| Sustained ROSC to emergency department arrival | Witnessed arrest | 3,059 | 1.000 |
| Sustained ROSC to emergency department arrival | Bystander CPR | 3,050 | 0.998 |
| Prehospital rearrest | Initial shockable rhythm | 2,450 | 0.936 |
| Prehospital rearrest | Witnessed arrest | 2,440 | 0.915 |
| Prehospital rearrest | Bystander CPR | 2,431 | 0.978 |
| Prehospital rearrest | Long transport time interval | 2,447 | 0.655 |

### 3.5 Variable-level odds ratios (including covariates)
Covariate-level ORs were additionally extracted from the same multivariable models.
Key-term table (time-category and confounder terms, excluding region fixed effects): `table6_late_rosc_model_term_or_key_labeled.csv` and markdown version `table6_late_rosc_model_term_or_key_labeled.md`.
Full term table (including region fixed effects): `table6_late_rosc_model_term_or_full.csv`.

Representative covariate ORs:
For survival to discharge, initial shockable rhythm was associated with higher odds (OR 5.251, 95% CI 4.417-6.242), witnessed arrest with higher odds (OR 1.322, 95% CI 1.108-1.577), and older age with lower odds (OR 0.983 per year, 95% CI 0.977-0.988).
For good neurological recovery, initial shockable rhythm was associated with higher odds (OR 11.636, 95% CI 9.250-14.639), witnessed arrest with higher odds (OR 1.404, 95% CI 1.114-1.771), female sex with lower odds (OR 0.736, 95% CI 0.569-0.953), and older age with lower odds (OR 0.967 per year, 95% CI 0.960-0.973).

## 4. Discussion
In this registry-based analysis of SALS-treated adult OHCA patients with prehospital ROSC, we found that the timing of first ROSC carried important prognostic meaning beyond the binary achievement of ROSC itself. Later ROSC was associated with a stepwise decline in survival to discharge and good neurological recovery, while the risk of prehospital rearrest increased. These findings suggest that late ROSC should not be interpreted as equivalent to early ROSC simply because circulation was transiently restored.

Our findings are clinically relevant for two reasons. First, they reinforce that prehospital ROSC is a heterogeneous endpoint. Achieving ROSC in the field remains meaningful, but its downstream significance depends in part on when ROSC occurs. A patient achieving ROSC after substantial resuscitation delay may still survive, but the likelihood of neurologically favorable recovery is markedly reduced compared with that of a patient achieving early ROSC. Second, the higher rearrest burden observed with later ROSC indicates that delayed ROSC may represent a more fragile physiological state rather than a stable transition toward recovery.

This interpretation may help refine how ROSC is reported and discussed in prehospital cardiac arrest research. Studies that treat all ROSC equally risk obscuring clinically meaningful differences in patient trajectory. From a systems perspective, time to ROSC may therefore serve as an important contextual descriptor when comparing resuscitation performance, patient severity, and downstream outcomes. From a clinical perspective, ROSC timing may help frame expectations during prehospital-to-hospital handoff and early post-resuscitation management.

Importantly, the present study should not be interpreted as showing that late ROSC is futile. Some patients with delayed ROSC still survived and some achieved good neurological recovery. Rather, our results indicate that the clinical value of ROSC becomes progressively attenuated with delay, especially with respect to neurologically intact survival. This distinction is useful because it avoids an overly binary interpretation of field ROSC while still acknowledging its strong time-sensitive prognostic gradient.

The current findings also provide a more nuanced interpretation of ROSC as an endpoint in observational and systems-level resuscitation research. Prehospital ROSC remains a valuable benchmark, but it should ideally be contextualized by timing, durability, and downstream outcomes. A delayed ROSC may still indicate a reversible arrest physiology in some patients, yet it may also identify a subgroup with increased instability and limited neurological reserve.

The sustained ROSC to emergency department outcome should be interpreted more cautiously. Event counts were relatively low, and confidence intervals were wide, limiting stable inference for that endpoint. We therefore consider the findings for survival, good neurological recovery, and rearrest to be the more robust and clinically informative components of the present analysis.

This study has several limitations. First, it was retrospective and observational, and residual confounding is possible despite multivariable adjustment. Second, the analysis was restricted to SALS-treated patients and may not generalize directly to systems with different prehospital protocols, transport practices, or post-resuscitation pathways. Third, time to first ROSC, although clinically intuitive, may be influenced by unmeasured factors related to arrest severity, treatment responsiveness, scene logistics, or documentation accuracy. Fourth, several clinically relevant in-hospital factors were outside the scope of the current prehospital-focused analysis. Finally, because this study was designed to prioritize interpretable clinical inference, we intentionally did not incorporate proxy-augmented or downstream-augmented predictive features that might have increased apparent performance at the cost of deployability and interpretability.

Despite these limitations, the study has notable strengths. It used a large contemporary SALS registry, focused on a clinically intuitive and operationally relevant exposure, and examined not only survival and neurological recovery but also downstream circulatory stability through rearrest and sustained ROSC outcomes. This framework helps move the interpretation of ROSC beyond a simple yes/no endpoint toward a more clinically meaningful understanding of post-ROSC trajectory.

## 5. Conclusions
Among adult non-traumatic OHCA patients who achieved prehospital ROSC during SALS, later time to first ROSC was associated with substantially lower odds of survival to discharge and good neurological recovery, together with higher rearrest risk. Late prehospital ROSC is therefore not uniformly futile, but it should be interpreted as a time-sensitive and stability-sensitive endpoint rather than as a uniformly favorable binary marker.

## Figures
### Figure 1. Time-to-first-ROSC spline curves
![Figure 1](figure4_late_rosc_spline.png)

### Figure 2. Yearly trend (supplementary context)
![Figure 2](supp_figure_yearly_trend.png)

## Figure legends
**Figure 1. Time-to-first-ROSC spline curves.** Restricted cubic spline associations between time to first prehospital ROSC and adjusted probabilities of key downstream outcomes, including survival to discharge, good neurological recovery, sustained ROSC to emergency department arrival, and prehospital rearrest, among SALS-treated adult non-traumatic OHCA patients with prehospital ROSC.

**Figure 2. Yearly trend (supplementary context).** Annual descriptive trends in major outcomes across study years, presented to contextualize system-level temporal changes during the SALS study period.

## Table legends
**Table 1. Baseline characteristics of the SALS cohort context.** Baseline demographic, Utstein, comorbidity, and interval characteristics of the overall 2015-2023 SALS cohort and temporal subperiods, provided as cohort context for the late-ROSC analysis population.

**Table 2. Downstream outcomes according to time to first prehospital ROSC.** Unadjusted event rates for survival to discharge, good neurological recovery, sustained ROSC to emergency department arrival, and prehospital rearrest according to prespecified time-to-first-ROSC categories (<10, 10-14, 15-19, 20-24, 25-29, and >=30 min).

**Table 3. Adjusted association between later ROSC and clinically relevant outcomes.** Multivariable logistic regression results showing adjusted odds ratios and 95% confidence intervals for each time-to-first-ROSC category versus <10 min, with adjustment for core prehospital confounders.

**Table 4. Effect-modifier analysis.** Interaction tests evaluating whether the association between time to first prehospital ROSC and outcomes differed by initial shockable rhythm, witnessed arrest, bystander CPR, or transport burden.

**Table 5 (supplementary files). Variable-level ORs from late-ROSC models.** `table6_late_rosc_model_term_or_key_labeled.csv` reports time-category and covariate odds ratios in reader-friendly clinical labels (excluding region fixed effects), and `table6_late_rosc_model_term_or_full.csv` reports all model terms including region fixed effects.
