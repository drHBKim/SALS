import os
import numpy as np
import pandas as pd
import statsmodels.api as sm
from patsy import dmatrix
import matplotlib.pyplot as plt
from scipy.stats import chi2

INPUT = 'SALS2022_ver1.0.recovered.csv'
OUTDIR = 'advanced_outputs'
os.makedirs(OUTDIR, exist_ok=True)


def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')
    return df


def build_base(df):
    df = df.copy()
    df = to_num(df, [
        'SALS', 'x_shkble', 'goodcpc', 'ECMO', 'x_defib_num', 'STI', 'CPRtime',
        'YEAR', 'REGION', 'g_age', 'g_sex', 'x_wit', 'x_bcpr', 'x_public', 'RTI', 'TTI',
        'hypertension', 'diabetes', 'stroke', 'Puldz', 'heart_disease', 'LC', 'cancer', 'CRF',
    ])
    df = df[df['goodcpc'].isin([1, 2])].copy()
    df['y'] = (df['goodcpc'] == 1).astype(int)
    main = df[(df['SALS'] == 1) & (df['x_shkble'] == 1)].copy()
    ecpr = main[main['ECMO'] == 1].copy()
    return main, ecpr


def add_covariates(data):
    d = data.copy()
    # recode categories for stable modeling
    d['g_sex'] = d['g_sex'].where(d['g_sex'].isin([1, 2]))
    d['x_wit'] = d['x_wit'].where(d['x_wit'].isin([1, 2, 9]))
    d['x_bcpr'] = d['x_bcpr'].where(d['x_bcpr'].isin([1, 2, 9]))
    d['x_public'] = d['x_public'].where(d['x_public'].isin([1, 2, 3, 4, 99]))

    # disease history: 1=yes, 2=no -> binary 1/0
    for v in ['hypertension', 'diabetes', 'stroke', 'Puldz', 'heart_disease', 'LC', 'cancer', 'CRF']:
        if v in d.columns:
            d[v] = d[v].where(d[v].isin([1, 2]))
            d[v] = d[v].map({1: 1.0, 2: 0.0})
    return d


def _dummy_block(series, prefix, min_count=10):
    s = series.astype('Int64').astype('string')
    vc = s.value_counts(dropna=True)
    keep = vc[vc >= min_count].index
    s = s.where(s.isin(keep), other='OTHER')
    dm = pd.get_dummies(s, prefix=prefix, dummy_na=False)
    if dm.shape[1] > 1:
        dm = dm.iloc[:, 1:]
    return dm


def design_matrix_linear(d, exposure, cat_vars, cont_vars, bin_vars):
    X = pd.DataFrame({
        exposure: d[exposure],
    }, index=d.index)
    for v in cont_vars:
        X[v] = d[v]
    for v in bin_vars:
        X[v] = d[v]

    for v in cat_vars:
        dm = _dummy_block(d[v], prefix=v, min_count=max(10, int(len(d) * 0.01)))
        X = pd.concat([X, dm], axis=1)

    X = X.replace([np.inf, -np.inf], np.nan).dropna()
    X = X.astype(float)
    return X


def fit_linear_logit(d, exposure, cat_vars, cont_vars, bin_vars):
    needed = [exposure, 'y'] + cat_vars + cont_vars + bin_vars
    dd = d.dropna(subset=needed).copy()
    X = design_matrix_linear(dd, exposure, cat_vars=cat_vars, cont_vars=cont_vars, bin_vars=bin_vars)
    y = dd.loc[X.index, 'y']
    X = sm.add_constant(X, has_constant='add')
    model = sm.Logit(y, X).fit(disp=0, maxiter=200)
    b = model.params[exposure]
    se = model.bse[exposure]
    return {
        'model': model,
        'n': int(len(y)),
        'events': int(y.sum()),
        'OR': float(np.exp(b)),
        'LCL': float(np.exp(b - 1.96 * se)),
        'UCL': float(np.exp(b + 1.96 * se)),
        'p': float(model.pvalues[exposure]),
        'index': X.index,
    }


