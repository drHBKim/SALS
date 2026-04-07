from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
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
        'g_distance','distance','floor_raw','amplitude','Timetobackup','backup','NFI','SCI','SDI','A_LFI','b_LFI','CTRT','C_lowflow',
        'hypertension','diabetes','stroke','Puldz','heart_disease','tuberculosis','hepatitis','LC','allergy','cancer','CRF',
        'Ivsuccess','Aairway','epinephrine_try','elevator',
        'survarr','any_edrose','allrosc','Rearrest','ReA_time','ReA_num','PCI','TTM','ECMO'
    ]
    for c in num_cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    d = d[(d['YEAR'].between(2015, 2023)) & (d['SALS'] == 1) & (d['g_age'] >= 18)].copy()

    d['future_target_base_frosc'] = map12(d['any_frosc'])
    d['goodcpc_bin'] = map12(d['goodcpc'])
    d['surdc_bin'] = map12(d['surdc'])

    d['RTI'] = d['RTI_use'].fillna(d['RTI'])
    d['STI'] = d['STI_use'].fillna(d['STI'])
    d['TTI'] = d['TTI_use'].fillna(d['TTI'])

    t_raw = d['first_rosc_time_raw'].where((d['first_rosc_time_raw'] >= 0) & (d['first_rosc_time_raw'] <= 300), np.nan)
    d['t_rosc'] = t_raw.fillna(d['CPRtime'])

    # categorical strings (personalization)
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

        # time-updated flags by landmark
        def by_t(col):
            return np.where(x[col].notna(), (x[col] <= t).astype(float), np.nan)

        x['epi_by_t'] = by_t('toEPItime')
        x['amio_by_t'] = by_t('toAMItime')
        x['iv_by_t'] = by_t('Ivtime')
        x['defib_by_t'] = by_t('first_defib_time_raw')
        x['backup_by_t'] = by_t('Timetobackup')

        rows.append(x)
    st = pd.concat(rows, ignore_index=True)
    st['landmark_sq'] = st['landmark'] ** 2
    st['landmark_x_tti'] = st['landmark'] * st['TTI']
    st['landmark_x_rti'] = st['landmark'] * st['RTI']
    return st


def add_time_bin_features(st, time_cols, max_min=60, bw=5):
    out = st.copy()
    bins = [(i, i + bw) for i in range(0, max_min, bw)]
    for c in time_cols:
        if c not in out.columns:
            continue
        v = pd.to_numeric(out[c], errors='coerce')
        for lo, hi in bins:
            name = f'{c}_bin_{lo}_{hi}'
            out[name] = np.where(v.notna() & (v >= lo) & (v < hi) & (out['landmark'] >= hi), 1.0, 0.0)
    return out


def fit_eval_catboost(tr, va, ycol, features, cat_features, model_name):
    tr = tr[[ycol] + features].copy()
    va = va[[ycol] + features].copy()
    tr = tr[tr[ycol].isin([0, 1])]
    va = va[va[ycol].isin([0, 1])]

    ytr = tr[ycol].astype(int).values
    yva = va[ycol].astype(int).values

    for c in cat_features:
        tr[c] = tr[c].astype(object).where(tr[c].notna(), 'MISSING').astype(str)
        va[c] = va[c].astype(object).where(va[c].notna(), 'MISSING').astype(str)

    Xtr = tr[features]
    Xva = va[features]

    cb = CatBoostClassifier(
        loss_function='Logloss',
        eval_metric='AUC',
        learning_rate=0.03,
        depth=8,
        l2_leaf_reg=6,
        iterations=700,
        random_seed=2026,
        verbose=False,
        auto_class_weights='Balanced'
    )
    cb.fit(Xtr, ytr, cat_features=cat_features)
    p = cb.predict_proba(Xva)[:, 1]

    auc = roc_auc_score(yva, p) if len(np.unique(yva)) == 2 else np.nan
    auprc = average_precision_score(yva, p) if len(np.unique(yva)) == 2 else np.nan
    brier = brier_score_loss(yva, p)

    return {
        'outcome': ycol,
        'model_name': model_name,
        'n_train': int(len(tr)),
        'n_valid': int(len(va)),
        'event_rate_valid': float(yva.mean()),
        'auc_valid': float(auc),
        'auprc_valid': float(auprc),
        'brier_valid': float(brier),
    }


