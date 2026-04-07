from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, roc_curve, precision_recall_curve
from catboost import CatBoostClassifier

OUT = Path('advanced_outputs_dynamic')
OUT.mkdir(exist_ok=True)
LANDMARKS = list(range(0, 61, 5))


def map12(s):
    return np.where(s == 1, 1.0, np.where(s == 2, 0.0, np.nan))


def load_data():
    p = OUT / 'sals_2015_2023_enriched_backbone.csv'
    if not p.exists():
        raise FileNotFoundError(p)
    return pd.read_csv(p, low_memory=False)


def prep(df):
    d = df.copy()
    num_cols = [
        'YEAR','SALS','g_age','goodcpc','surdc','any_frosc','g_sex','x_wit','x_bcpr','x_shkble','x_public','x_famresp',
        'RTI_use','STI_use','TTI_use','RTI','STI','TTI','TPT','CPRtime','first_rosc_time_raw',
        'toEPItime','toAMItime','Ivtime','first_defib_time_raw','call_to_compress','epi_num','amiodarone','x_defib_num',
        'g_distance','distance','floor_raw','amplitude','Timetobackup','NFI','SCI','SDI','A_LFI','b_LFI','CTRT','C_lowflow',
        'hypertension','diabetes','stroke','Puldz','heart_disease','tuberculosis','hepatitis','LC','allergy','cancer','CRF',
        'elevator','NEWREGION'
    ]
    for c in num_cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    d = d[(d['YEAR'].between(2015, 2023)) & (d['SALS'] == 1) & (d['g_age'] >= 18)].copy()

    d['future_target_base_frosc'] = map12(d['any_frosc'])
    d['goodcpc_bin'] = map12(d['goodcpc'])

    d['RTI'] = d['RTI_use'].fillna(d['RTI'])
    d['STI'] = d['STI_use'].fillna(d['STI'])
    d['TTI'] = d['TTI_use'].fillna(d['TTI'])

    t_raw = d['first_rosc_time_raw'].where((d['first_rosc_time_raw'] >= 0) & (d['first_rosc_time_raw'] <= 300), np.nan)
    d['t_rosc'] = t_raw.fillna(d['CPRtime'])

    d['sex_cat'] = d['g_sex'].astype('Int64').astype(str)
    d['witnessed_cat'] = d['x_wit'].astype('Int64').astype(str)
    d['bcpr_cat'] = d['x_bcpr'].astype('Int64').astype(str)
    d['shockable_cat'] = d['x_shkble'].astype('Int64').astype(str)
    d['public_cat'] = d['x_public'].astype('Int64').astype(str)
    d['famresp_cat'] = d['x_famresp'].astype('Int64').astype(str)
    d['region_cat'] = d['REGION'].astype('Int64').astype(str)
    d['newregion_cat'] = d['NEWREGION'].astype('Int64').astype(str)
    d['place2_cat'] = d['place2'].astype(str) if 'place2' in d.columns else 'NA'
    d['ekg_cat'] = d['x_EKG'].astype(str) if 'x_EKG' in d.columns else d['x_ecg'].astype('Int64').astype(str)
    d['elevator_cat'] = d['elevator'].astype('Int64').astype(str) if 'elevator' in d.columns else 'NA'

    for c in ['RTI','STI','TTI','TPT','t_rosc','toEPItime','toAMItime','Ivtime','first_defib_time_raw','call_to_compress',
              'g_distance','distance','floor_raw','amplitude','Timetobackup','NFI','SCI','SDI','A_LFI','b_LFI','CTRT','C_lowflow']:
        if c in d.columns:
            d.loc[(d[c] < 0) | (d[c] > 300), c] = np.nan
    return d


