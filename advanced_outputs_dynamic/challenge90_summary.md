# Challenge to AUROC >= 0.90

## Best per outcome

     outcome                                  model_name  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc ultra_maximal_with_downstream_0_60_catboost    44174    22421          0.153428   0.985828     0.947119     0.043023
 goodcpc_bin ultra_maximal_with_downstream_0_60_catboost    44169    22421          0.028768   0.971146     0.610914     0.020431
   surdc_bin ultra_maximal_with_downstream_0_60_catboost    44141    22421          0.068552   0.941736     0.557001     0.056193

## All models

     outcome                                  model_name  n_train  n_valid  event_rate_valid  auc_valid  auprc_valid  brier_valid
future_frosc           strict_personalized_0_60_catboost    44174    22421          0.153428   0.767225     0.414673     0.117446
future_frosc          maximal_with_proxies_0_60_catboost    44174    22421          0.153428   0.941032     0.878185     0.037449
future_frosc ultra_maximal_with_downstream_0_60_catboost    44174    22421          0.153428   0.985828     0.947119     0.043023
   surdc_bin           strict_personalized_0_60_catboost    44141    22421          0.068552   0.754563     0.310519     0.082960
   surdc_bin          maximal_with_proxies_0_60_catboost    44141    22421          0.068552   0.823109     0.431819     0.055725
   surdc_bin ultra_maximal_with_downstream_0_60_catboost    44141    22421          0.068552   0.941736     0.557001     0.056193
 goodcpc_bin           strict_personalized_0_60_catboost    44169    22421          0.028768   0.876090     0.353108     0.028305
 goodcpc_bin          maximal_with_proxies_0_60_catboost    44169    22421          0.028768   0.911121     0.504106     0.022946
 goodcpc_bin ultra_maximal_with_downstream_0_60_catboost    44169    22421          0.028768   0.971146     0.610914     0.020431