def fit_linear_minimal(d, exposure):
    dd = d.dropna(subset=[exposure, 'g_age', 'YEAR', 'y']).copy()
    X = dd[[exposure, 'g_age', 'YEAR']].astype(float)
    y = dd['y']
    X = sm.add_constant(X, has_constant='add')
    try:
        m = sm.Logit(y, X).fit(disp=0, maxiter=300)
        b = m.params[exposure]
        se = m.bse[exposure]
        return {
            'n': int(len(y)),
            'events': int(y.sum()),
            'OR': float(np.exp(b)),
            'LCL': float(np.exp(b - 1.96 * se)),
            'UCL': float(np.exp(b + 1.96 * se)),
            'p': float(m.pvalues[exposure]),
            'note': 'minimal_covariate_logit',
            'model': m,
            'data': dd.copy(),
            'exposure': exposure,
        }
    except Exception:
        # regularized fallback (no Wald CI)
        m = sm.Logit(y, X).fit_regularized(disp=0)
        b = m.params[exposure]
        return {
            'n': int(len(y)),
            'events': int(y.sum()),
            'OR': float(np.exp(b)),
            'LCL': np.nan,
            'UCL': np.nan,
            'p': np.nan,
            'note': 'minimal_covariate_regularized',
            'model': m,
            'data': dd.copy(),
            'exposure': exposure,
        }


def predict_curve_minimal(mini_fit, n_grid=120):
    d = mini_fit['data'].copy()
    exposure = mini_fit['exposure']
    m = mini_fit['model']
    grid = np.linspace(d[exposure].quantile(0.02), d[exposure].quantile(0.98), n_grid)
    age = d['g_age'].median()
    year = d['YEAR'].median()
    Xp = pd.DataFrame({'const': 1.0, exposure: grid, 'g_age': age, 'YEAR': year})
    # align params
    for c in m.params.index:
        if c not in Xp.columns:
            Xp[c] = 0.0
    Xp = Xp[m.params.index].astype(float)
    eta = Xp.values @ m.params.values
    pred = 1.0 / (1.0 + np.exp(-eta))
    return pd.DataFrame({exposure: grid, 'pred_prob': pred, 'lcl': pred, 'ucl': pred})


def fit_spline_logit(d, exposure, cat_vars, cont_vars, bin_vars, knots=4):
    needed = [exposure, 'y'] + cat_vars + cont_vars + bin_vars
    dd = d.dropna(subset=needed).copy()
    # trim extremes for stability
    lo, hi = dd[exposure].quantile(0.01), dd[exposure].quantile(0.99)
    dd = dd[(dd[exposure] >= lo) & (dd[exposure] <= hi)].copy()

    spline = dmatrix(f"bs(x, df={knots}, degree=3, include_intercept=False)", {'x': dd[exposure]}, return_type='dataframe')
    spline.columns = [f'{exposure}_s{i}' for i in range(spline.shape[1])]

    X = pd.DataFrame(index=dd.index)
    for v in cont_vars:
        X[v] = dd[v]
    for v in bin_vars:
        X[v] = dd[v]
    X = pd.concat([X, spline], axis=1)

    for v in cat_vars:
        dm = _dummy_block(dd[v], prefix=v, min_count=max(10, int(len(dd) * 0.01)))
        X = pd.concat([X, dm], axis=1)

    X = X.replace([np.inf, -np.inf], np.nan).dropna()
    X = X.astype(float)
    y = dd.loc[X.index, 'y']
    X = sm.add_constant(X, has_constant='add')

    model = sm.Logit(y, X).fit(disp=0, maxiter=300)

    # linear model on same rows for LRT
    lin_df = dd.loc[X.index].copy()
    X_lin = design_matrix_linear(lin_df, exposure, cat_vars=cat_vars, cont_vars=cont_vars, bin_vars=bin_vars)
    y_lin = lin_df.loc[X_lin.index, 'y']
    X_lin = sm.add_constant(X_lin, has_constant='add')
    lin_model = sm.Logit(y_lin, X_lin).fit(disp=0, maxiter=300)

    lr_stat = 2 * (model.llf - lin_model.llf)
    df_diff = int(model.df_model - lin_model.df_model)
    p_lrt = float(chi2.sf(lr_stat, df_diff))

    return {
        'model': model,
        'n': int(len(y)),
        'events': int(y.sum()),
        'llf': float(model.llf),
        'aic': float(model.aic),
        'lin_llf': float(lin_model.llf),
        'lin_aic': float(lin_model.aic),
        'lr_stat': float(lr_stat),
        'df_diff': df_diff,
        'p_lrt': p_lrt,
        'rows': dd.loc[X.index].copy(),
        'spline_cols': list(spline.columns),
        'design_cols': list(X.columns),
        'trim_lo': float(lo),
        'trim_hi': float(hi),
        'cat_vars': cat_vars,
        'cont_vars': cont_vars,
        'bin_vars': bin_vars,
    }


