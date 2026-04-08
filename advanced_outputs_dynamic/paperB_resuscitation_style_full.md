# Time from CPR initiation to prehospital ROSC and downstream outcomes after adult OHCA: a 2015-2023 SALS registry study

## Abstract
### Background
Prehospital return of spontaneous circulation (ROSC) is a widely used intermediate endpoint in out-of-hospital cardiac arrest (OHCA), but its clinical significance may differ according to when ROSC is achieved. We evaluated whether time from CPR initiation to prehospital ROSC retains clinically meaningful prognostic value for neurological recovery and other downstream outcomes after ROSC.

### Methods
We performed a retrospective registry study of adult non-traumatic OHCA patients treated with smart advanced life support (SALS) between 2015 and 2023. The analysis was restricted to patients with prehospital ROSC and usable time from CPR initiation to first ROSC; values >60 min were excluded as implausible extremes. Time to ROSC was categorized as <10, 10-14, 15-19, 20-24, 25-29, and >=30 min. The primary outcome was good neurological recovery (cerebral performance category [CPC] 1-2). Secondary outcomes were prehospital rearrest, survival to hospital admission, and survival to discharge. Multivariable logistic regression models adjusted for age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, transport time interval, and region.

### Results
Later ROSC was associated with progressively worse downstream outcomes. Good neurological recovery fell from 58.0% in the <10 min group to 6.8% in the >=30 min group, while survival to hospital admission and survival to discharge also decreased across later ROSC categories. Compared with ROSC within <10 min, ROSC at >=30 min was associated with lower odds of good neurological recovery (OR 0.081, 95% CI 0.046-0.143), survival to hospital admission (OR 0.332, 95% CI 0.238-0.463), and survival to discharge (OR 0.140, 95% CI 0.095-0.206), and with higher odds of prehospital rearrest (OR 5.024, 95% CI 3.237-7.797). Interaction analyses showed no strong evidence of major effect modification.

### Conclusions
Time from CPR initiation to prehospital ROSC carries substantial prognostic information even among patients who achieve ROSC in the field. Late prehospital ROSC is not uniformly futile, but it should be interpreted together with neurological outcome, subsequent survival, and post-ROSC instability rather than as an isolated binary endpoint.

**Keywords:** OHCA; ROSC; time-to-ROSC; neurological outcome; rearrest; prehospital resuscitation

## 1. Introduction
Prehospital return of spontaneous circulation (ROSC) is one of the most frequently reported intermediate endpoints in out-of-hospital cardiac arrest (OHCA) research and quality assessment, and Utstein-style reporting frameworks continue to treat ROSC and downstream survival outcomes as core descriptors of resuscitation performance [1]. In both clinical care and registry analyses, achievement of ROSC is often regarded as a sign of successful field resuscitation. However, ROSC is not a uniform endpoint. Some patients achieve early and durable ROSC with favorable downstream recovery, whereas others achieve ROSC only after prolonged resuscitation and remain vulnerable to rearrest, in-hospital death, or poor neurological outcome.

This distinction is clinically important. In practice, any ROSC may be interpreted as a favorable turning point, but the timing of ROSC probably carries prognostic information beyond the simple presence or absence of circulation. Prior studies of resuscitation duration have shown that favorable neurological outcome declines rapidly as CPR duration lengthens, and that most patients with good outcomes achieve ROSC relatively early in the resuscitation course [2-4]. Similarly, among patients who achieve prehospital ROSC, shorter time-to-ROSC has been associated with higher short-term survival, suggesting that the timing of ROSC contains clinically meaningful information beyond the binary occurrence of ROSC itself [5].

Although prolonged resuscitation is generally associated with worse outcomes, fewer studies have specifically examined the downstream clinical meaning of time to first prehospital ROSC among patients who actually achieve ROSC in the field. In particular, it remains important to determine whether late ROSC still carries clinically meaningful potential, or whether it more often reflects transient circulation return with limited neurological benefit and greater physiological instability.

Accordingly, we examined the association between time to first prehospital ROSC and multiple downstream outcomes in a large SALS-treated adult OHCA registry. We hypothesized that later ROSC would be associated with progressively lower good neurological recovery and lower survival, while being associated with greater rearrest vulnerability. Our objective was not to label late ROSC as futile, but to clarify how ROSC timing should be interpreted clinically beyond the binary ROSC endpoint itself.
## 2. Methods
### 2.1 Study design and population
This was a retrospective registry-based cohort study of adult patients (>=18 years) with non-traumatic OHCA treated with smart advanced life support (SALS) between 2015 and 2023. For the present analysis, we restricted the cohort to patients who achieved prehospital ROSC and had valid data for time to first ROSC.

### 2.2 Exposure and outcomes
The primary exposure was time from CPR initiation to first prehospital ROSC (min), categorized a priori as <10, 10-14, 15-19, 20-24, 25-29, and >=30 min, using <10 min as the reference category. In the analysis dataset, this exposure was operationalized using the available field-level timing variable corresponding to time from CPR initiation to first ROSC. Implausible extreme values exceeding 60 min were excluded from the primary analysis to reduce distortion from outlying tail observations. These intervals were selected to preserve clinical interpretability and to reflect progressively delayed ROSC in a way that remains intuitive for prehospital resuscitation decision-making and reporting [2-5].

The primary outcome was good neurological recovery, defined as cerebral performance category (CPC) 1-2 at discharge, consistent with commonly reported OHCA outcome frameworks [1,3,4,6]. Secondary outcomes were prehospital rearrest, survival to hospital admission, and survival to hospital discharge. Prehospital rearrest captured recurrent loss of circulation after initial ROSC during the prehospital phase [7-10].

### 2.3 Statistical analysis
Primary inferential analyses used multivariable logistic regression models with binomial likelihood and logit link for each outcome: good neurological recovery, prehospital rearrest, survival to hospital admission, and survival to hospital discharge. Covariates included time-to-first prehospital ROSC category, age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, transport time interval, and region fixed effects. Covariate selection was guided by established OHCA prognostic factors and prior duration-focused registry analyses [1-6,11-14].

Because the main clinical question concerned how delayed ROSC categories compared with early ROSC, categorical models were prespecified as the primary inferential approach. To complement these analyses and visualize the continuous relationship between ROSC timing and downstream outcomes, we additionally fitted exploratory restricted cubic spline models using `bs(t_rosc, df=4)`, consistent with prior work examining nonlinear associations between resuscitation duration and favorable outcome [2-5,11].

Effect-modifier analyses tested interactions between ROSC-time category and key clinical modifiers including initial shockable rhythm, witnessed arrest, bystander CPR, and long transport time interval. To preserve clinical interpretability and reduce optimism from future-state information, the primary inferential models did not use proxy-augmented or downstream-augmented machine-learning features.

All analyses were performed in Python 3.14.3. Main packages were pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, statsmodels 0.14.6, patsy 1.0.2, scikit-learn 1.8.0, matplotlib 3.10.8, and catboost 1.2.10.

## 3. Results
Figure 1 summarizes the derivation of the analytic cohort from the overall adult non-traumatic SALS registry. After restricting the dataset to patients with prehospital ROSC and usable time from CPR initiation to first ROSC, and after excluding implausible extreme values >60 min, 3,760 patients were included in the primary study cohort. Outcome-specific analytic samples then varied according to missingness in individual outcome or covariate fields.

### 3.1 Baseline characteristics of the prehospital ROSC cohort
Table 1 summarizes baseline characteristics of patients with prehospital ROSC according to time from CPR initiation to first prehospital ROSC (min). Across progressively later ROSC categories, patients tended to be older, less likely to have an initial shockable rhythm, and less likely to have witnessed arrest or bystander CPR. Scene time interval also increased substantially across ROSC-time categories, consistent with longer on-scene resuscitation before ROSC. After exclusion of extreme values exceeding 60 min, the primary prehospital ROSC cohort included 3,760 patients, with a mean age of 63.1 years, 40.8% shockable rhythm prevalence, 69.3% bystander CPR, and 26.4% good neurological recovery.

