from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = Path('advanced_outputs')
summary = pd.read_csv(OUT / 'sals_overall_pr_calibration_summary.csv')
vars_df = pd.read_csv(OUT / 'sals_overall_full_vs_reduced_variables.csv')

# Figure 1: performance overview
order = [('goodcpc', 'full'), ('goodcpc', 'reduced'), ('survadm', 'full'), ('survadm', 'reduced')]
labels = [f"{o}\n{m}" for o, m in order]
rows = [summary[(summary['outcome'] == o) & (summary['model'] == m)].iloc[0] for o, m in order]
auc = [r['auc_cv_5fold'] for r in rows]
pra = [r['pr_auc_cv_5fold'] for r in rows]

x = np.arange(len(order))
w = 0.35
plt.figure(figsize=(8.5, 5.2))
plt.bar(x - w/2, auc, width=w, label='ROC AUC (CV)', color='#1f77b4')
plt.bar(x + w/2, pra, width=w, label='PR AUC (CV)', color='#ff7f0e')
plt.ylim(0, 1)
plt.xticks(x, labels)
plt.ylabel('Metric value')
plt.title('Overall SALS model performance (5-fold CV)')
plt.legend(frameon=False)
plt.tight_layout()
plt.savefig(OUT / 'figure_overall_model_performance.png', dpi=200)
plt.close()

# Figure 2: key predictors forest plot (full model)
key_vars = ['shockable', 'witnessed', 'defib_success', 'STI', 'RTI', 'TTI', 'g_age', 'female', 'hx_dm', 'hx_heart']
name_map = {
    'shockable': 'Shockable rhythm',
    'witnessed': 'Witnessed arrest',
    'defib_success': 'Defibrillation success',
    'STI': 'STI (per min)',
    'RTI': 'RTI (per min)',
    'TTI': 'TTI (per min)',
    'g_age': 'Age (per year)',
    'female': 'Female sex',
    'hx_dm': 'Diabetes history',
    'hx_heart': 'Heart disease history',
}

plot_rows = []
for out in ['goodcpc', 'survadm']:
    m = vars_df[(vars_df['outcome'] == out) & (vars_df['variable'].isin(key_vars))].copy()
    m = m[['variable', 'OR_full', 'LCL_full', 'UCL_full']].dropna()
    m['outcome'] = out
    plot_rows.append(m)
plot_df = pd.concat(plot_rows, ignore_index=True)

# shared y order from key_vars that exist
existing = [v for v in key_vars if v in set(plot_df['variable'])]
y_pos = np.arange(len(existing))

fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharey=True)
for ax, out, color in zip(axes, ['goodcpc', 'survadm'], ['#2ca02c', '#d62728']):
    d = plot_df[plot_df['outcome'] == out].set_index('variable').loc[existing].reset_index()
    orv = d['OR_full'].values
    lcl = d['LCL_full'].values
    ucl = d['UCL_full'].values
    ax.errorbar(orv, y_pos, xerr=[orv-lcl, ucl-orv], fmt='o', color=color, ecolor=color, capsize=3)
    ax.axvline(1.0, color='gray', linestyle='--', linewidth=1)
    ax.set_xscale('log')
    ax.set_title('Good CPC' if out == 'goodcpc' else 'Survival to admission')
    ax.set_xlabel('Adjusted OR (log scale), full model')
    ax.grid(axis='x', alpha=0.25)

axes[0].set_yticks(y_pos)
axes[0].set_yticklabels([name_map[v] for v in existing])
axes[1].set_yticks(y_pos)
axes[1].set_yticklabels([name_map[v] for v in existing])
fig.suptitle('Key predictors in multivariable full models', y=0.98)
plt.tight_layout()
plt.savefig(OUT / 'figure_overall_key_predictors_full.png', dpi=200)
plt.close()

print('saved:', OUT / 'figure_overall_model_performance.png')
print('saved:', OUT / 'figure_overall_key_predictors_full.png')
