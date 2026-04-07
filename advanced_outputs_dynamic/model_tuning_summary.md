# Dynamic Model Tuning Summary

## Best per outcome

     outcome feature_set algorithm  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid  calibration_intercept  calibration_slope
future_frosc  core_clean  logit_en    22461    12072          0.117048   0.711003     0.278034     0.230674              -2.126521           0.971505
 goodcpc_bin  core_clean  logit_en    22459    12072          0.015739   0.893600     0.130075     0.114056              -3.923866           0.718086
   surdc_bin  core_clean  logit_en    22443    12072          0.048376   0.768049     0.186387     0.191243              -2.980484           0.904811

## Full comparison

     outcome        feature_set algorithm  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid  calibration_intercept  calibration_slope
future_frosc         core_clean  logit_en    22461    12072          0.117048   0.711003     0.278034     0.230674              -2.126521           0.971505
future_frosc dynamic_treatments        rf    22461    12072          0.117048   0.710035     0.279923     0.203237              -1.882443           1.486116
future_frosc         full_clean        rf    22461    12072          0.117048   0.705701     0.264234     0.211891              -1.950090           1.478214
future_frosc     utstein_comorb  logit_en    22461    12072          0.117048   0.698282     0.248801     0.241303              -2.138738           0.860404
future_frosc         core_clean        rf    22461    12072          0.117048   0.696710     0.255929     0.203976              -1.912905           1.070137
future_frosc dynamic_treatments  logit_en    22461    12072          0.117048   0.696215     0.251432     0.223250              -2.039703           0.838686
future_frosc         full_clean  logit_en    22461    12072          0.117048   0.694886     0.252529     0.225507              -2.052666           0.832821
future_frosc     utstein_comorb        rf    22461    12072          0.117048   0.692725     0.250465     0.219838              -1.997043           1.396596
 goodcpc_bin         core_clean  logit_en    22459    12072          0.015739   0.893600     0.130075     0.114056              -3.923866           0.718086
 goodcpc_bin         core_clean        rf    22459    12072          0.015739   0.882240     0.169302     0.047585              -2.899318           0.748694
 goodcpc_bin     utstein_comorb        rf    22459    12072          0.015739   0.876249     0.159364     0.026267              -1.828293           1.113683
 goodcpc_bin dynamic_treatments        rf    22459    12072          0.015739   0.875044     0.152482     0.025592              -1.786981           1.103122
 goodcpc_bin         full_clean        rf    22459    12072          0.015739   0.868552     0.163971     0.025797              -1.787918           1.133520
 goodcpc_bin dynamic_treatments  logit_en    22459    12072          0.015739   0.786660     0.054909     0.061695              -3.243416           0.501254
 goodcpc_bin     utstein_comorb  logit_en    22459    12072          0.015739   0.779244     0.044355     0.050696              -3.106602           0.422934
 goodcpc_bin         full_clean  logit_en    22459    12072          0.015739   0.763774     0.044504     0.054922              -3.213199           0.374173
   surdc_bin         core_clean  logit_en    22443    12072          0.048376   0.768049     0.186387     0.191243              -2.980484           0.904811
   surdc_bin dynamic_treatments        rf    22443    12072          0.048376   0.760410     0.189475     0.085360              -1.612759           1.466694
   surdc_bin         full_clean        rf    22443    12072          0.048376   0.756078     0.183597     0.086303              -1.599733           1.492733
   surdc_bin         core_clean        rf    22443    12072          0.048376   0.755851     0.188723     0.121961              -2.452898           0.935339
   surdc_bin     utstein_comorb        rf    22443    12072          0.048376   0.752582     0.182369     0.085434              -1.605700           1.455092
   surdc_bin     utstein_comorb  logit_en    22443    12072          0.048376   0.664633     0.103604     0.136077              -2.582652           0.586919
   surdc_bin         full_clean  logit_en    22443    12072          0.048376   0.653416     0.102157     0.143890              -2.639054           0.536398
   surdc_bin dynamic_treatments  logit_en    22443    12072          0.048376   0.651069     0.103588     0.146659              -2.647513           0.565521

## Landmark-specific future ROSC

 landmark      outcome feature_set algorithm  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid  calibration_intercept  calibration_slope
       10 future_frosc landmark_10  logit_en     6500     4661          0.157262   0.697615     0.333700     0.214992              -1.664720           0.951884
       15 future_frosc landmark_15  logit_en     5924     3729          0.115312   0.678639     0.253136     0.220685              -2.032444           0.830552
       20 future_frosc landmark_20  logit_en     4786     2257          0.079309   0.699535     0.183964     0.228919              -2.497565           0.944654
       25 future_frosc landmark_25  logit_en     3324     1024          0.052734   0.720981     0.107176     0.240766              -2.985099           1.026401
       30 future_frosc landmark_30  logit_en     1927      401          0.042394   0.681985     0.085806     0.225317              -3.105347           0.788944

## Future ROSC calibration

      method  n_train  n_calibration  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid  calibration_intercept  calibration_slope
uncalibrated    22461           5770     6302           0.12377   0.685901     0.256372     0.233379              -2.027339           0.894322
       platt    22461           5770     6302           0.12377   0.685901     0.256372     0.102489              -0.128989           0.844657
    isotonic    22461           5770     6302           0.12377   0.684710     0.239577     0.103046              -0.390077           0.709471