| Characteristic | <10 min | 10-14 min | 15-19 min | 20-24 min | 25-29 min | >=30 min | Overall prehospital ROSC cohort |
|---|---:|---:|---:|---:|---:|---:|---:|
| Patients, n | 1,005 | 931 | 779 | 517 | 279 | 249 | 3,760 |
| Age, mean (y) | 58.9 | 62.9 | 65.5 | 66.3 | 64.7 | 64.4 | 63.1 |
| Female, % | 22.9 | 28.6 | 32.9 | 32.5 | 32.6 | 36.1 | 29.3 |
| Witnessed arrest, % | 77.0 | 64.8 | 61.4 | 59.0 | 59.9 | 60.1 | 65.9 |
| Bystander CPR, % | 79.2 | 71.0 | 66.3 | 61.6 | 60.6 | 59.4 | 69.3 |
| Initial shockable rhythm, % | 69.8 | 37.1 | 25.2 | 28.8 | 28.7 | 24.5 | 40.8 |
| Public location, % | 39.1 | 24.4 | 26.3 | 20.3 | 17.9 | 16.5 | 27.0 |
| Hypertension, % | 27.4 | 30.2 | 30.8 | 33.5 | 35.1 | 23.7 | 29.9 |
| Diabetes, % | 16.0 | 18.5 | 21.7 | 22.8 | 24.4 | 20.9 | 19.8 |
| Prior stroke, % | 4.6 | 7.0 | 8.0 | 6.8 | 6.8 | 6.8 | 6.5 |
| Heart disease, % | 21.4 | 18.4 | 17.7 | 19.1 | 17.6 | 15.7 | 18.9 |
| Tuberculosis, % | 0.1 | 0.1 | 0.0 | 0.0 | 0.0 | 0.8 | 0.1 |
| Liver cirrhosis proxy, % | 0.3 | 1.2 | 1.2 | 0.7 | 0.5 | 1.1 | 0.8 |
| Cancer, % | 3.7 | 7.7 | 8.9 | 8.3 | 6.1 | 8.0 | 6.9 |
| Response time interval, median (min) | 7.0 | 7.0 | 7.0 | 7.0 | 8.0 | 8.0 | 7.0 |
| Scene time interval, median (min) | 14.0 | 19.0 | 23.0 | 26.0 | 28.0 | 29.0 | 20.0 |
| Transport time interval, median (min) | 7.0 | 7.0 | 7.0 | 7.0 | 8.0 | 10.0 | 7.0 |
| Survival to discharge, % | 71.1 | 43.9 | 25.6 | 21.3 | 19.7 | 17.8 | 40.7 |
| Good CPC, % | 58.0 | 24.7 | 10.8 | 10.6 | 9.0 | 6.8 | 26.4 |

### 3.2 Downstream outcomes according to time to first prehospital ROSC
A graded pattern was observed across categories of time from CPR initiation to first prehospital ROSC (min). As ROSC was achieved later, crude rates of good neurological recovery, survival to hospital admission, and survival to discharge decreased, whereas crude rearrest frequency increased. Specifically, good neurological recovery declined from 58.0% in the <10 min group to 24.7%, 10.8%, 10.6%, 9.0%, and 6.8% across progressively later categories. Survival to hospital admission declined from 85.7% in the <10 min group to 72.5%, 58.7%, 54.5%, 49.3%, and 56.9% across the later categories, while survival to discharge decreased from 71.1% to 43.9%, 25.6%, 21.3%, 19.7%, and 17.8%. In contrast, prehospital rearrest increased from 39.8% in the earliest ROSC group to 78.2% in the >=30 min group. These descriptive statistics were rechecked against the CPR initiation-to-first ROSC time definition used for cohort stratification. Because outcome-specific missingness differed across variables, the number of patients included in each descriptive outcome analysis was not identical; these outcome-specific denominators are shown directly in Table 2. This pattern was directionally consistent with prior studies showing that favorable outcome is concentrated among patients who achieve ROSC earlier in the resuscitation course [2-5,11,12].

A total of 11 patients with time from CPR initiation to first ROSC exceeding 60 min were excluded as implausible extreme observations in the primary analysis. This trimming had minimal impact on the overall interpretation, but modestly stabilized the extreme tail of the >=30 min category.

| Outcome | Time to first ROSC | Patients with non-missing outcome, n | Event rate |
|---|---|---:|---:|
| Good neurological recovery (CPC 1-2) | <10 min | 1,004 | 0.6 |
| Good neurological recovery (CPC 1-2) | 10-14 min | 931 | 0.2 |
| Good neurological recovery (CPC 1-2) | 15-19 min | 778 | 0.1 |
| Good neurological recovery (CPC 1-2) | 20-24 min | 517 | 0.1 |
| Good neurological recovery (CPC 1-2) | 25-29 min | 279 | 0.1 |
| Good neurological recovery (CPC 1-2) | >=30 min | 249 | 0.1 |
| Prehospital rearrest | <10 min | 488 | 0.4 |
| Prehospital rearrest | 10-14 min | 557 | 0.6 |
| Prehospital rearrest | 15-19 min | 494 | 0.7 |
| Prehospital rearrest | 20-24 min | 311 | 0.7 |
| Prehospital rearrest | 25-29 min | 177 | 0.7 |
| Prehospital rearrest | >=30 min | 174 | 0.8 |
| Survival to hospital admission | <10 min | 1,002 | 0.9 |
| Survival to hospital admission | 10-14 min | 931 | 0.7 |
| Survival to hospital admission | 15-19 min | 777 | 0.6 |
| Survival to hospital admission | 20-24 min | 514 | 0.5 |
| Survival to hospital admission | 25-29 min | 276 | 0.5 |
| Survival to hospital admission | >=30 min | 246 | 0.6 |
| Survival to discharge | <10 min | 1,003 | 0.7 |
| Survival to discharge | 10-14 min | 930 | 0.4 |
| Survival to discharge | 15-19 min | 778 | 0.3 |
| Survival to discharge | 20-24 min | 517 | 0.2 |
| Survival to discharge | 25-29 min | 279 | 0.2 |
| Survival to discharge | >=30 min | 247 | 0.2 |

### 3.3 Adjusted association between later ROSC and clinically relevant outcomes
In multivariable analyses, later ROSC remained strongly associated with lower probabilities of favorable outcomes. Relative to ROSC within <10 min, progressively delayed ROSC categories showed stepwise attenuation in the odds of good neurological recovery, survival to hospital admission, and survival to discharge. For the primary outcome of good neurological recovery, adjusted ORs were 0.368, 0.164, 0.135, 0.099, and 0.081 across increasing ROSC-time categories. Survival to hospital admission also declined with later ROSC, with adjusted ORs of 0.629, 0.378, 0.299, 0.232, and 0.332 across later categories, although the extreme tail was somewhat less monotonic than for neurological recovery or survival to discharge. For survival to discharge, the adjusted OR fell from 0.506 in the 10-14 min category to 0.140 in the >=30 min category. In contrast, delayed ROSC was associated with substantially higher odds of rearrest, with adjusted ORs increasing from 1.926 to 5.024 across later categories.

| Outcome | Time to first ROSC | Adjusted OR vs <10 min | 95% CI, lower | 95% CI, upper | P value | Model n |
|---|---|---:|---:|---:|---:|---:|
| Good neurological recovery (CPC 1-2) | 10-14 min | 0.4 | 0.3 | 0.5 | <0.001 | 3,725 |
| Good neurological recovery (CPC 1-2) | 15-19 min | 0.2 | 0.1 | 0.2 | <0.001 | 3,725 |
| Good neurological recovery (CPC 1-2) | 20-24 min | 0.1 | 0.1 | 0.2 | <0.001 | 3,725 |
| Good neurological recovery (CPC 1-2) | 25-29 min | 0.1 | 0.1 | 0.2 | <0.001 | 3,725 |
| Good neurological recovery (CPC 1-2) | >=30 min | 0.1 | 0.0 | 0.1 | <0.001 | 3,725 |
| Prehospital rearrest | 10-14 min | 1.9 | 1.5 | 2.5 | <0.001 | 2,172 |
| Prehospital rearrest | 15-19 min | 2.8 | 2.1 | 3.8 | <0.001 | 2,172 |
| Prehospital rearrest | 20-24 min | 3.2 | 2.3 | 4.4 | <0.001 | 2,172 |
| Prehospital rearrest | 25-29 min | 3.3 | 2.2 | 4.9 | <0.001 | 2,172 |
| Prehospital rearrest | >=30 min | 5.0 | 3.2 | 7.8 | <0.001 | 2,172 |
| Survival to hospital admission | 10-14 min | 0.6 | 0.5 | 0.8 | <0.001 | 3,713 |
| Survival to hospital admission | 15-19 min | 0.4 | 0.3 | 0.5 | <0.001 | 3,713 |
| Survival to hospital admission | 20-24 min | 0.3 | 0.2 | 0.4 | <0.001 | 3,713 |
| Survival to hospital admission | 25-29 min | 0.2 | 0.2 | 0.3 | <0.001 | 3,713 |
| Survival to hospital admission | >=30 min | 0.3 | 0.2 | 0.5 | <0.001 | 3,713 |
| Survival to discharge | 10-14 min | 0.5 | 0.4 | 0.6 | <0.001 | 3,721 |
| Survival to discharge | 15-19 min | 0.3 | 0.2 | 0.3 | <0.001 | 3,721 |
| Survival to discharge | 20-24 min | 0.2 | 0.1 | 0.2 | <0.001 | 3,721 |
| Survival to discharge | 25-29 min | 0.1 | 0.1 | 0.2 | <0.001 | 3,721 |
| Survival to discharge | >=30 min | 0.1 | 0.1 | 0.2 | <0.001 | 3,721 |