def build_stack(d):
    rows = []
    for t in LANDMARKS:
        x = d.copy()
        x['landmark'] = float(t)
        x = x[x['STI'] >= t]
        x = x[x['future_target_base_frosc'].isin([0, 1])]
        x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'].isna()))]
        x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'] <= t))]
        x['future_frosc'] = np.where((x['future_target_base_frosc'] == 1) & (x['t_rosc'] > t), 1.0, 0.0)

        def by_t(col):
            return np.where(x[col].notna(), (x[col] <= t).astype(float), np.nan)
        x['epi_by_t'] = by_t('toEPItime')
        x['amio_by_t'] = by_t('toAMItime')
        x['iv_by_t'] = by_t('Ivtime')
        x['defib_by_t'] = by_t('first_defib_time_raw')

        rows.append(x)
    st = pd.concat(rows, ignore_index=True)
    st['landmark_sq'] = st['landmark'] ** 2
    st['landmark_x_tti'] = st['landmark'] * st['TTI']
    st['landmark_x_rti'] = st['landmark'] * st['RTI']
    return st


def add_time_bins(st, time_cols, max_min=60, bw=5):
    out = st.copy()
    for c in time_cols:
        if c not in out.columns:
            continue
        v = pd.to_numeric(out[c], errors='coerce')
        for lo in range(0, max_min, bw):
            hi = lo + bw
            name = f'{c}_bin_{lo}_{hi}'
            out[name] = np.where(v.notna() & (v >= lo) & (v < hi) & (out['landmark'] >= hi), 1.0, 0.0)
    return out


def fit_eval(tr, va, ycol, features, cat_features, name):
    use = [ycol] + features
    tr = tr[use].copy()
    va = va[use].copy()
    tr = tr[tr[ycol].isin([0, 1])]
    va = va[va[ycol].isin([0, 1])]

    for c in cat_features:
        tr[c] = tr[c].astype(object).where(tr[c].notna(), 'MISSING').astype(str)
        va[c] = va[c].astype(object).where(va[c].notna(), 'MISSING').astype(str)

    ytr = tr[ycol].astype(int).values
    yva = va[ycol].astype(int).values

    model = CatBoostClassifier(
        loss_function='Logloss', eval_metric='AUC', auto_class_weights='Balanced',
        learning_rate=0.03, depth=8, l2_leaf_reg=6, iterations=700,
        random_seed=2026, verbose=False
    )
    model.fit(tr[features], ytr, cat_features=cat_features)
    p = model.predict_proba(va[features])[:, 1]

    return {
        'outcome': ycol,
        'model_name': name,
        'n_train': int(len(tr)),
        'n_valid': int(len(va)),
        'event_rate_valid': float(yva.mean()),
        'auc_valid': float(roc_auc_score(yva, p)),
        'auprc_valid': float(average_precision_score(yva, p)),
        'brier_valid': float(brier_score_loss(yva, p)),
        'y_valid': yva,
        'p_valid': p,
        'model': model,
    }


def save_curves(res_list):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for r in res_list:
        y, p = r['y_valid'], r['p_valid']
        fpr, tpr, _ = roc_curve(y, p)
        pre, rec, _ = precision_recall_curve(y, p)
        label = f"{r['outcome']} (AUROC={r['auc_valid']:.3f})"
        axes[0].plot(fpr, tpr, label=label)
        label2 = f"{r['outcome']} (AUPRC={r['auprc_valid']:.3f})"
        axes[1].plot(rec, pre, label=label2)

    axes[0].plot([0, 1], [0, 1], '--', color='gray')
    axes[0].set_title('ROC curves')
    axes[0].set_xlabel('FPR')
    axes[0].set_ylabel('TPR')
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    axes[1].set_title('PR curves')
    axes[1].set_xlabel('Recall')
    axes[1].set_ylabel('Precision')
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(OUT / 'figure_focus_future_goodcpc_roc_pr.png', dpi=220)
    plt.close()


