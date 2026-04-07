from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.isotonic import IsotonicRegression
import statsmodels.api as sm

OUT = Path('advanced_outputs_dynamic')
OUT.mkdir(exist_ok=True)

LANDMARKS = [10, 15, 20, 25, 30]


def map12(s):
    return np.where(s == 1, 1.0, np.where(s == 2, 0.0, np.nan))


def load_enriched():
    p = OUT / 'sals_2015_2023_enriched_backbone.csv'
    if not p.exists():
        raise FileNotFoundError(str(p))
    d = pd.read_csv(p, low_memory=False)
    return d


def prep_base(df):
    d = df.copy()
    num_cols = [
        'YEAR','SALS','g_age','goodcpc','surdc','any_frosc','g_sex','x_wit','x_bcpr','x_shkble','x_public',
        'RTI_use','STI_use','TTI_use','RTI','STI','TTI','CPRtime','first_rosc_time_raw',
        'toEPItime','toAMItime','Ivtime','call_to_compress','epi_num','amiodarone','x_defib_num',
        'g_distance','floor_raw','Timetobackup','backup','NFI','SCI','SDI'
    ]
    for c in num_cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    d = d[(d['YEAR'].between(2015, 2023)) & (d['SALS'] == 1) & (d['g_age'] >= 18)].copy()

    d['future_target_base_frosc'] = map12(d['any_frosc'])
    d['goodcpc_bin'] = map12(d['goodcpc'])
    d['surdc_bin'] = map12(d['surdc'])

    d['female'] = np.where(d['g_sex'] == 2, 1.0, np.where(d['g_sex'] == 1, 0.0, np.nan))
    d['witnessed'] = np.where(d['x_wit'] == 1, 1.0, np.where(d['x_wit'] == 2, 0.0, np.nan))
    d['bcpr'] = np.where(d['x_bcpr'] == 1, 1.0, np.where(d['x_bcpr'] == 2, 0.0, np.nan))
    d['shockable'] = np.where(d['x_shkble'] == 1, 1.0, np.where(d['x_shkble'] == 2, 0.0, np.nan))
    d['public_place'] = np.where(d['x_public'] == 1, 1.0, np.where(d['x_public'] == 2, 0.0, np.nan))

    d['RTI'] = d['RTI_use'].fillna(d['RTI'])
    d['STI'] = d['STI_use'].fillna(d['STI'])
    d['TTI'] = d['TTI_use'].fillna(d['TTI'])

    t_raw = d['first_rosc_time_raw'].where((d['first_rosc_time_raw'] >= 0) & (d['first_rosc_time_raw'] <= 300), np.nan)
    d['t_rosc'] = t_raw.fillna(d['CPRtime'])

    d['region_cat'] = d['REGION'].astype('Int64').astype(str)
    if 'x_EKG' in d.columns:
        d['initial_rhythm_cat'] = d['x_EKG'].astype(str)
    elif 'x_ecg' in d.columns:
        d['initial_rhythm_cat'] = d['x_ecg'].astype(str)
    else:
        d['initial_rhythm_cat'] = 'NA'

    # sanitize times
    for c in ['RTI','STI','TTI','toEPItime','toAMItime','Ivtime','call_to_compress','t_rosc','g_distance','floor_raw','Timetobackup','NFI','SCI','SDI','CTRT','A_LFI','b_LFI','C_lowflow']:
        if c in d.columns:
            d.loc[(d[c] < 0) | (d[c] > 300), c] = np.nan

    # common binary baseline covariates
    for c in [
        'hypertension', 'diabetes', 'stroke', 'Puldz', 'heart_disease', 'tuberculosis',
        'hepatitis', 'LC', 'allergy', 'cancer', 'CRF', 'x_famresp', 'backup', 'elevator'
    ]:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    return d