### 3.4 Figure-based depiction of the continuous ROSC-time relationship
Figure 2 complements the category-based analyses by showing the continuous association between time to first prehospital ROSC and adjusted probabilities of the primary and secondary outcomes: good neurological recovery, prehospital rearrest, survival to hospital admission, and survival to discharge. The overlaid spline curves visually reinforce the tabulated findings: favorable outcome probabilities decline most sharply in the earlier portion of the ROSC-time distribution, whereas the probability of prehospital rearrest trends in the opposite direction. Importantly, the figure supports the interpretation that the prognostic effect of ROSC timing is not merely dichotomous or threshold-based, but follows a clinically meaningful gradient across the resuscitation timeline.

### 3.5 Effect-modifier analysis
Across tested modifiers, we found no convincing evidence that the relationship between delayed ROSC and major outcomes differed substantially by initial shockable rhythm, witnessed status, bystander CPR, or transport burden. Interaction P values were uniformly non-significant for good neurological recovery and survival to discharge, suggesting that the adverse prognostic gradient associated with later ROSC was broadly preserved across clinically relevant strata. These findings support the overall consistency of the main association, while remaining compatible with prior studies showing that rhythm, witness status, and bystander CPR influence absolute outcome probabilities after prolonged resuscitation [3,4,11,12].

| Outcome model | Potential modifier | Model n | Maximum interaction P value |
|---|---|---:|---:|
| Good neurological recovery | Initial shockable rhythm | 3,585 | 0.909 |
| Good neurological recovery | Witnessed arrest | 3,574 | 0.925 |
| Good neurological recovery | Bystander CPR | 3,565 | 0.945 |
| Good neurological recovery | Long transport time interval | 3,580 | 0.730 |
| Survival to discharge | Initial shockable rhythm | 3,581 | 0.315 |
| Survival to discharge | Witnessed arrest | 3,570 | 0.731 |
| Survival to discharge | Bystander CPR | 3,561 | 0.889 |
| Survival to discharge | Long transport time interval | 3,576 | 0.956 |
| Prehospital rearrest | Initial shockable rhythm | 2,450 | 0.936 |
| Prehospital rearrest | Witnessed arrest | 2,440 | 0.915 |
| Prehospital rearrest | Bystander CPR | 2,431 | 0.978 |
| Prehospital rearrest | Long transport time interval | 2,447 | 0.655 |

### 3.6 Variable-level odds ratios (including covariates)
Covariate-level ORs were additionally extracted from the same multivariable models. Key-term table (time-category and confounder terms, excluding region fixed effects): `table6_late_rosc_model_term_or_key_labeled.csv` and markdown version `table6_late_rosc_model_term_or_key_labeled.md`. Full term table (including region fixed effects): `table6_late_rosc_model_term_or_full.csv`.

Representative covariate ORs were directionally consistent with established OHCA prognostic literature. For survival to discharge, initial shockable rhythm was associated with higher odds (OR 5.251, 95% CI 4.417-6.242), witnessed arrest with higher odds (OR 1.322, 95% CI 1.108-1.577), and older age with lower odds (OR 0.983 per year, 95% CI 0.977-0.988). For good neurological recovery, initial shockable rhythm was associated with substantially higher odds (OR 11.636, 95% CI 9.250-14.639), witnessed arrest with higher odds (OR 1.404, 95% CI 1.114-1.771), female sex with lower odds (OR 0.736, 95% CI 0.569-0.953), and older age with lower odds (OR 0.967 per year, 95% CI 0.960-0.973) [6,13,14].
## 4. Discussion
In this registry-based analysis of SALS-treated adult OHCA patients with prehospital ROSC, the timing of first ROSC carried important prognostic meaning beyond the binary achievement of ROSC itself. Later ROSC was associated with a stepwise decline in the primary outcome of good neurological recovery, together with less favorable secondary outcomes including lower survival to hospital admission, lower survival to discharge, and a substantially higher risk of prehospital rearrest. The principal implication of these findings is that prehospital ROSC should not be interpreted as a uniform marker of success. Rather, even among patients who achieve ROSC in the field, the time required to obtain ROSC continues to convey clinically relevant information about downstream trajectory.

Our findings reinforce that prehospital ROSC is a heterogeneous endpoint. Achieving ROSC in the field remains clinically meaningful, but its downstream significance depends in part on when ROSC occurs. A patient achieving ROSC after substantial resuscitation delay may still survive, but the likelihood of neurologically favorable recovery is markedly reduced compared with that of a patient achieving early ROSC. In parallel, the higher rearrest burden observed with later ROSC suggests that delayed ROSC may represent not only slower restoration of circulation, but also a more fragile and unstable post-ROSC physiological state.

This point is important because much of the prior literature has focused on overall resuscitation duration or termination-of-resuscitation thresholds [2-4,11,15-17]. By contrast, the present study specifically examines patients who already achieved prehospital ROSC and asks what the timing of that ROSC means for downstream outcomes. In that sense, our study extends the literature from the question of whether ROSC occurs to the question of how ROSC should be interpreted once it occurs. This distinction is clinically relevant because it adds granularity to a commonly reported endpoint that is often treated as binary in both registry reporting and practical communication [1,18].

These findings are broadly consistent with prior work showing that favorable neurological outcome decreases rapidly as resuscitation duration increases and that most patients with good outcomes achieve ROSC relatively early [2-4]. They also complement data from de Graaf et al., who reported that among patients with prehospital ROSC, shorter time-to-ROSC was strongly associated with 30-day survival and that most survivors achieved ROSC within the first 15 min of EMS resuscitation [5]. In our analysis, the rearrest association remained strong and showed a clear gradient across later ROSC categories, supporting the interpretation that delayed ROSC may identify a subgroup with particularly unstable post-resuscitation physiology. Thus, the contribution of the present study is not simply to confirm that “later is worse,” but to show that late ROSC is associated with both diminished neurological benefit and increased post-ROSC instability.

From a clinical and systems perspective, these results support a more nuanced interpretation of ROSC as an outcome measure. Studies that treat all ROSC equally may obscure clinically meaningful differences in patient trajectory. Time from CPR initiation to ROSC may therefore serve as an important contextual descriptor when comparing resuscitation performance, patient severity, and downstream outcomes. During prehospital-to-hospital handoff, ROSC timing may also help frame expectations regarding neurological prognosis and early post-resuscitation instability. An early ROSC and a delayed ROSC should not necessarily be interpreted as equivalent signals simply because both satisfy the same binary ROSC definition.

Importantly, the present study should not be interpreted as showing that late ROSC is futile. Some patients with delayed ROSC still survived and some achieved good neurological recovery. Rather, our results indicate that the clinical value of ROSC becomes progressively attenuated with delay, especially with respect to neurologically intact survival. This framing is important because it avoids an overly deterministic interpretation while still acknowledging that ROSC timing adds clinically meaningful prognostic resolution beyond the mere presence of circulation.

This study has several limitations. It was retrospective and observational, and residual confounding is possible despite multivariable adjustment [13,14]. The analysis was restricted to SALS-treated patients and may not generalize directly to systems with different prehospital protocols, transport practices, TOR rules, or post-resuscitation pathways [1,6,15-17]. Time from CPR initiation to first ROSC, although clinically intuitive, was operationalized from registry timing data and may be influenced by documentation variability as well as unmeasured factors related to arrest severity, treatment responsiveness, and scene logistics. In-hospital factors were beyond the scope of the current prehospital-focused analysis. Finally, because this study prioritized interpretable clinical inference, we intentionally did not incorporate proxy-augmented or downstream-augmented predictive features that might have increased apparent performance at the cost of deployability and interpretability.

