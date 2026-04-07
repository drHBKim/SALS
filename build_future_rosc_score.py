from pathlib import Path
import argparse
import re
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss

OUT = Path('advanced_outputs_dynamic')
OUT.mkdir(exist_ok=True)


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
        'YEAR','SALS','g_age','any_frosc','g_sex','x_wit','x_bcpr','x_shkble','x_public','x_famresp',
        'RTI_use','STI_use','TTI_use','RTI','STI','TTI','CPRtime','first_rosc_time_raw',
        'toEPItime','toAMItime','Ivtime','first_defib_time_raw','call_to_compress','REGION','place2'
    ]
    for c in num_cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')

    d = d[(d['YEAR'].between(2015, 2023)) & (d['SALS'] == 1) & (d['g_age'] >= 18)].copy()
    d['future_target_base_frosc'] = map12(d['any_frosc'])

    d['witnessed'] = map12(d['x_wit'])
    d['bcpr'] = map12(d['x_bcpr'])
    d['shockable'] = map12(d['x_shkble'])
    d['public_place'] = map12(d['x_public'])
    d['famresp'] = map12(d['x_famresp'])

    d['RTI'] = pd.to_numeric(d.get('RTI_use', np.nan), errors='coerce').fillna(pd.to_numeric(d.get('RTI', np.nan), errors='coerce'))
    d['STI'] = pd.to_numeric(d.get('STI_use', np.nan), errors='coerce').fillna(pd.to_numeric(d.get('STI', np.nan), errors='coerce'))
    d['TTI'] = pd.to_numeric(d.get('TTI_use', np.nan), errors='coerce').fillna(pd.to_numeric(d.get('TTI', np.nan), errors='coerce'))

    t_raw = pd.to_numeric(d.get('first_rosc_time_raw', np.nan), errors='coerce')
    t_raw = t_raw.where((t_raw >= 0) & (t_raw <= 300), np.nan)
    d['t_rosc'] = t_raw.fillna(pd.to_numeric(d.get('CPRtime', np.nan), errors='coerce'))

    for c in ['RTI','STI','TTI','t_rosc','toEPItime','toAMItime','Ivtime','first_defib_time_raw','call_to_compress']:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')
            d.loc[(d[c] < 0) | (d[c] > 300), c] = np.nan

    d['region_cat'] = d['REGION'].astype('Int64').astype(str)
    d['place2_cat'] = d['place2'].astype('Int64').astype(str)
    return d


def make_landmark_dataset(d, landmark):
    x = d.copy()
    x = x[x['STI'] >= landmark]
    x = x[x['future_target_base_frosc'].isin([0, 1])]
    x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'].isna()))]
    x = x[~((x['future_target_base_frosc'] == 1) & (x['t_rosc'] <= landmark))]

    x['future_frosc'] = np.where((x['future_target_base_frosc'] == 1) & (x['t_rosc'] > landmark), 1.0, 0.0)

    x['epi_by_t'] = np.where(x['toEPItime'].notna(), (x['toEPItime'] <= landmark).astype(float), np.nan)
    x['amio_by_t'] = np.where(x['toAMItime'].notna(), (x['toAMItime'] <= landmark).astype(float), np.nan)
    x['iv_by_t'] = np.where(x['Ivtime'].notna(), (x['Ivtime'] <= landmark).astype(float), np.nan)
    x['defib_by_t'] = np.where(x['first_defib_time_raw'].notna(), (x['first_defib_time_raw'] <= landmark).astype(float), np.nan)

    x['age_cat'] = pd.cut(x['g_age'], bins=[17, 64, 74, 120], labels=['18-64', '65-74', '75+'])
    x['rti_cat'] = pd.cut(x['RTI'], bins=[-1, 6, 10, 300], labels=['0-6', '7-10', '11+'])
    x['tti_cat'] = pd.cut(x['TTI'], bins=[-1, 6, 12, 300], labels=['0-6', '7-12', '13+'])
    x['c2c_cat'] = pd.cut(x['call_to_compress'], bins=[-1, 5, 10, 300], labels=['0-5', '6-10', '11+'])

    for c in ['witnessed','bcpr','shockable','public_place','famresp','epi_by_t','amio_by_t','iv_by_t','defib_by_t']:
        x[c] = x[c].map({1.0: 'Yes', 0.0: 'No'})

    return x