def build_stack(d):
    rows = []
    for t in LANDMARKS:
        x = d.copy()
        x['landmark'] = float(t)
        x = x[x['STI'] >= t]
        x = x[x['future_target_base_frosc'].isin([0,1])]
        x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'].isna()))]
        x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'] <= t))]

        x['future_frosc'] = np.where((x['future_target_base_frosc'] == 1) & (x['t_rosc'] > t), 1.0, 0.0)

        x['epi_by_t'] = np.where(x['toEPItime'].notna(), (x['toEPItime'] <= t).astype(float), np.nan)
        x['amio_by_t'] = np.where(x['toAMItime'].notna(), (x['toAMItime'] <= t).astype(float), np.nan)
        x['iv_by_t'] = np.where(x['Ivtime'].notna(), (x['Ivtime'] <= t).astype(float), np.nan)
        x['backup_by_t'] = np.where(x['Timetobackup'].notna(), (x['Timetobackup'] <= t).astype(float), np.nan)

        # defib by t from raw first_defib time if numeric-minute style (<=300), else fallback any defib
        if 'first_defib_time_raw' in x.columns:
            fd = pd.to_numeric(x['first_defib_time_raw'], errors='coerce')
            fd = fd.where((fd >= 0) & (fd <= 300), np.nan)
            x['defib_by_t'] = np.where(fd.notna(), (fd <= t).astype(float), np.where(x['x_defib_num'].notna(), (x['x_defib_num'] > 0).astype(float), np.nan))
        else:
            x['defib_by_t'] = np.where(x['x_defib_num'].notna(), (x['x_defib_num'] > 0).astype(float), np.nan)

        rows.append(x)
    st = pd.concat(rows, ignore_index=True)
    st['landmark_sq'] = st['landmark'] ** 2
    st['landmark_x_tti'] = st['landmark'] * st['TTI']
    st['landmark_x_rti'] = st['landmark'] * st['RTI']
    st['landmark_x_shockable'] = st['landmark'] * st['shockable']
    st['landmark_x_witnessed'] = st['landmark'] * st['witnessed']
    st['landmark_x_bcpr'] = st['landmark'] * st['bcpr']
    return st


def calib_intercept_slope(y, p):
    eps = 1e-6
    lp = np.log(np.clip(p, eps, 1-eps) / np.clip(1-p, eps, 1-eps))
    X = sm.add_constant(lp, has_constant='add')
    m = sm.Logit(y, X).fit(disp=0)
    params = np.asarray(m.params)
    return float(params[0]), float(params[1])


def build_pipeline(num_features, cat_features, algo_name):
    pre = ColumnTransformer([
        ('num', Pipeline([
            ('imp', SimpleImputer(strategy='median', add_indicator=True)),
            ('sc', StandardScaler(with_mean=False))
        ]), num_features),
        ('cat', Pipeline([
            ('imp', SimpleImputer(strategy='most_frequent')),
            ('oh', OneHotEncoder(handle_unknown='ignore'))
        ]), cat_features)
    ], remainder='drop')

    if algo_name == 'logit_en':
        clf = LogisticRegression(
            solver='saga', l1_ratio=0.2,
            C=0.8, max_iter=8000, class_weight='balanced', n_jobs=None
        )
    elif algo_name == 'rf':
        clf = RandomForestClassifier(
            n_estimators=500, max_depth=10, min_samples_leaf=20,
            random_state=2026, n_jobs=-1, class_weight='balanced_subsample'
        )
    else:
        return None

    return Pipeline([
        ('pre', pre),
        ('clf', clf)
    ])


def evaluate_predictions(y_true, p):
    auc = roc_auc_score(y_true, p) if len(np.unique(y_true)) == 2 else np.nan
    auprc = average_precision_score(y_true, p) if len(np.unique(y_true)) == 2 else np.nan
    brier = brier_score_loss(y_true, p)
    cint, cslope = calib_intercept_slope(y_true, p)
    return float(auc), float(auprc), float(brier), float(cint), float(cslope)


def evaluate_model(train, valid, outcome, feature_set_name, num_features, cat_features, algo_name):
    tr = train[[outcome, 'YEAR'] + num_features + cat_features].copy()
    va = valid[[outcome, 'YEAR'] + num_features + cat_features].copy()
    tr = tr[tr[outcome].isin([0,1])]
    va = va[va[outcome].isin([0,1])]

    # keep rows with at least some predictors
    tr = tr.dropna(subset=num_features + cat_features, how='all')
    va = va.dropna(subset=num_features + cat_features, how='all')
    if len(tr) < 500 or len(va) < 200:
        return None

    for c in cat_features:
        tr[c] = tr[c].astype(str)
        va[c] = va[c].astype(str)

    ytr = tr[outcome].astype(int).values
    yva = va[outcome].astype(int).values

    pipe = build_pipeline(num_features, cat_features, algo_name)
    if pipe is None:
        return None
    pipe.fit(tr[num_features + cat_features], ytr)
    p = pipe.predict_proba(va[num_features + cat_features])[:,1]

    auc, auprc, brier, cint, cslope = evaluate_predictions(yva, p)

    return {
        'outcome': outcome,
        'feature_set': feature_set_name,
        'algorithm': algo_name,
        'n_train': int(len(tr)),
        'n_valid': int(len(va)),
        'event_rate_valid': float(yva.mean()),
        'auc_valid': float(auc),
        'auprc_valid': float(auprc),
        'brier_valid': float(brier),
        'calibration_intercept': cint,
        'calibration_slope': cslope,
    }