Despite these limitations, the study has notable strengths. It used a large contemporary SALS registry, focused on a clinically intuitive and operationally relevant exposure, and examined not only survival and neurological recovery but also post-ROSC instability through rearrest. This framework helps move the interpretation of ROSC beyond a simple yes/no endpoint toward a more clinically meaningful understanding of post-ROSC trajectory. In practical terms, our findings support reporting and interpreting prehospital ROSC together with its timing rather than considering ROSC alone as a sufficient summary of early resuscitation success.
## 5. Conclusions
Among adult non-traumatic OHCA patients who achieved prehospital ROSC during SALS, later time to first ROSC was associated with substantially lower odds of the primary outcome of good neurological recovery, together with less favorable secondary outcomes including lower survival to hospital admission, lower survival to discharge, and higher rearrest risk. Late prehospital ROSC is therefore not uniformly futile, but it should be interpreted as a time-sensitive and stability-sensitive endpoint rather than as a uniformly favorable binary marker.

## Figures
### Main manuscript figures
#### Figure 1. Study flow chart
```mermaid
%%{init: {'flowchart': {'curve': 'linear'}} }%%
flowchart TD
    A[Adult non-traumatic SALS cohort, 2015-2023\nn = 21,225] --> B[Prehospital ROSC\nn = 4,651]
    B --> C[Usable CPR-to-ROSC time\nn = 3,771]
    C --> C2[Primary analytic cohort\nAfter excluding >60 min\nn = 3,760]
    C2 --> D[Descriptive analyses\nTable 1-2\nn = 3,760]
    C2 --> E[Adjusted survival model\nn = 3,721]
    C2 --> F[Adjusted good CPC model\nn = 3,725]
    C2 --> G[Adjusted rearrest model\nn = 2,172]
    C2 --> H[Spline analysis\nFigure 2\nn = 3,760]
```

#### Figure 2. Time-to-first-ROSC spline curves
![Figure 2](figure4_late_rosc_spline.png)

### Supplementary figure
#### Supplementary Figure 1. Yearly trend
![Supplementary Figure 1](supp_figure_yearly_trend.png)

## Figure legends
**Figure 1. Study flow chart.** Simplified flow diagram showing progression from the overall adult non-traumatic SALS cohort to the prehospital ROSC study cohort with usable time from CPR initiation to first ROSC, followed by the outcome-specific analytic samples used for the main descriptive, adjusted, and spline analyses.

**Figure 2. Time-to-first-ROSC spline curves.** Restricted cubic spline associations between time to first prehospital ROSC and adjusted probabilities of the primary and secondary outcomes—good neurological recovery, prehospital rearrest, survival to hospital admission, and survival to discharge—displayed together on a single panel among SALS-treated adult non-traumatic OHCA patients with prehospital ROSC.

**Supplementary Figure 1. Yearly trend.** Annual descriptive trends in major outcomes across study years, presented to contextualize system-level temporal changes during the SALS study period.

## Table legends
### Main manuscript tables
**Table 1. Baseline characteristics of the prehospital ROSC cohort according to time from CPR initiation to first ROSC (min).** Baseline demographic, Utstein, comorbidity, and interval characteristics of patients with prehospital ROSC, stratified by prespecified categories of time from CPR initiation to first ROSC and summarized for the overall prehospital ROSC cohort.

**Table 2. Primary and secondary outcomes according to time from CPR initiation to first prehospital ROSC (min).** Unadjusted event rates for good neurological recovery, prehospital rearrest, survival to hospital admission, and survival to discharge according to prespecified categories of time from CPR initiation to first ROSC (<10, 10-14, 15-19, 20-24, 25-29, and >=30 min). Because missingness differed across outcome variables, the number of patients contributing to each outcome-specific analysis was not identical; therefore, Table 2 reports the non-missing denominator for each outcome-category combination.

**Table 3. Adjusted association between later ROSC and primary/secondary outcomes.** Multivariable logistic regression results showing adjusted odds ratios and 95% confidence intervals for each category of time from CPR initiation to first ROSC versus <10 min, with adjustment for core prehospital confounders.

### Supplementary tables
**Supplementary Table 1. Expanded baseline and cohort-context variables.** Extended descriptive baseline characteristics, if a journal-specific wider supplementary baseline table is preferred.

**Supplementary Table 2. Effect-modifier analysis.** Interaction tests evaluating whether the association between time to first prehospital ROSC and outcomes differed by initial shockable rhythm, witnessed arrest, bystander CPR, or transport burden.

**Supplementary Table 3. Variable-level ORs from late-ROSC models.** `table6_late_rosc_model_term_or_key_labeled.csv` reports time-category and covariate odds ratios in reader-friendly clinical labels (excluding region fixed effects), and `table6_late_rosc_model_term_or_full.csv` reports all model terms including region fixed effects.

## Suggested submission packaging (Resuscitation-oriented)
### Main manuscript
- Title page
- Abstract
- Main text
  - Introduction
  - Methods
  - Results
  - Discussion
  - Conclusions
- Main tables
  - Table 1. Baseline characteristics
  - Table 2. Downstream outcomes by ROSC timing
  - Table 3. Adjusted association between ROSC timing and outcomes
- Main figures
  - Figure 1. Study flow chart
  - Figure 2. Time-to-first-ROSC spline curves

### Supplementary appendix
- Supplementary Figure 1. Yearly trend
- Supplementary Table 1. Expanded baseline/cohort context table if needed
- Supplementary Table 2. Effect-modifier analysis
- Supplementary Table 3. Full covariate-level OR tables
- Additional statistical notes if required by the target journal

## Suggested journal positioning
### Primary target journals
1. **Resuscitation**
2. **Resuscitation Plus**
3. **American Journal of Emergency Medicine**
4. **Clinical and Experimental Emergency Medicine**
5. **Prehospital Emergency Care**

### Practical submission strategy
- First submission: **Resuscitation**
- First fallback: **Resuscitation Plus**
- Practical alternatives: **AJEM** or **CEEM**

## Cover letter positioning draft
This manuscript evaluates the clinical significance of time to first prehospital ROSC in a large contemporary SALS-treated OHCA registry. Rather than treating ROSC as a simple binary endpoint, the study examines whether delayed ROSC retains meaningful downstream prognostic value for survival, neurological recovery, and circulatory stability. We believe this question is directly relevant to resuscitation clinicians and investigators because ROSC is frequently reported as a marker of success, yet its timing and durability are less often interpreted in a clinically nuanced way.

Our findings show that later ROSC is not uniformly futile, but is associated with progressively lower odds of survival and good neurological recovery together with higher rearrest risk. We believe the manuscript will be of interest to readers of resuscitation-focused journals because it helps refine interpretation of a widely used prehospital endpoint and provides clinically actionable context for field ROSC beyond its binary occurrence.

## Resuscitation submission package draft

### 1. Suggested title page draft
**Manuscript title**  
Time from CPR initiation to prehospital ROSC and downstream outcomes after adult OHCA: a 2015-2023 SALS registry study

**Alternative title options**  
1. Time to prehospital ROSC and downstream outcomes after adult OHCA: a 2015-2023 SALS registry study  
2. Delayed prehospital ROSC and post-resuscitation outcomes in adult OHCA: a SALS registry study  
3. Clinical implications of delayed prehospital ROSC after adult OHCA  
4. Time from CPR initiation to prehospital ROSC and neurological recovery after adult OHCA  
5. Delayed prehospital ROSC, survival, and rearrest after adult OHCA: a registry-based study

**Short title**  
Time to prehospital ROSC after OHCA

**Article type**  
Original Article

**Keywords**  
OHCA; ROSC; time-to-ROSC; neurological outcome; rearrest; prehospital resuscitation

**Word count targets (practical draft guidance)**  
- Abstract: keep concise and journal-style structured
- Main text: prioritize compact Introduction and focused Discussion
- Main tables/figures: 3 tables + 2 main figures

**Suggested author-role framing**  
- First author: to be finalized
- Corresponding author: to be finalized
- Registry/statistical contributors: to be finalized

**Suggested corresponding author block template**  
[Name, degree]  
[Department / Institution]  
[Address]  
[Email]  
[Telephone]

### 2. Resuscitation-style abstract draft (compressed version)
#### Background
Prehospital return of spontaneous circulation (ROSC) is a widely used intermediate endpoint in out-of-hospital cardiac arrest (OHCA), but its clinical significance may differ according to when ROSC is achieved.

#### Methods
We performed a retrospective registry study of adult non-traumatic OHCA patients treated with smart advanced life support (SALS) between 2015 and 2023. Among patients with prehospital ROSC and valid time-to-first-ROSC data, ROSC timing was categorized as <10, 10-14, 15-19, 20-24, 25-29, and >=30 min. Outcomes were survival to discharge, good neurological recovery (CPC 1-2), sustained ROSC to emergency department arrival, and prehospital rearrest. Multivariable logistic regression adjusted for age, sex, witnessed arrest, bystander CPR, initial shockable rhythm, transport time interval, and region.