def fit_score_model(dev, val, cat_vars):
    devx = dev[cat_vars].copy()
    valx = val[cat_vars].copy()
    for c in cat_vars:
        devx[c] = devx[c].astype(object).where(devx[c].notna(), 'Missing').astype(str)
        valx[c] = valx[c].astype(object).where(valx[c].notna(), 'Missing').astype(str)

    X_dev = pd.get_dummies(devx, prefix=cat_vars, prefix_sep='=', drop_first=True)
    X_val = pd.get_dummies(valx, prefix=cat_vars, prefix_sep='=', drop_first=True)
    X_val = X_val.reindex(columns=X_dev.columns, fill_value=0)

    y_dev = dev['future_frosc'].astype(int).values
    y_val = val['future_frosc'].astype(int).values

    clf = LogisticRegression(
        penalty='l2', C=1.0, solver='lbfgs', max_iter=5000, class_weight='balanced'
    )
    clf.fit(X_dev, y_dev)
    p_dev = clf.predict_proba(X_dev)[:, 1]
    p_val = clf.predict_proba(X_val)[:, 1]
    return clf, X_dev.columns.tolist(), p_dev, p_val, y_dev, y_val


def build_points_table(feature_names, coefs, scale=0.20):
    rows = []
    pat = re.compile(r'(?P<var>[^=]+)=(?P<lvl>.+)')
    for name, beta in zip(feature_names, coefs):
        m = pat.match(name)
        if m is None:
            continue
        var = m.group('var')
        lvl = m.group('lvl')
        points = int(np.round(beta / scale))
        rows.append({'variable': var, 'level': lvl, 'beta': float(beta), 'points': points})
    return pd.DataFrame(rows).sort_values(['variable', 'points'], ascending=[True, False])


def apply_points(df, pt):
    score = np.zeros(len(df), dtype=float)
    for _, r in pt.iterrows():
        var = r['variable']
        lvl = str(r['level'])
        p = float(r['points'])
        score += np.where(df[var].astype(object).where(df[var].notna(), 'Missing').astype(str) == lvl, p, 0.0)
    return score


def evaluate(y, p):
    return {
        'auc': float(roc_auc_score(y, p)),
        'auprc': float(average_precision_score(y, p)),
        'brier': float(brier_score_loss(y, p)),
        'event_rate': float(np.mean(y)),
        'n': int(len(y)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--landmark', type=int, default=20)
    args = ap.parse_args()
    lm = args.landmark

    d = prep(load_data())
    x = make_landmark_dataset(d, lm)

    use_cols = [
        'future_frosc', 'YEAR', 'age_cat', 'rti_cat', 'tti_cat', 'c2c_cat',
        'shockable','witnessed','bcpr','public_place','famresp',
        'defib_by_t','epi_by_t','iv_by_t','amio_by_t',
        'region_cat','place2_cat'
    ]
    x = x[use_cols].copy()

    dev = x[x['YEAR'].between(2015, 2021)].copy()
    val = x[x['YEAR'].between(2022, 2023)].copy()

    cat_vars = [c for c in use_cols if c not in ('future_frosc', 'YEAR')]
    model, feature_names, p_dev, p_val, y_dev, y_val = fit_score_model(dev, val, cat_vars)

    ev_dev = evaluate(y_dev, p_dev)
    ev_val = evaluate(y_val, p_val)

    pt = build_points_table(feature_names, model.coef_.ravel(), scale=0.20)
    dev['score'] = apply_points(dev, pt)
    val['score'] = apply_points(val, pt)

    risk_map = (
        val.groupby('score', as_index=False)['future_frosc']
        .agg(n='count', future_frosc_rate='mean')
    )
    risk_map = risk_map.sort_values('score')

    tag = f'landmark{lm}'
    pt.to_csv(OUT / f'scorecard_future_rosc_{tag}.csv', index=False)
    risk_map.to_csv(OUT / f'score_risk_lookup_future_rosc_{tag}.csv', index=False)

    perf = pd.DataFrame([
        {'dataset': 'derivation_2015_2021', **ev_dev},
        {'dataset': 'validation_2022_2023', **ev_val},
    ])
    perf['landmark'] = lm
    perf['model'] = 'regularized_logistic_onehot_scorecard'
    perf.to_csv(OUT / f'score_validation_future_rosc_{tag}.csv', index=False)

    with open(OUT / f'score_report_future_rosc_{tag}.md', 'w', encoding='utf-8') as f:
        f.write(f'# Future ROSC Scoring System (Landmark {lm} min)\n\n')
        f.write('## Model performance\n\n')
        f.write(perf.to_string(index=False))
        f.write('\n\n## How to use\n')
        f.write('- Sum points from scorecard according to patient categories at the landmark.\n')
        f.write('- Convert total score to predicted risk using score-risk lookup table.\n')

    print(perf.to_string(index=False))
    print('\nTop score items:')
    print(pt.head(20).to_string(index=False))


if __name__ == '__main__':
    main()