def draw_auc_comparison(df: pd.DataFrame):
    if df.empty:
        return
    d = df.copy()
    d['model'] = d['feature_set'] + ' + ' + d['algorithm']
    outcomes = ['future_frosc', 'surdc_bin', 'goodcpc_bin']
    labels = {
        'future_frosc': 'Future prehospital ROSC',
        'surdc_bin': 'Survival to discharge',
        'goodcpc_bin': 'Good CPC',
    }
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharey=True)
    for i, o in enumerate(outcomes):
        ax = axes[i]
        sub = d[d['outcome'] == o].sort_values('auc_valid', ascending=True)
        ax.barh(sub['model'], sub['auc_valid'], color='#4C78A8')
        ax.set_title(labels.get(o, o))
        ax.set_xlabel('AUROC')
        ax.set_xlim(0.5, 0.95)
        ax.grid(axis='x', linestyle='--', alpha=0.3)
        if i != 0:
            ax.set_ylabel('')
        for y, v in enumerate(sub['auc_valid']):
            ax.text(v + 0.005, y, f'{v:.3f}', va='center', fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT / 'figure5_model_tuning_auc.png', dpi=220)
    plt.close()


def evaluate_landmark_specific_frosc(st, feature_set, algos=('logit_en', 'rf')):
    num_features = [x for x in feature_set['num'] if x not in ('landmark', 'landmark_sq')]
    cat_features = feature_set['cat']
    rows = []
    for t in LANDMARKS:
        tr = st[(st['YEAR'].between(2015, 2021)) & (st['landmark'] == t)].copy()
        va = st[(st['YEAR'].between(2022, 2023)) & (st['landmark'] == t)].copy()
        for algo in algos:
            r = evaluate_model(tr, va, 'future_frosc', f'landmark_{t}', num_features, cat_features, algo)
            if r is None:
                continue
            r['landmark'] = t
            rows.append(r)
    all_df = pd.DataFrame(rows)
    all_df.to_csv(OUT / 'table3_future_frosc_landmark_specific_all.csv', index=False)
    best_df = all_df.sort_values(['landmark', 'auc_valid'], ascending=[True, False]).groupby('landmark', as_index=False).first()
    best_df.to_csv(OUT / 'table3_future_frosc_landmark_specific.csv', index=False)
    return best_df


def draw_landmark_auc(df_global, df_lm):
    if df_global.empty or df_lm.empty:
        return
    base = float(df_global[(df_global['outcome'] == 'future_frosc') & (df_global['feature_set'] == 'core_clean') & (df_global['algorithm'] == 'logit_en')]['auc_valid'].iloc[0])
    x = df_lm['landmark'].astype(int).tolist()
    y = df_lm['auc_valid'].tolist()
    plt.figure(figsize=(7, 4.2))
    plt.plot(x, y, marker='o', color='#1f77b4', label='Landmark-specific model')
    plt.axhline(base, color='#d62728', linestyle='--', label=f'Unified model AUROC={base:.3f}')
    for xi, yi in zip(x, y):
        plt.text(xi, yi + 0.004, f'{yi:.3f}', ha='center', fontsize=8)
    plt.ylim(0.6, 0.82)
    plt.xlabel('Landmark (minutes)')
    plt.ylabel('AUROC (future prehospital ROSC)')
    plt.title('Future ROSC AUROC: unified vs landmark-specific')
    plt.grid(alpha=0.25, linestyle='--')
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT / 'figure6_landmark_specific_frosc_auc.png', dpi=220)
    plt.close()