#### Results
Later ROSC was associated with progressively lower odds of favorable outcomes. Compared with ROSC achieved within <10 min, ROSC at >=30 min was associated with markedly lower odds of survival to discharge (OR 0.140, 95% CI 0.095-0.206) and good neurological recovery (OR 0.081, 95% CI 0.046-0.143), while being associated with higher odds of prehospital rearrest (OR 5.024, 95% CI 3.237-7.797).

#### Conclusions
Late prehospital ROSC is not uniformly futile, but its clinical value is substantially attenuated as ROSC is delayed. ROSC timing should be interpreted together with downstream stability and neurological outcomes rather than as an isolated binary endpoint.

### 3. Main manuscript final packaging plan
#### Keep in the main manuscript
- Structured abstract
- Main text
  - Introduction
  - Methods
  - Results
  - Discussion
  - Conclusions
- **Table 1.** Baseline characteristics of the SALS cohort context
- **Table 2.** Downstream outcomes according to time to first prehospital ROSC
- **Table 3.** Adjusted association between later ROSC and clinically relevant outcomes
- **Figure 1.** Time-to-first-ROSC spline curves

#### Keep concise in the main manuscript
- Introduction: 3-4 focused paragraphs
- Discussion: emphasize 3 main messages
  1. late ROSC is not equivalent to early ROSC
  2. downstream neurological benefit attenuates with delay
  3. rearrest risk suggests reduced post-ROSC stability

### 4. Supplementary appendix final packaging plan
#### Move to supplement
- **Supplementary Figure 1.** Yearly trend
- **Supplementary Table 1.** Expanded baseline/cohort context table if needed
- **Supplementary Table 2.** Effect-modifier analysis
- **Supplementary Table 3.** Full variable-level OR tables
- Additional statistical notes if requested by the journal

#### Suggested supplement order
1. Supplementary methods note (if needed)
2. Supplementary Figure 1
3. Supplementary Table 1
4. Supplementary Table 2
5. Supplementary Table 3

### 5. Full cover letter draft
Dear Editor,

We are pleased to submit our manuscript, **"The clinical significance of late prehospital ROSC in adult OHCA: a 2015-2023 SALS registry study,"** for consideration as an Original Article in **Resuscitation**.

Prehospital return of spontaneous circulation (ROSC) is one of the most widely reported intermediate endpoints in out-of-hospital cardiac arrest research and quality assessment. However, ROSC is often treated as a binary marker of success, despite the likelihood that its clinical meaning varies substantially according to when circulation is restored. In this study, we examined the association between time to first prehospital ROSC and downstream outcomes in a large contemporary smart advanced life support (SALS) registry of adult non-traumatic OHCA patients.

Our analysis shows that later prehospital ROSC is not uniformly futile, but is associated with progressively lower odds of survival to discharge and good neurological recovery, together with higher risk of prehospital rearrest. We believe these findings are clinically relevant because they refine interpretation of a commonly reported prehospital endpoint and help distinguish transient circulation return from more durable and neurologically meaningful recovery.

This work may be of particular interest to readers of **Resuscitation** because it addresses a practical and under-emphasized question in prehospital cardiac arrest care: how clinicians and investigators should interpret the timing of ROSC beyond its simple occurrence. The manuscript uses a large registry-based cohort, focuses on clinically interpretable modeling, and integrates neurological and circulatory stability outcomes rather than relying on ROSC alone.

This manuscript has not been published previously and is not under consideration elsewhere. All authors have approved the submitted version and agree with its submission to the journal. Any conflicts of interest, funding statements, ethics approval details, and author contributions will be provided in the formal submission materials.

Thank you for your consideration.

Sincerely,

[Corresponding author name]  
on behalf of all authors

### 6. Practical journal recommendation summary
#### Most recommended sequence
1. **Resuscitation**
2. **Resuscitation Plus**
3. **American Journal of Emergency Medicine**
4. **Clinical and Experimental Emergency Medicine**

#### Rationale
- **Resuscitation**: best topical fit and strongest field alignment
- **Resuscitation Plus**: most natural fallback with high thematic fit
- **AJEM**: practical emergency medicine alternative for clinically clear retrospective work
- **CEEM**: realistic and suitable option if aiming for a solid emergency medicine audience

### 7. Final practical recommendation
If aiming for the best field-specific positioning, submit first to **Resuscitation** with a lean main manuscript, two focused main figures, and a clean supplementary appendix. If not accepted, the manuscript can be transferred or rapidly adapted to **Resuscitation Plus** with minimal conceptual restructuring.

## Reference and citation notes for submission
- Current citations are formatted in numeric style for manuscript drafting and are aligned to a Resuscitation-like numbered reference system.
- Before final submission, references should be exported through EndNote/Zotero/Paperpile using the exact journal output style to standardize abbreviation, punctuation, and author truncation.
- Journal title abbreviations in the current draft are already close to Index Medicus / Resuscitation-style formatting.

## References
1. Perkins GD, Jacobs IG, Nadkarni VM, et al. Cardiac arrest and cardiopulmonary resuscitation outcome reports: update of the Utstein Resuscitation Registry Templates for Out-of-Hospital Cardiac Arrest. Resuscitation. 2015;96:328-340.
2. Reynolds JC, Frisch A, Rittenberger JC, Callaway CW. Duration of resuscitation efforts and functional outcome after out-of-hospital cardiac arrest: when should we change to novel therapies? Circulation. 2013;128:2488-2494.
3. Goto Y, Funada A, Goto Y. Relationship between the duration of cardiopulmonary resuscitation and favorable neurological outcomes after out-of-hospital cardiac arrest: a prospective, nationwide, population-based cohort study. J Am Heart Assoc. 2016;5:e002819.
4. Matsuyama T, Ohta B, Kiyohara K, et al. Cardiopulmonary resuscitation duration and favorable neurological outcome after out-of-hospital cardiac arrest: a nationwide multicenter observational study in Japan (the JAAM-OHCA registry). Crit Care. 2022;26:120.
5. de Graaf C, Beesems SG, Koster RW. Time to return of spontaneous circulation and survival: when to transport in out-of-hospital cardiac arrest? Prehosp Emerg Care. 2021;25:171-181.
6. Merchant RM, Topjian AA, Panchal AR, et al. Part 1: Executive summary: 2020 American Heart Association Guidelines for cardiopulmonary resuscitation and emergency cardiovascular care. Circulation. 2020;142:S337-S357.
7. Salcido DD, Stephenson AM, Condle JP, Callaway CW, Menegazzi JJ. Incidence of rearrest after return of spontaneous circulation in out-of-hospital cardiac arrest. Prehosp Emerg Care. 2010;14:413-418.
8. Lerner EB, O'Connell M, Pirrallo RG. Rearrest after prehospital resuscitation. Prehosp Emerg Care. 2011;15:50-54.
9. Pirrallo RG, Milne WK, O'Connell M, et al. Survival and rearrest in out-of-hospital cardiac arrest patients with prehospital return of spontaneous circulation: a prospective multi-regional observational study. Prehosp Emerg Care. 2020;24:634-642.
10. Carlbom DJ, Buick JE, Drennan IR, et al. Association between a post-resuscitation care bundle and the odds of field rearrest after successful resuscitation from out-of-hospital cardiac arrest: a pre/post study. Resuscitation. 2023;184:109674.
11. Reynolds JC, Grunau BE, Elmer J, et al. Association between duration of resuscitation and favorable outcome after out-of-hospital cardiac arrest: implications for prolonging or terminating resuscitation. Circulation. 2016;134:2084-2094.
12. Hwang SO, Cha KC, Kim H, et al. Optimal cardiopulmonary resuscitation duration for favorable neurological outcomes after out-of-hospital cardiac arrest. Sci Rep. 2022;12:1295.
13. Perkins GD, Gräsner JT, Semeraro F, et al. European Resuscitation Council Guidelines 2021: executive summary. Resuscitation. 2021;161:1-60.
14. Sasson C, Rogers MAM, Dahl J, Kellermann AL. Predictors of survival from out-of-hospital cardiac arrest: a systematic review and meta-analysis. Circ Cardiovasc Qual Outcomes. 2010;3:63-81.
15. Bailey ED, Wydro GC, Cone DC. Termination of resuscitation in the prehospital setting for adult patients suffering nontraumatic cardiac arrest. Prehosp Emerg Care. 2000;4:190-195.
16. Grunau B, Reynolds J, Scheuermeyer F, et al. Relationship between time-to-ROSC and survival in out-of-hospital cardiac arrest ECPR candidates: when is the best time to consider transport to hospital? Prehosp Emerg Care. 2016;20:615-622.
17. Morrison LJ, Visentin LM, Kiss A, et al. Validation of a rule for termination of resuscitation in out-of-hospital cardiac arrest. N Engl J Med. 2006;355:478-487.
18. Cummins RO, Chamberlain DA, Abramson NS, et al. Recommended guidelines for uniform reporting of data from out-of-hospital cardiac arrest: the Utstein style. Resuscitation. 1991;22:1-26.
19. Nolan JP, Sandroni C, Böttiger BW, et al. European Resuscitation Council and European Society of Intensive Care Medicine guidelines 2021: post-resuscitation care. Resuscitation. 2021;161:220-269.
20. Jouffroy R, Vivien B. Time to return of spontaneous circulation (ROSC) and survival: tissue and brain perfusion is probably more important than ROSC. Prehosp Emerg Care. 2022;26:314-315.

