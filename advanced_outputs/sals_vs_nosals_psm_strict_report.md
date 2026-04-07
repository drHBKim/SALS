# Strict PSM 1:1 (Exact + tight caliper)

- Exact matching vars: shockable, witnessed, REGION
- Caliper: 0.1 * SD(logit PS)

## Pair-level effect (McNemar OR)

 n_pairs  n_disc_pairs  or_matched    lcl95    ucl95    p_mcnemar  event_rate_treat  event_rate_ctrl  mean_abs_ps_diff  caliper outcome_name                 exact_vars
    4803           479    1.269504 1.060169 1.520172 1.043155e-02          0.074120         0.062253          0.005059 0.167827      goodcpc shockable,witnessed,REGION
    4803          1333    1.427662 1.280187 1.592125 1.315281e-10          0.224443         0.175515          0.005059 0.167827      survadm shockable,witnessed,REGION
    4803           784    1.512000 1.310649 1.744284 1.214221e-08          0.124922         0.091609          0.005059 0.167827        surdc shockable,witnessed,REGION

## Re-adjusted OR in matched cohort

outcome_name              model  n_model  or_matched_adjusted    lcl95    ucl95      p_value  n_pairs
     goodcpc matched_readjusted     9606             1.365370 1.124291 1.658143 1.678316e-03     4803
     survadm matched_readjusted     9606             1.496086 1.337280 1.673752 1.972694e-12     4803
       surdc matched_readjusted     9606             1.667129 1.432047 1.940801 4.379847e-11     4803

## SMD before/after

outcome_name      variable  smd_before  smd_after
     goodcpc         g_age   -0.097275  -0.012719
     goodcpc          YEAR   -0.301805   0.064266
     goodcpc        female   -0.054671   0.015492
     goodcpc  public_place   -0.112088   0.026172
     goodcpc     witnessed   -0.129208   0.000000
     goodcpc bystander_cpr    0.148121  -0.029980
     goodcpc     shockable    0.150303   0.000000
     goodcpc        hx_htn    0.037703  -0.011348
     goodcpc         hx_dm    0.026823   0.000958
     goodcpc     hx_stroke    0.008043  -0.022159
     goodcpc       hx_pulm   -0.003832   0.006017
     goodcpc      hx_heart    0.072024   0.000000
     goodcpc         hx_lc   -0.019921   0.011352
     goodcpc     hx_cancer   -0.075394   0.003926
     goodcpc        hx_crf   -0.003456   0.016999
     goodcpc           RTI   -0.239875   0.025909
     goodcpc           STI    0.948965   0.039261
     goodcpc           TTI   -0.120088   0.029630
     survadm         g_age   -0.097275  -0.012719
     survadm          YEAR   -0.301805   0.064266
     survadm        female   -0.054671   0.015492
     survadm  public_place   -0.112088   0.026172
     survadm     witnessed   -0.129208   0.000000
     survadm bystander_cpr    0.148121  -0.029980
     survadm     shockable    0.150303   0.000000
     survadm        hx_htn    0.037703  -0.011348
     survadm         hx_dm    0.026823   0.000958
     survadm     hx_stroke    0.008043  -0.022159
     survadm       hx_pulm   -0.003832   0.006017
     survadm      hx_heart    0.072024   0.000000
     survadm         hx_lc   -0.019921   0.011352
     survadm     hx_cancer   -0.075394   0.003926
     survadm        hx_crf   -0.003456   0.016999
     survadm           RTI   -0.239875   0.025909
     survadm           STI    0.948965   0.039261
     survadm           TTI   -0.120088   0.029630
       surdc         g_age   -0.097275  -0.012719
       surdc          YEAR   -0.301805   0.064266
       surdc        female   -0.054671   0.015492
       surdc  public_place   -0.112088   0.026172
       surdc     witnessed   -0.129208   0.000000
       surdc bystander_cpr    0.148121  -0.029980
       surdc     shockable    0.150303   0.000000
       surdc        hx_htn    0.037703  -0.011348
       surdc         hx_dm    0.026823   0.000958
       surdc     hx_stroke    0.008043  -0.022159
       surdc       hx_pulm   -0.003832   0.006017
       surdc      hx_heart    0.072024   0.000000
       surdc         hx_lc   -0.019921   0.011352
       surdc     hx_cancer   -0.075394   0.003926
       surdc        hx_crf   -0.003456   0.016999
       surdc           RTI   -0.239875   0.025909
       surdc           STI    0.948965   0.039261
       surdc           TTI   -0.120088   0.029630