def robust_lrt_pvalue(lr_stat, df_diff):
    return float(chi2.sf(lr_stat, df_diff))


def predict_curve(spline_fit, exposure, n_grid=120):
    d = spline_fit['rows'].copy()
    model = spline_fit['model']

    grid = np.linspace(d[exposure].quantile(0.02), d[exposure].quantile(0.98), n_grid)

    # representative profile (continuous mean + categorical mode)
    rep = {
        'g_age': d['g_age'].median(),
        'YEAR': d['YEAR'].median(),
        'RTI': d['RTI'].median() if 'RTI' in d else np.nan,
        'TTI': d['TTI'].median() if 'TTI' in d else np.nan,
        'REGION': d['REGION'].mode().iloc[0] if 'REGION' in d else np.nan,
        'g_sex': d['g_sex'].mode().iloc[0] if 'g_sex' in d else np.nan,
        'x_wit': d['x_wit'].mode().iloc[0] if 'x_wit' in d else np.nan,
        'x_bcpr': d['x_bcpr'].mode().iloc[0] if 'x_bcpr' in d else np.nan,
        'x_public': d['x_public'].mode().iloc[0] if 'x_public' in d else np.nan,
        'hypertension': d['hypertension'].median() if 'hypertension' in d else np.nan,
        'diabetes': d['diabetes'].median() if 'diabetes' in d else np.nan,
        'stroke': d['stroke'].median() if 'stroke' in d else np.nan,
        'Puldz': d['Puldz'].median() if 'Puldz' in d else np.nan,
        'heart_disease': d['heart_disease'].median() if 'heart_disease' in d else np.nan,
        'LC': d['LC'].median() if 'LC' in d else np.nan,
        'cancer': d['cancer'].median() if 'cancer' in d else np.nan,
        'CRF': d['CRF'].median() if 'CRF' in d else np.nan,
    }

    # build design rows exactly like fit
    pred_rows = []
    for x in grid:
        row = {exposure: x, **rep}
        pred_rows.append(row)
    pred = pd.DataFrame(pred_rows)

    spline = dmatrix("bs(x, df=4, degree=3, include_intercept=False)", {'x': pred[exposure]}, return_type='dataframe')
    spline.columns = [f'{exposure}_s{i}' for i in range(spline.shape[1])]

    Xp = pd.DataFrame(index=pred.index)
    for v in spline_fit.get('cont_vars', ['g_age', 'YEAR']):
        Xp[v] = pred[v]
    for v in spline_fit.get('bin_vars', []):
        Xp[v] = pred[v]
    Xp = pd.concat([Xp, spline], axis=1)

    for v in spline_fit.get('cat_vars', ['REGION', 'g_sex', 'x_wit', 'x_bcpr', 'x_public']):
        if v in pred.columns:
            dm = _dummy_block(pred[v], prefix=v, min_count=1)
            Xp = pd.concat([Xp, dm], axis=1)

    Xp = sm.add_constant(Xp, has_constant='add')

    # align columns with model design
    for c in model.params.index:
        if c not in Xp.columns:
            Xp[c] = 0.0
    Xp = Xp[model.params.index]
    Xp = Xp.astype(float)

    beta = model.params.values
    cov = model.cov_params().values
    Xv = Xp.values
    eta = Xv @ beta
    se = np.sqrt(np.einsum('ij,jk,ik->i', Xv, cov, Xv))
    pred = 1.0 / (1.0 + np.exp(-eta))
    lcl = 1.0 / (1.0 + np.exp(-(eta - 1.96 * se)))
    ucl = 1.0 / (1.0 + np.exp(-(eta + 1.96 * se)))

    out = pd.DataFrame({
        exposure: grid,
        'pred_prob': pred,
        'lcl': lcl,
        'ucl': ucl,
    })
    return out