---

# 한글 번역본

## 제목
**성인 병원 전 심정지 환자에서 CPR 시작부터 병원 전 ROSC까지의 시간과 이후 임상결과: 2015–2023 SALS 등록자료 연구**

## 초록
### 배경
병원 전 자발순환회복(ROSC)은 병원 전 심정지(OHCA)에서 널리 사용되는 중간 결과지표이지만, ROSC가 언제 달성되었는지에 따라 그 임상적 의미는 달라질 수 있습니다. 본 연구는 CPR 시작부터 병원 전 ROSC까지의 시간이 ROSC 이후의 임상결과를 예측하는 데 임상적으로 의미 있는 정보를 제공하는지 평가하고자 하였습니다.

### 방법
2015년부터 2023년까지 smart advanced life support(SALS)를 받은 성인 비외상성 OHCA 환자를 대상으로 후향적 등록자료 연구를 수행하였습니다. 분석은 병원 전 ROSC를 획득하였고 CPR 시작부터 최초 ROSC까지의 시간을 사용할 수 있는 환자로 제한하였으며, 60분을 초과하는 값은 비현실적 극단값으로 간주하여 제외하였습니다. 최초 ROSC까지의 시간은 <10분, 10–14분, 15–19분, 20–24분, 25–29분, ≥30분으로 구분하였습니다. 결과변수는 생존퇴원, 양호한 신경학적 회복(cerebral performance category [CPC] 1–2), 병원 전 재심정지였습니다. 다변량 로지스틱 회귀모형은 연령, 성별, 목격 여부, 목격자 CPR, 초기 shockable rhythm, 이송시간, 지역을 보정하였습니다.

### 결과
ROSC가 늦을수록 이후 임상결과는 점진적으로 악화되었습니다. 생존퇴원율은 <10분 군의 71.1%에서 ≥30분 군의 17.8%로 감소하였고, 양호한 신경학적 회복은 58.0%에서 6.8%로 감소하였습니다. <10분 내 ROSC를 기준으로 할 때, ≥30분 군은 생존퇴원 가능성이 더 낮았고(OR 0.140, 95% CI 0.095–0.206), 양호한 신경학적 회복 가능성도 더 낮았으며(OR 0.081, 95% CI 0.046–0.143), 병원 전 재심정지 위험은 더 높았습니다(OR 5.024, 95% CI 3.237–7.797). 상호작용 분석에서는 뚜렷한 effect modification의 근거는 보이지 않았습니다.

### 결론
CPR 시작부터 병원 전 ROSC까지의 시간은 병원 전 ROSC를 획득한 환자들 내에서도 중요한 예후 정보를 제공합니다. 늦은 병원 전 ROSC는 일률적으로 무의미하다고 볼 수는 없지만, 단순한 이분형 endpoint로 해석해서는 안 되며 이후 신경학적 결과와 post-ROSC 불안정성을 함께 고려하여 해석해야 합니다.

**핵심어:** OHCA; ROSC; time-to-ROSC; neurological outcome; rearrest; prehospital resuscitation

## 1. 서론
병원 전 자발순환회복(ROSC)은 병원 전 심정지(OHCA) 연구와 질 평가에서 가장 자주 보고되는 중간 결과지표 중 하나이며, Utstein 형식의 보고체계에서도 ROSC와 이후 생존지표는 소생 성과의 핵심 기술 변수로 다루어집니다[1]. 임상 현장과 등록자료 분석 모두에서 ROSC의 달성은 현장 소생의 성공을 의미하는 신호로 해석되는 경우가 많습니다. 그러나 ROSC는 균질한 endpoint가 아닙니다. 일부 환자는 조기에 안정적인 ROSC를 얻어 이후 경과가 양호하지만, 다른 일부는 장시간 소생 후에야 ROSC를 얻고 재심정지, 입원 중 사망, 불량한 신경학적 예후에 취약할 수 있습니다.

이 구분은 임상적으로 중요합니다. 실제 현장에서는 ROSC가 발생했다는 사실만으로도 긍정적인 전환점으로 받아들여질 수 있지만, ROSC가 언제 발생했는지는 단순한 순환 회복 여부를 넘어서는 추가적인 예후 정보를 담고 있을 가능성이 있습니다. 기존 연구들은 CPR 시간이 길어질수록 양호한 신경학적 예후가 빠르게 감소하며, 좋은 예후를 보이는 환자 대부분은 비교적 이른 시점에 ROSC를 얻는다는 점을 보여주었습니다[2-4]. 마찬가지로 병원 전 ROSC를 획득한 환자들 중에서도 ROSC까지 걸린 시간이 짧을수록 단기 생존율이 높게 나타나, ROSC의 시점이 단순한 ROSC 발생 여부를 넘어서는 임상적 의미를 가질 수 있음을 시사합니다[5].

그러나 지금까지의 문헌은 주로 전체 소생시간이나 소생중단 시점에 초점을 맞춘 경우가 많았고, 실제로 병원 전 ROSC를 획득한 환자들 안에서 최초 ROSC 시점이 이후 임상경과에 어떤 의미를 갖는지에 대해서는 상대적으로 덜 연구되었습니다. 특히 늦은 ROSC가 여전히 임상적으로 의미 있는 가능성을 지니는지, 아니면 제한된 신경학적 이득과 더 큰 생리적 불안정성을 동반하는 일시적 순환 회복을 반영하는지 규명할 필요가 있습니다.

이에 본 연구는 SALS를 받은 성인 OHCA 환자 등록자료를 이용하여, 병원 전 최초 ROSC까지의 시간과 이후 임상결과의 관련성을 평가하였습니다. 우리는 늦은 ROSC일수록 생존퇴원과 양호한 신경학적 회복 가능성은 감소하고, 재심정지 위험은 증가할 것이라고 가정하였습니다. 본 연구의 목적은 늦은 ROSC를 곧바로 무의미한 것으로 규정하는 것이 아니라, ROSC라는 이분형 endpoint를 넘어 ROSC의 시점을 임상적으로 어떻게 해석해야 하는지를 명확히 하는 데 있습니다.

## 2. 방법
### 2.1 연구설계 및 연구대상
본 연구는 2015년부터 2023년까지 SALS를 받은 성인(18세 이상) 비외상성 OHCA 환자를 대상으로 한 후향적 등록자료 코호트 연구입니다. 본 분석에서는 병원 전 ROSC를 획득하였고 최초 ROSC까지의 시간 정보가 유효한 환자만 포함하였습니다.

### 2.2 노출변수와 결과변수
주요 노출변수는 **CPR 시작부터 최초 병원 전 ROSC까지의 시간(분)**이었으며, <10분, 10–14분, 15–19분, 20–24분, 25–29분, ≥30분으로 사전에 구분하였습니다. 기준군은 <10분이었습니다. 분석 자료에서는 CPR 시작부터 최초 ROSC까지의 시간을 나타내는 현장 기록 변수를 사용하였으며, 60분을 초과하는 비현실적 극단값은 1차 분석에서 제외하였습니다. 이러한 시간 구간은 임상적 해석 가능성을 유지하면서, 점진적으로 지연되는 ROSC를 병원 전 소생술 맥락에서 직관적으로 이해할 수 있도록 설정하였습니다[2-5].

주요 결과변수는 생존퇴원과 양호한 신경학적 회복(CPC 1–2)이었습니다[1,3,4,6]. 추가적인 이차 결과변수는 병원 전 재심정지였으며, 이는 최초 ROSC 이후 병원 전 단계에서 다시 순환이 소실되는 상황을 반영합니다[7-10].