def main():
    d = prep(load_data())
    st = build_stack(d)

    # 0-60 engineering (5-min bins)
    time_cols_for_bins = ['toEPItime', 'toAMItime', 'Ivtime', 'first_defib_time_raw', 'Timetobackup', 'call_to_compress', 'RTI', 'TTI']
    st2 = add_time_bin_features(st, time_cols_for_bins, max_min=60, bw=5)

    dev = st2[st2['YEAR'].between(2015, 2021)].copy()
    val = st2[st2['YEAR'].between(2022, 2023)].copy()

    base_num = [
        'landmark','landmark_sq','g_age','RTI','TTI','TPT','call_to_compress','g_distance','distance','floor_raw','amplitude',
        'NFI','SCI','SDI','landmark_x_tti','landmark_x_rti'
    ]
    base_cat = [
        'sex_cat','witnessed_cat','bcpr_cat','shockable_cat','public_cat','famresp_cat','region_cat','newregion_cat','place2_cat','ekg_cat','elevator_cat'
    ]
    comorb_num = ['hypertension','diabetes','stroke','Puldz','heart_disease','tuberculosis','hepatitis','LC','allergy','cancer','CRF']
    dynamic_num = ['epi_num','amiodarone','x_defib_num','epi_by_t','amio_by_t','iv_by_t','defib_by_t','backup_by_t','Timetobackup']

    time_bin_cols = [c for c in st2.columns if '_bin_' in c]

    # aggressive but clinically plausible at landmark
    strict_personalized = [c for c in (base_num + base_cat + comorb_num + dynamic_num + time_bin_cols) if c in st2.columns]
    strict_cat = [c for c in base_cat if c in st2.columns]

    # maximal performance (includes strong proxies likely close to leakage / post-landmark information)
    leak_num = ['A_LFI','b_LFI','CTRT','C_lowflow','CPRtime','t_rosc']
    maximal = [c for c in (strict_personalized + leak_num) if c in st2.columns]
    maximal_cat = strict_cat

    # ultra maximal (includes downstream/post-ED/hospital variables; exploratory only)
    ultra_num = ['survarr', 'any_edrose', 'allrosc', 'Rearrest', 'ReA_time', 'ReA_num', 'PCI', 'TTM', 'ECMO']
    ultra = [c for c in (maximal + ultra_num) if c in st2.columns]
    ultra_cat = maximal_cat

    outcomes = ['future_frosc', 'surdc_bin', 'goodcpc_bin']

    rows = []
    for y in outcomes:
        rows.append(fit_eval_catboost(dev, val, y, strict_personalized, strict_cat, 'strict_personalized_0_60_catboost'))
        rows.append(fit_eval_catboost(dev, val, y, maximal, maximal_cat, 'maximal_with_proxies_0_60_catboost'))
        rows.append(fit_eval_catboost(dev, val, y, ultra, ultra_cat, 'ultra_maximal_with_downstream_0_60_catboost'))

    res = pd.DataFrame(rows)
    res.to_csv(OUT / 'table3_challenge90_performance.csv', index=False)

    best = res.sort_values(['outcome', 'auc_valid'], ascending=[True, False]).groupby('outcome', as_index=False).first()
    best.to_csv(OUT / 'table3_challenge90_best.csv', index=False)

    with open(OUT / 'challenge90_summary.md', 'w', encoding='utf-8') as f:
        f.write('# Challenge to AUROC >= 0.90\n\n')
        f.write('## Best per outcome\n\n')
        f.write(best.to_string(index=False))
        f.write('\n\n## All models\n\n')
        f.write(res.to_string(index=False))

    print(res.to_string(index=False))


if __name__ == '__main__':
    main()