def calibration_for_future_frosc(st, feature_set, algo='logit_en'):
    num_features = feature_set['num']
    cat_features = feature_set['cat']
    cols = ['future_frosc', 'YEAR'] + num_features + cat_features

    tr = st[(st['YEAR'].between(2015, 2021))][cols].copy()
    cal = st[(st['YEAR'] == 2022)][cols].copy()
    va = st[(st['YEAR'] == 2023)][cols].copy()
    for c in cat_features:
        tr[c] = tr[c].astype(str)
        cal[c] = cal[c].astype(str)
        va[c] = va[c].astype(str)

    tr = tr[tr['future_frosc'].isin([0, 1])].dropna(subset=num_features + cat_features, how='all')
    cal = cal[cal['future_frosc'].isin([0, 1])].dropna(subset=num_features + cat_features, how='all')
    va = va[va['future_frosc'].isin([0, 1])].dropna(subset=num_features + cat_features, how='all')

    ytr = tr['future_frosc'].astype(int).values
    ycal = cal['future_frosc'].astype(int).values
    yva = va['future_frosc'].astype(int).values

    pipe = build_pipeline(num_features, cat_features, algo)
    pipe.fit(tr[num_features + cat_features], ytr)
    p_cal = pipe.predict_proba(cal[num_features + cat_features])[:, 1]
    p_va = pipe.predict_proba(va[num_features + cat_features])[:, 1]

    eps = 1e-6
    lp_cal = np.log(np.clip(p_cal, eps, 1 - eps) / np.clip(1 - p_cal, eps, 1 - eps)).reshape(-1, 1)
    lp_va = np.log(np.clip(p_va, eps, 1 - eps) / np.clip(1 - p_va, eps, 1 - eps)).reshape(-1, 1)

    platt = LogisticRegression(solver='lbfgs', max_iter=2000)
    platt.fit(lp_cal, ycal)
    p_va_platt = platt.predict_proba(lp_va)[:, 1]

    iso = IsotonicRegression(out_of_bounds='clip')
    iso.fit(p_cal, ycal)
    p_va_iso = np.clip(iso.predict(p_va), 0, 1)

    rows = []
    for name, p in [
        ('uncalibrated', p_va),
        ('platt', p_va_platt),
        ('isotonic', p_va_iso),
    ]:
        auc, auprc, brier, cint, cslope = evaluate_predictions(yva, p)
        rows.append({
            'method': name,
            'n_train': int(len(tr)),
            'n_calibration': int(len(cal)),
            'n_valid': int(len(va)),
            'event_rate_valid': float(yva.mean()),
            'auc_valid': auc,
            'auprc_valid': auprc,
            'brier_valid': brier,
            'calibration_intercept': cint,
            'calibration_slope': cslope,
        })
    out = pd.DataFrame(rows)
    out.to_csv(OUT / 'table3_future_frosc_calibration.csv', index=False)

    # reliability curve
    plt.figure(figsize=(5.2, 4.8))
    bins = np.linspace(0, 1, 11)
    for name, p, color in [
        ('Uncalibrated', p_va, '#1f77b4'),
        ('Platt', p_va_platt, '#ff7f0e'),
        ('Isotonic', p_va_iso, '#2ca02c'),
    ]:
        idx = np.digitize(p, bins) - 1
        pred = []
        obs = []
        for b in range(10):
            m = idx == b
            if m.sum() < 100:
                continue
            pred.append(float(np.mean(p[m])))
            obs.append(float(np.mean(yva[m])))
        if pred:
            plt.plot(pred, obs, marker='o', label=name, color=color)
    plt.plot([0, 1], [0, 1], linestyle='--', color='gray')
    plt.xlabel('Predicted probability')
    plt.ylabel('Observed probability')
    plt.title('Future ROSC calibration curve')
    plt.legend()
    plt.grid(alpha=0.25, linestyle='--')
    plt.tight_layout()
    plt.savefig(OUT / 'figure7_future_frosc_calibration_curve.png', dpi=220)
    plt.close()

    return out