### 2.3 통계분석
주요 추론 분석은 각 결과변수(생존퇴원, 양호한 신경학적 회복, 병원 전 재심정지)에 대해 이항 로지스틱 회귀모형을 이용하여 수행하였습니다. 공변량은 ROSC 시간 범주, 연령, 성별, 목격 여부, 목격자 CPR, 초기 shockable rhythm, 이송시간, 지역 고정효과를 포함하였습니다. 공변량 선택은 기존 OHCA 예후인자 및 소생시간 관련 등록자료 연구를 바탕으로 하였습니다[1-6,11-14].

본 연구의 핵심 질문은 늦은 ROSC 범주가 조기 ROSC와 어떻게 다른지를 평가하는 것이므로, 범주형 모델을 주요 추론 접근으로 사전에 정의하였습니다. 추가적으로 ROSC 시점과 이후 결과 사이의 연속적 관계를 시각화하기 위해 restricted cubic spline 모형을 탐색적으로 적용하였습니다[2-5,11].

효과수정 여부를 보기 위해 초기 shockable rhythm, 목격 여부, 목격자 CPR, 긴 이송시간과 ROSC 시간 범주 간 상호작용도 평가하였습니다. 해석 가능성을 높이고 미래 정보를 반영한 낙관적 성능 추정을 피하기 위해, 1차 분석에서는 proxy-augmented 또는 downstream-augmented 특징은 사용하지 않았습니다.

모든 분석은 Python 3.14.3 환경에서 수행하였으며, 주요 패키지는 pandas 3.0.2, numpy 2.4.4, scipy 1.17.1, statsmodels 0.14.6, patsy 1.0.2, scikit-learn 1.8.0, matplotlib 3.10.8, catboost 1.2.10이었습니다.

## 3. 결과
Figure 1은 전체 성인 비외상성 SALS 등록자료에서 최종 분석 코호트가 형성되는 과정을 요약합니다. 병원 전 ROSC를 획득한 환자 중 CPR 시작부터 최초 ROSC까지의 시간 정보가 사용 가능하고, 60분을 초과하는 비현실적 극단값을 제외한 후 최종 1차 연구 코호트에는 3,760명이 포함되었습니다. 이후 각 결과변수나 공변량의 결측 여부에 따라 outcome-specific analytic sample size는 달라졌습니다.

### 3.1 병원 전 ROSC 코호트의 기초특성
Table 1은 **CPR 시작부터 최초 병원 전 ROSC까지의 시간(분)**에 따라 병원 전 ROSC 환자의 기초특성을 요약한 것입니다. ROSC가 늦어질수록 환자들은 평균 연령이 더 높고, 초기 shockable rhythm의 비율이 더 낮았으며, 목격 심정지와 목격자 CPR의 비율도 낮아지는 경향을 보였습니다. Scene time interval 역시 ROSC 시간이 늦어질수록 증가하여, ROSC 이전 현장 소생 시간이 더 길어졌음을 시사하였습니다. 60분 초과 극단값을 제외한 후 1차 병원 전 ROSC 코호트는 3,760명이었고, 평균 연령은 63.1세, shockable rhythm 비율은 40.8%, 목격자 CPR 비율은 69.3%, 양호한 신경학적 회복 비율은 26.4%였습니다.

### 3.2 최초 병원 전 ROSC까지의 시간에 따른 이후 임상결과
**CPR 시작부터 최초 병원 전 ROSC까지의 시간(분)** 범주에 따라 뚜렷한 경향이 관찰되었습니다. ROSC가 늦을수록 생존퇴원과 양호한 신경학적 회복의 조기 사건률은 감소한 반면, 병원 전 재심정지 빈도는 증가하였습니다. 구체적으로 생존퇴원율은 <10분 군에서 71.1%였으나 10–14분 군에서 43.9%, 15–19분 군에서 25.6%, ≥30분 군에서 17.8%로 감소하였습니다. 양호한 신경학적 회복도 <10분 군 58.0%에서 24.7%, 10.8%, 10.6%, 9.0%, 6.8%로 더 가파르게 감소하였습니다. 반대로 병원 전 재심정지는 가장 이른 ROSC 군에서 39.8%였으나 ≥30분 군에서는 78.2%까지 증가하였습니다. 이러한 기술통계는 CPR 시작부터 최초 ROSC까지의 시간 정의를 기준으로 다시 점검하였습니다. 결과변수별 결측이 서로 달랐기 때문에 각 outcome 분석에 포함된 환자 수는 동일하지 않았으며, 이러한 outcome-specific denominator는 Table 2에 직접 제시하였습니다. 이러한 패턴은 좋은 예후가 조기 ROSC 환자에게 집중된다는 기존 문헌과 방향성이 일치합니다[2-5,11,12].

총 11명의 환자는 CPR 시작부터 최초 ROSC까지의 시간이 60분을 초과하여 비현실적 극단값으로 간주되었고 1차 분석에서 제외되었습니다. 이러한 trimming은 전체 해석에는 큰 영향을 주지 않았지만, ≥30분 구간의 극단 꼬리 부분을 보다 안정적으로 만들었습니다.

### 3.3 늦은 ROSC와 주요 임상결과의 보정 연관성
다변량 분석에서도 늦은 ROSC는 좋은 결과의 가능성을 유의하게 낮추는 것으로 나타났습니다. <10분 내 ROSC와 비교할 때, ROSC가 늦어질수록 생존퇴원과 양호한 신경학적 회복의 odds는 단계적으로 감소하였습니다. 생존퇴원의 경우 보정 OR은 10–14분 군의 0.506에서 ≥30분 군의 0.140까지 감소하였습니다. 양호한 신경학적 회복에서도 같은 경향이 더 뚜렷하여, ROSC 시간이 늦어질수록 OR이 0.368, 0.164, 0.135, 0.099, 0.081로 감소하였습니다. 반면 병원 전 재심정지는 ROSC가 늦어질수록 odds가 증가하여, 10–14분 군의 1.926에서 ≥30분 군의 5.024까지 상승하였습니다.

### 3.4 ROSC 시간과 결과의 연속적 관계에 대한 그림 기반 해석
Figure 2는 범주형 분석을 보완하기 위해, 최초 병원 전 ROSC까지의 시간과 세 가지 핵심 결과(생존퇴원, 양호한 신경학적 회복, 병원 전 재심정지)의 보정 확률이 연속적으로 어떻게 변하는지를 보여줍니다. 세 개의 곡선은 표에서 확인된 결과를 시각적으로 재확인해 주며, 특히 좋은 결과의 확률은 ROSC 시간이 길어질수록 초기 구간에서 가장 급격히 감소하고, 병원 전 재심정지의 확률은 반대 방향으로 증가함을 보여줍니다. 이는 ROSC 시간의 예후 효과가 단순한 threshold나 이분형 구분이 아니라, 임상적으로 의미 있는 연속적 gradient를 따른다는 해석을 뒷받침합니다.

### 3.5 효과수정 분석
검토한 modifier들에 대해, 늦은 ROSC와 주요 결과 사이의 관계가 초기 shockable rhythm, 목격 여부, 목격자 CPR, 이송 부담에 따라 크게 달라진다는 설득력 있는 근거는 보이지 않았습니다. 생존퇴원과 양호한 신경학적 회복에 대한 interaction P value는 전반적으로 유의하지 않았으며, 이는 늦은 ROSC와 관련된 불리한 예후 gradient가 임상적으로 중요한 여러 하위군에서 비교적 일관되게 유지됨을 시사합니다. 이러한 결과는 rhythm, 목격 여부, 목격자 CPR이 절대적인 예후 수준에는 영향을 미치더라도, ROSC 시간에 따른 전체적 방향성은 유지된다는 기존 연구와도 조화를 이룹니다[3,4,11,12].

### 3.6 공변량 수준의 odds ratio
동일한 다변량 모델에서 공변량 수준의 OR도 추가로 산출하였습니다. 핵심 항목 표(time-category와 주요 공변량, region fixed effect 제외)는 `table6_late_rosc_model_term_or_key_labeled.csv` 및 그 markdown 버전인 `table6_late_rosc_model_term_or_key_labeled.md`에 정리하였고, region fixed effect를 포함한 전체 항목은 `table6_late_rosc_model_term_or_full.csv`에 정리하였습니다.