def make_figure(curve_df, exposure, title, outfile):
    plt.figure(figsize=(7.2, 4.8))
    plt.plot(curve_df[exposure], curve_df['pred_prob'], linewidth=2)
    plt.fill_between(curve_df[exposure], curve_df['lcl'], curve_df['ucl'], alpha=0.2)
    plt.xlabel(exposure)
    plt.ylabel('Predicted P(good CPC)')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(outfile, dpi=180)
    plt.close()


def table1(data, cohort_name):
    d = data.copy()
    rows = []

    def add_num(var):
        s = d[var]
        g1 = d.loc[d['y'] == 1, var]
        g0 = d.loc[d['y'] == 0, var]
        rows.append({
            'cohort': cohort_name,
            'variable': var,
            'type': 'continuous',
            'overall': f"{s.mean():.2f} ({s.std():.2f})",
            'goodcpc_1': f"{g1.mean():.2f} ({g1.std():.2f})",
            'goodcpc_0': f"{g0.mean():.2f} ({g0.std():.2f})",
            'missing': int(s.isna().sum()),
        })

    def add_cat(var):
        ct_all = d[var].value_counts(dropna=False)
        ct_1 = d.loc[d['y'] == 1, var].value_counts(dropna=False)
        ct_0 = d.loc[d['y'] == 0, var].value_counts(dropna=False)
        for lv, n in ct_all.items():
            rows.append({
                'cohort': cohort_name,
                'variable': f"{var}={lv}",
                'type': 'categorical',
                'overall': f"{n} ({n/len(d):.1%})",
                'goodcpc_1': f"{ct_1.get(lv,0)} ({ct_1.get(lv,0)/max((d['y']==1).sum(),1):.1%})",
                'goodcpc_0': f"{ct_0.get(lv,0)} ({ct_0.get(lv,0)/max((d['y']==0).sum(),1):.1%})",
                'missing': int(d[var].isna().sum()) if pd.notna(lv) else int(n),
            })

    for v in ['g_age', 'x_defib_num', 'STI', 'CPRtime', 'RTI', 'TTI']:
        if v in d.columns:
            add_num(v)
    for v in ['g_sex', 'REGION', 'x_public', 'x_wit', 'x_bcpr', 'hypertension', 'diabetes', 'stroke', 'Puldz', 'heart_disease', 'LC', 'cancer', 'CRF']:
        if v in d.columns:
            add_cat(v)

    return pd.DataFrame(rows)