def save_feature_importance(res_list, features):
    rows = []
    for r in res_list:
        imp = r['model'].get_feature_importance()
        for f, v in zip(features, imp):
            rows.append({'outcome': r['outcome'], 'feature': f, 'importance': float(v)})
    d = pd.DataFrame(rows)
    d.to_csv(OUT / 'table_focus_future_goodcpc_feature_importance.csv', index=False)

    top = d.sort_values(['outcome', 'importance'], ascending=[True, False]).groupby('outcome').head(15).copy()
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    for ax, oc in zip(axes, ['future_frosc', 'goodcpc_bin']):
        s = top[top['outcome'] == oc].sort_values('importance', ascending=True)
        ax.barh(s['feature'], s['importance'])
        ax.set_title(f'Top features: {oc}')
        ax.grid(alpha=0.25, axis='x')
    plt.tight_layout()
    plt.savefig(OUT / 'figure_focus_future_goodcpc_feature_importance.png', dpi=220)
    plt.close()


def main():
    d = prep(load_data())
    st = build_stack(d)
    st = add_time_bins(st, ['toEPItime', 'toAMItime', 'Ivtime', 'first_defib_time_raw', 'call_to_compress', 'RTI', 'TTI'], 60, 5)

    dev = st[st['YEAR'].between(2015, 2021)].copy()
    val = st[st['YEAR'].between(2022, 2023)].copy()

    base_num = [
        'landmark','landmark_sq','g_age','RTI','TTI','TPT','call_to_compress','g_distance','distance','floor_raw','amplitude',
        'NFI','SCI','SDI','landmark_x_tti','landmark_x_rti',
        'epi_num','amiodarone','x_defib_num','epi_by_t','amio_by_t','iv_by_t','defib_by_t',
        'A_LFI','b_LFI','CTRT','C_lowflow','CPRtime','t_rosc',
        'hypertension','diabetes','stroke','Puldz','heart_disease','tuberculosis','hepatitis','LC','allergy','cancer','CRF'
    ]
    base_cat = [
        'sex_cat','witnessed_cat','bcpr_cat','shockable_cat','public_cat','famresp_cat','region_cat','newregion_cat','place2_cat','ekg_cat','elevator_cat'
    ]
    time_bin_cols = [c for c in st.columns if '_bin_' in c]

    features = [c for c in (base_num + base_cat + time_bin_cols) if c in st.columns]
    cat_features = [c for c in base_cat if c in st.columns]

    res_future = fit_eval(dev, val, 'future_frosc', features, cat_features, 'focused_no_downstream_maximal_catboost')
    res_good = fit_eval(dev, val, 'goodcpc_bin', features, cat_features, 'focused_no_downstream_maximal_catboost')

    out = pd.DataFrame([
        {k: v for k, v in res_future.items() if k not in ('y_valid', 'p_valid', 'model')},
        {k: v for k, v in res_good.items() if k not in ('y_valid', 'p_valid', 'model')},
    ])
    out.to_csv(OUT / 'table_focus_future_goodcpc_performance.csv', index=False)

    save_curves([res_future, res_good])
    save_feature_importance([res_future, res_good], features)

    with open(OUT / 'results_focus_future_goodcpc.md', 'w', encoding='utf-8') as f:
        f.write('# Focused Results: Future ROSC and Good CPC\n\n')
        f.write('## Methods (focused)\n')
        f.write('- Cohort: 2015-2023 SALS-treated adults, temporal split 2015-2021(train) vs 2022-2023(validation).\n')
        f.write('- Model: CatBoost with 0-60 min (5-min bins) time features + personalized factors (place2, fam responder, witnessed relation proxies, region, rhythm, comorbidities).\n')
        f.write('- Downstream variables excluded (no ED/hospital treatment variables).\n\n')
        f.write('## Performance\n\n')
        f.write(out.to_string(index=False))
        f.write('\n\n## Figures\n')
        f.write('- ROC/PR: `figure_focus_future_goodcpc_roc_pr.png`\n')
        f.write('- Feature importance: `figure_focus_future_goodcpc_feature_importance.png`\n')

    print(out.to_string(index=False))


if __name__ == '__main__':
    main()