대표적인 공변량 결과를 보면, 생존퇴원 모델에서는 초기 shockable rhythm이 높은 odds와 관련되었고(OR 5.251, 95% CI 4.417–6.242), 목격 심정지도 높은 odds와 관련되었으며(OR 1.322, 95% CI 1.108–1.577), 나이가 많을수록 odds는 감소하였습니다(연령 1세 증가당 OR 0.983, 95% CI 0.977–0.988). 양호한 신경학적 회복 모델에서도 초기 shockable rhythm은 더 강한 연관성을 보였고(OR 11.636, 95% CI 9.250–14.639), 목격 심정지는 odds 증가와 관련되었으며(OR 1.404, 95% CI 1.114–1.771), 여성 성별은 odds 감소와(OR 0.736, 95% CI 0.569–0.953), 고령 역시 odds 감소와 관련되었습니다(연령 1세 증가당 OR 0.967, 95% CI 0.960–0.973)[6,13,14].

## 4. 논의
본 SALS 기반 등록자료 분석에서, 병원 전 ROSC를 획득한 성인 OHCA 환자들 중에서도 최초 ROSC 시점은 단순한 ROSC 달성 여부를 넘어 중요한 예후 정보를 제공하였습니다. ROSC가 늦어질수록 생존퇴원과 양호한 신경학적 회복은 단계적으로 감소하였고, 병원 전 재심정지 위험은 뚜렷하게 증가하였습니다. 이러한 결과의 핵심 메시지는 병원 전 ROSC를 일률적인 성공 지표로 해석해서는 안 된다는 점입니다. 즉, 현장에서 ROSC를 얻었다는 사실 자체만으로는 충분하지 않으며, ROSC에 도달하기까지 걸린 시간은 이후 임상경과에 대한 추가적이고 임상적으로 의미 있는 정보를 담고 있습니다.

본 연구는 병원 전 ROSC가 이질적인 endpoint임을 다시 보여줍니다. 현장에서 ROSC를 획득했다는 사실은 여전히 임상적으로 중요하지만, 그 이후의 의미는 ROSC가 언제 발생했는지에 따라 달라집니다. 장시간 소생 후 ROSC를 얻은 환자도 생존할 수는 있지만, 조기에 ROSC를 얻은 환자에 비해 양호한 신경학적 회복 가능성은 현저히 낮습니다. 동시에 늦은 ROSC에서 관찰된 높은 재심정지 빈도는, 지연된 ROSC가 단순히 순환 회복이 늦게 일어났다는 사실만이 아니라, 보다 취약하고 불안정한 post-ROSC 생리 상태를 반영할 수 있음을 시사합니다.

이 점은 중요합니다. 기존 문헌의 상당수는 전체 소생시간이나 소생중단 시점에 초점을 맞추어 왔습니다[2-4,11,15-17]. 반면 본 연구는 이미 병원 전 ROSC를 얻은 환자들만을 대상으로, 그 ROSC의 시점이 이후 결과에 어떤 의미를 갖는지를 질문합니다. 이런 의미에서 본 연구는 “ROSC가 있었는가?”라는 질문에서 한 걸음 더 나아가, “ROSC가 있었다면 그것을 어떻게 해석해야 하는가?”라는 질문을 다루고 있습니다. 이러한 구분은 등록자료 보고와 실제 임상 커뮤니케이션에서 흔히 이분형으로 처리되는 ROSC endpoint에 더 세분화된 해석을 부여한다는 점에서 임상적으로 의미가 있습니다[1,18].

본 연구 결과는 CPR 시간이 길어질수록 좋은 신경학적 결과가 빠르게 감소하고, 좋은 예후를 보이는 환자 대부분이 비교적 이른 시점에 ROSC를 획득한다는 기존 연구와 대체로 일치합니다[2-4]. 또한 병원 전 ROSC를 얻은 환자들 중에서도 ROSC까지의 시간이 짧을수록 30일 생존과 연관된다는 de Graaf 등의 결과와도 맥을 같이합니다[5]. 본 분석에서는 특히 재심정지와의 관련성이 늦은 ROSC 범주에서 명확한 gradient를 보였으며, 이는 지연된 ROSC가 post-resuscitation physiology가 특히 불안정한 하위군을 반영할 수 있음을 뒷받침합니다. 따라서 본 연구의 기여는 단순히 “늦을수록 나쁘다”를 재확인하는 데 있지 않고, 늦은 ROSC가 신경학적 이득 감소와 post-ROSC 불안정성 증가를 동시에 시사한다는 점을 보여준 데 있습니다.

임상적·시스템적 관점에서 보았을 때, 이러한 결과는 ROSC를 결과지표로 해석하는 방식을 보다 정교하게 만들 필요가 있음을 시사합니다. 모든 ROSC를 동일하게 취급하는 연구는 환자 경과의 임상적으로 중요한 차이를 가릴 수 있습니다. 따라서 CPR 시작부터 ROSC까지의 시간은 소생 성과, 환자 중증도, 이후 임상결과를 비교할 때 중요한 맥락 변수로 활용될 수 있습니다. 또한 병원 전에서 병원 내로 환자를 인계하는 과정에서도 ROSC 시점은 신경학적 예후와 초기 post-ROSC 불안정성에 대한 기대를 설정하는 데 도움을 줄 수 있습니다. 단지 둘 다 ROSC가 있었다는 이유만으로, 조기 ROSC와 늦은 ROSC를 같은 신호로 해석해서는 안 됩니다.

중요한 점은, 본 연구가 늦은 ROSC를 곧바로 무의미한 것으로 해석하는 것은 아니라는 것입니다. 늦게 ROSC를 얻은 환자들 중에도 생존하거나 양호한 신경학적 회복을 보인 경우는 존재하였습니다. 다만 본 연구는 ROSC의 임상적 가치가 시간이 지연될수록 점진적으로 약화되며, 특히 neurologically intact survival 측면에서 그러한 경향이 두드러진다는 점을 보여줍니다. 이러한 framing은 지나치게 결정론적인 해석을 피하면서도, 단순히 순환이 돌아왔다는 사실만으로는 충분하지 않다는 점을 분명히 해줍니다.

본 연구에는 몇 가지 한계가 있습니다. 첫째, 후향적 관찰연구이므로 다변량 보정 이후에도 residual confounding 가능성이 남아 있습니다[13,14]. 둘째, SALS를 받은 환자만 포함되어 있어 다른 병원 전 프로토콜, 이송 관행, TOR 규칙, post-resuscitation pathway를 갖는 시스템으로의 일반화에는 제한이 있습니다[1,6,15-17]. 셋째, CPR 시작부터 최초 ROSC까지의 시간은 임상적으로 직관적인 변수이지만, registry timing data를 이용해 구성되었기 때문에 기록 변동성의 영향을 받을 수 있고, arrest severity, 치료반응, scene logistics와 같은 측정되지 않은 요인의 영향도 받을 수 있습니다. 넷째, 입원 후 치료 관련 변수는 본 병원 전 중심 분석의 범위를 벗어났습니다. 마지막으로 본 연구는 해석 가능성을 우선하였기 때문에 deployability와 interpretability를 해칠 수 있는 proxy-augmented 혹은 downstream-augmented predictive feature는 의도적으로 포함하지 않았습니다.

이러한 한계에도 불구하고 본 연구는 몇 가지 뚜렷한 강점을 가집니다. 대규모의 현대적 SALS 등록자료를 사용하였고, 임상적으로 직관적이며 운영적으로도 의미 있는 노출변수에 초점을 맞추었으며, 생존과 신경학적 회복뿐 아니라 재심정지를 통해 post-ROSC 불안정성까지 평가하였습니다. 이러한 틀은 ROSC를 단순한 yes/no endpoint가 아니라, post-ROSC trajectory를 보다 의미 있게 이해할 수 있는 지표로 확장해 해석하는 데 도움이 됩니다. 실용적인 관점에서도 본 연구는 병원 전 ROSC를 보고하고 해석할 때 ROSC 자체만이 아니라 그 시점까지 함께 제시해야 함을 지지합니다.

## 5. 결론
SALS를 받은 성인 비외상성 OHCA 환자 중 병원 전 ROSC를 획득한 환자들에서, 최초 ROSC까지의 시간이 늦을수록 생존퇴원과 양호한 신경학적 회복 가능성은 유의하게 감소하고 병원 전 재심정지 위험은 증가하였습니다. 따라서 늦은 병원 전 ROSC를 일률적으로 무의미하다고 볼 수는 없지만, 이를 획일적인 긍정 신호로 해석해서도 안 되며 시간 의존적이고 안정성 의존적인 endpoint로 이해해야 합니다.