def analyze_cohort(data, name, exposures):
    d = add_covariates(data)
    cont_core = ['g_age', 'YEAR']
    cont_plus = ['g_age', 'YEAR', 'RTI', 'TTI']
    bin_full = ['hypertension', 'diabetes', 'stroke', 'Puldz', 'heart_disease', 'LC', 'cancer', 'CRF']
    bin_reduced = ['hypertension', 'diabetes', 'stroke', 'heart_disease', 'cancer']
    if len(d) < 400:
        candidate_specs = [
            (['g_sex', 'x_wit', 'x_bcpr'], cont_plus, bin_reduced),
            (['g_sex', 'x_wit', 'x_bcpr'], cont_core, bin_reduced),
            (['g_sex', 'x_bcpr'], cont_core, []),
            (['g_sex'], cont_core, []),
            ([], cont_core, []),
        ]
    else:
        candidate_specs = [
            (['REGION', 'g_sex', 'x_public', 'x_wit', 'x_bcpr'], cont_plus, bin_full),
            (['REGION', 'g_sex', 'x_public', 'x_wit', 'x_bcpr'], cont_plus, bin_reduced),
            (['REGION', 'g_sex', 'x_public', 'x_wit', 'x_bcpr'], cont_core, bin_reduced),
            (['REGION', 'g_sex', 'x_wit', 'x_bcpr'], cont_core, bin_reduced),
            (['REGION', 'g_sex', 'x_wit', 'x_bcpr'], cont_core, []),
            (['g_sex', 'x_wit', 'x_bcpr'], cont_core, []),
            (['g_sex'], cont_core, []),
            ([], cont_core, []),
        ]

    t1 = table1(d, name)
    t1.to_csv(os.path.join(OUTDIR, f'table1_{name}.csv'), index=False)

    rows_t2 = []

    for ex in exposures:
        dd = d.dropna(subset=[ex]).copy()
        if ex == 'x_defib_num':
            dd = dd[(dd[ex] >= 1) & (dd[ex] <= 20)]
        else:
            dd = dd[(dd[ex] >= 1) & (dd[ex] <= 120)]

        if len(dd) < 120 or dd['y'].sum() < 20:
            rows_t2.append({
                'cohort': name, 'exposure': ex, 'n': len(dd), 'events': int(dd['y'].sum()),
                'linear_OR': np.nan, 'linear_LCL': np.nan, 'linear_UCL': np.nan, 'linear_p': np.nan,
                'spline_aic': np.nan, 'linear_aic': np.nan, 'lrt_p': np.nan,
            })
            continue

        fitted = None
        for cat_vars, cont_vars, bin_vars in candidate_specs:
            try:
                lin = fit_linear_logit(dd, ex, cat_vars=cat_vars, cont_vars=cont_vars, bin_vars=bin_vars)
                spl = fit_spline_logit(dd, ex, cat_vars=cat_vars, cont_vars=cont_vars, bin_vars=bin_vars, knots=4)
                fitted = (lin, spl, cat_vars, cont_vars, bin_vars)
                break
            except Exception:
                continue
        if fitted is None:
            try:
                mini = fit_linear_minimal(dd, ex)
                curve = predict_curve_minimal(mini)
                curve.to_csv(os.path.join(OUTDIR, f'curve_{name}_{ex}.csv'), index=False)
                figfile = os.path.join(OUTDIR, f'figure_{name}_{ex}.png')
                make_figure(curve, ex, f'{name}: {ex} vs predicted good CPC (linear fallback)', figfile)
                rows_t2.append({
                    'cohort': name, 'exposure': ex, 'n': mini['n'], 'events': mini['events'],
                    'linear_OR': mini['OR'], 'linear_LCL': mini['LCL'], 'linear_UCL': mini['UCL'], 'linear_p': mini['p'],
                    'spline_aic': np.nan, 'linear_aic': np.nan, 'lrt_p': np.nan,
                    'trim_lo': np.nan, 'trim_hi': np.nan, 'used_covariates': f"g_age,YEAR ({mini['note']})",
                })
                continue
            except Exception:
                pass
            rows_t2.append({
                'cohort': name, 'exposure': ex, 'n': len(dd), 'events': int(dd['y'].sum()),
                'linear_OR': np.nan, 'linear_LCL': np.nan, 'linear_UCL': np.nan, 'linear_p': np.nan,
                'spline_aic': np.nan, 'linear_aic': np.nan, 'lrt_p': np.nan,
                'trim_lo': np.nan, 'trim_hi': np.nan, 'used_covariates': '',
            })
            continue
        lin, spl, used_cat, used_cont, used_bin = fitted
        lrt_p = spl['p_lrt']
        if np.isnan(lrt_p):
            lrt_p = robust_lrt_pvalue(spl['lr_stat'], spl['df_diff'])

        rows_t2.append({
            'cohort': name,
            'exposure': ex,
            'n': spl['n'],
            'events': spl['events'],
            'linear_OR': lin['OR'],
            'linear_LCL': lin['LCL'],
            'linear_UCL': lin['UCL'],
            'linear_p': lin['p'],
            'spline_aic': spl['aic'],
            'linear_aic': spl['lin_aic'],
            'lrt_p': lrt_p,
            'trim_lo': spl['trim_lo'],
            'trim_hi': spl['trim_hi'],
            'used_covariates': ','.join(used_cont + used_cat + used_bin),
        })

        curve = predict_curve(spl, ex)
        curve.to_csv(os.path.join(OUTDIR, f'curve_{name}_{ex}.csv'), index=False)
        figfile = os.path.join(OUTDIR, f'figure_{name}_{ex}.png')
        make_figure(curve, ex, f'{name}: {ex} vs predicted good CPC', figfile)

    t2 = pd.DataFrame(rows_t2)
    t2.to_csv(os.path.join(OUTDIR, f'table2_{name}.csv'), index=False)
    return t1, t2