def main():
    d = prep_base(load_enriched())
    st = build_stack(d)

    dev = st[st['YEAR'].between(2015, 2021)].copy()
    val = st[st['YEAR'].between(2022, 2023)].copy()

    feature_sets = {
        # strict non-leaky core (all known at/before landmark)
        'core_clean': {
            'num': [
                'landmark', 'landmark_sq', 'g_age', 'RTI', 'TTI',
                'landmark_x_tti', 'landmark_x_rti', 'landmark_x_shockable',
                'landmark_x_witnessed', 'landmark_x_bcpr'
            ],
            'cat': ['female', 'witnessed', 'bcpr', 'shockable', 'public_place', 'region_cat'],
        },
        # add pre-arrest history and location burden
        'utstein_comorb': {
            'num': [
                'landmark', 'landmark_sq', 'g_age', 'RTI', 'TTI', 'call_to_compress',
                'g_distance', 'floor_raw', 'landmark_x_tti', 'landmark_x_rti',
                'landmark_x_shockable', 'landmark_x_witnessed', 'landmark_x_bcpr'
            ],
            'cat': [
                'female', 'witnessed', 'bcpr', 'shockable', 'public_place', 'region_cat',
                'initial_rhythm_cat', 'hypertension', 'diabetes', 'stroke', 'Puldz',
                'heart_disease', 'cancer', 'CRF', 'x_famresp', 'elevator'
            ],
        },
        # add time-updated treatments up to landmark only
        'dynamic_treatments': {
            'num': [
                'landmark', 'landmark_sq', 'g_age', 'RTI', 'TTI', 'call_to_compress',
                'g_distance', 'floor_raw', 'Timetobackup', 'landmark_x_tti',
                'landmark_x_rti', 'landmark_x_shockable', 'landmark_x_witnessed',
                'landmark_x_bcpr'
            ],
            'cat': [
                'female', 'witnessed', 'bcpr', 'shockable', 'public_place', 'region_cat',
                'initial_rhythm_cat', 'epi_by_t', 'amio_by_t', 'iv_by_t', 'defib_by_t',
                'backup_by_t'
            ],
        },
        # full clean set: baseline + comorbidity + dynamic treatment-by-time
        'full_clean': {
            'num': [
                'landmark', 'landmark_sq', 'g_age', 'RTI', 'TTI', 'call_to_compress',
                'g_distance', 'floor_raw', 'Timetobackup', 'landmark_x_tti',
                'landmark_x_rti', 'landmark_x_shockable', 'landmark_x_witnessed',
                'landmark_x_bcpr'
            ],
            'cat': [
                'female', 'witnessed', 'bcpr', 'shockable', 'public_place', 'region_cat',
                'initial_rhythm_cat', 'hypertension', 'diabetes', 'stroke', 'Puldz',
                'heart_disease', 'cancer', 'CRF', 'x_famresp', 'elevator',
                'epi_by_t', 'amio_by_t', 'iv_by_t', 'defib_by_t', 'backup_by_t'
            ],
        },
    }

    outcomes = ['future_frosc', 'surdc_bin', 'goodcpc_bin']
    algos = ['logit_en', 'rf']

    rows = []
    for y in outcomes:
        for fsn, fs in feature_sets.items():
            for algo in algos:
                r = evaluate_model(dev, val, y, fsn, fs['num'], fs['cat'], algo)
                if r is not None:
                    rows.append(r)

    res = pd.DataFrame(rows)
    res.to_csv(OUT / 'table3_model_tuning_comparison.csv', index=False)

    # choose best by AUROC per outcome
    best = res.sort_values(['outcome','auc_valid'], ascending=[True,False]).groupby('outcome', as_index=False).first()
    best.to_csv(OUT / 'table3_model_best_performance.csv', index=False)
    draw_auc_comparison(res)

    # 1) landmark-specific model for future prehospital ROSC
    lm_res = evaluate_landmark_specific_frosc(st, feature_sets['core_clean'], algos=('logit_en', 'rf'))
    draw_landmark_auc(res, lm_res)

    # 2) explicit probability calibration for future prehospital ROSC
    cal_res = calibration_for_future_frosc(st, feature_sets['core_clean'], algo='logit_en')

    # quick markdown summary
    with open(OUT / 'model_tuning_summary.md', 'w', encoding='utf-8') as w:
        w.write('# Dynamic Model Tuning Summary\n\n')
        w.write('## Best per outcome\n\n')
        w.write(best.to_string(index=False))
        w.write('\n\n## Full comparison\n\n')
        w.write(res.sort_values(['outcome','auc_valid'], ascending=[True,False]).to_string(index=False))
        w.write('\n\n## Landmark-specific future ROSC\n\n')
        w.write(lm_res.to_string(index=False))
        w.write('\n\n## Future ROSC calibration\n\n')
        w.write(cal_res.to_string(index=False))

    print('done')
    print(best[['outcome','feature_set','algorithm','auc_valid','auprc_valid','brier_valid']].to_string(index=False))


if __name__ == '__main__':
    main()