def write_summary(main_t2, ecpr_t2):
    with open(os.path.join(OUTDIR, 'advanced_summary.md'), 'w', encoding='utf-8') as w:
        w.write('# Advanced SALS Analysis Summary\n\n')
        w.write('## Models\n')
        w.write('- Outcome: goodcpc (1 vs 2)\n')
        w.write('- Cohorts: Main(SALS=1 & shockable), ECPR(Main & ECMO=1)\n')
        w.write('- Covariates candidates: g_age, YEAR, RTI, TTI, REGION, g_sex, x_public, x_wit, x_bcpr, and comorbidities(hypertension/diabetes/stroke/Puldz/heart_disease/LC/cancer/CRF) with stability fallback\n')
        w.write('- Exposure models: linear logit + restricted cubic spline (df=4)\n\n')

        w.write('## Table 2 Highlights\n')
        for name, t in [('Main', main_t2), ('ECPR', ecpr_t2)]:
            w.write(f'### {name}\n')
            for _, r in t.iterrows():
                if pd.isna(r['linear_OR']):
                    w.write(f"- {r['exposure']}: n={int(r['n'])}, model unstable/insufficient\n")
                else:
                    w.write(
                        f"- {r['exposure']}: n={int(r['n'])}, OR={r['linear_OR']:.3f} "
                        f"({r['linear_LCL']:.3f}-{r['linear_UCL']:.3f}), p={r['linear_p']:.3g}, "
                        f"LRT(spline vs linear) p={r['lrt_p']:.3g}\n"
                    )
            w.write('\n')


def main():
    df = pd.read_csv(INPUT, encoding='utf-8', low_memory=False)
    main_cohort, ecpr_cohort = build_base(df)

    exposures = ['x_defib_num', 'STI', 'CPRtime']

    t1_main, t2_main = analyze_cohort(main_cohort, 'main', exposures)
    t1_ecpr, t2_ecpr = analyze_cohort(ecpr_cohort, 'ecpr', exposures)

    t1_all = pd.concat([t1_main, t1_ecpr], ignore_index=True)
    t1_all.to_csv(os.path.join(OUTDIR, 'table1_all.csv'), index=False)

    t2_all = pd.concat([t2_main, t2_ecpr], ignore_index=True)
    t2_all.to_csv(os.path.join(OUTDIR, 'table2_all.csv'), index=False)

    write_summary(t2_main, t2_ecpr)

    print('Done. Outputs in', OUTDIR)
    print('Main n:', len(main_cohort), 'ECPR n:', len(ecpr_cohort))


if __name__ == '__main__':
    main()
