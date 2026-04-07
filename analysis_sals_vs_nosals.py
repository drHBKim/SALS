from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import binomtest

INPUT = 'SALS2022_ver1.0.recovered.csv'
OUT = Path('advanced_outputs')
OUT.mkdir(exist_ok=True)


def to_num(s):
    return pd.to_numeric(s, errors='coerce')


def prep_data():
    cols = [
        'SALS','goodcpc','survadm','surdc','YEAR','REGION','g_age','g_sex','x_public','x_wit','x_bcpr','x_shkble',
        'hypertension','diabetes','stroke','Puldz','heart_disease','LC','cancer','CRF',
        'RTI','STI','TTI'
    ]
    df = pd.read_csv(INPUT, low_memory=False)[cols].copy()
    for c in cols:
        df[c] = to_num(df[c])

    # core coding
    df = df[df['SALS'].isin([1, 2])].copy()
    df['sals'] = (df['SALS'] == 1).astype(float)

    # outcomes (1=event, 2=non-event)
    df['y_goodcpc'] = np.where(df['goodcpc'] == 1, 1.0, np.where(df['goodcpc'] == 2, 0.0, np.nan))
    df['y_survadm'] = np.where(df['survadm'] == 1, 1.0, np.where(df['survadm'] == 2, 0.0, np.nan))
    df['y_surdc'] = np.where(df['surdc'] == 1, 1.0, np.where(df['surdc'] == 2, 0.0, np.nan))

    # binary covariates
    df['female'] = df['g_sex'].map({1:0.0, 2:1.0})
    df['public_place'] = df['x_public'].map({1:1.0, 2:0.0})
    df['witnessed'] = df['x_wit'].map({1:1.0, 2:0.0})
    df['bystander_cpr'] = df['x_bcpr'].map({1:1.0, 2:0.0})
    df['shockable'] = df['x_shkble'].map({1:1.0, 2:0.0})

    for nm, src in [
        ('hx_htn', 'hypertension'), ('hx_dm', 'diabetes'), ('hx_stroke', 'stroke'), ('hx_pulm', 'Puldz'),
        ('hx_heart', 'heart_disease'), ('hx_lc', 'LC'), ('hx_cancer', 'cancer'), ('hx_crf', 'CRF')
    ]:
        df[nm] = df[src].map({1:1.0, 2:0.0})

    # sanitize continuous
    for c in ['g_age','YEAR','RTI','STI','TTI']:
        df.loc[(df[c] < 0) | (df[c] > 5000), c] = np.nan

    return df


def fit_logit(data, outcome, covars):
    m = data[[outcome, 'sals'] + covars].dropna().copy()
    if len(m) < 200:
        return None, None, None
    y = m[outcome].astype(float)
    Xraw = m[['sals'] + covars].copy()
    if 'REGION' in Xraw.columns:
        Xraw['REGION'] = Xraw['REGION'].astype(int).astype(str)
        Xraw = pd.get_dummies(Xraw, columns=['REGION'], drop_first=True, dtype=float)
    X = sm.add_constant(Xraw, has_constant='add')
    try:
        model = sm.Logit(y, X).fit(disp=0, maxiter=400)
    except Exception:
        model = sm.Logit(y, X).fit_regularized(alpha=1.0, disp=0)

    b = model.params['sals']
    se = model.bse['sals']
    p = model.pvalues['sals']
    orv = float(np.exp(b))
    lcl = float(np.exp(b - 1.96*se))
    ucl = float(np.exp(b + 1.96*se))

    return model, m, {
        'outcome': outcome,
        'n_model': int(len(m)),
        'event_rate': float(y.mean()),
        'or_sals_vs_nosals': orv,
        'lcl95': lcl,
        'ucl95': ucl,
        'p_value': float(p)
    }


def design_matrix(df, covars):
    x = df[covars].copy()
    if 'REGION' in x.columns:
        x['REGION'] = x['REGION'].astype(int).astype(str)
        x = pd.get_dummies(x, columns=['REGION'], drop_first=True, dtype=float)
    return x


def fit_iptw(data, outcome, ps_covars, outcome_covars):
    m = data[[outcome, 'sals'] + list(set(ps_covars + outcome_covars))].dropna().copy()
    if len(m) < 200:
        return None

    # propensity model P(SALS=1|X)
    Xps_raw = m[ps_covars].copy()
    if 'REGION' in Xps_raw.columns:
        Xps_raw['REGION'] = Xps_raw['REGION'].astype(int).astype(str)
        Xps_raw = pd.get_dummies(Xps_raw, columns=['REGION'], drop_first=True, dtype=float)
    Xps = sm.add_constant(Xps_raw, has_constant='add')
    ps_mod = sm.Logit(m['sals'], Xps).fit(disp=0, maxiter=300)
    ps = np.clip(ps_mod.predict(Xps), 1e-3, 1-1e-3)

    p_treat = float(m['sals'].mean())
    sw = np.where(m['sals'] == 1, p_treat/ps, (1-p_treat)/(1-ps))
    sw = np.clip(sw, np.quantile(sw, 0.01), np.quantile(sw, 0.99))

    Xo_raw = m[['sals'] + outcome_covars].copy()
    if 'REGION' in Xo_raw.columns:
        Xo_raw['REGION'] = Xo_raw['REGION'].astype(int).astype(str)
        Xo_raw = pd.get_dummies(Xo_raw, columns=['REGION'], drop_first=True, dtype=float)
    Xo = sm.add_constant(Xo_raw, has_constant='add')
    glm = sm.GLM(m[outcome], Xo, family=sm.families.Binomial(), freq_weights=sw)
    res = glm.fit(cov_type='HC0')

    b = res.params['sals']
    se = res.bse['sals']
    p = res.pvalues['sals']
    return {
        'outcome': outcome,
        'n_model': int(len(m)),
        'event_rate': float(m[outcome].mean()),
        'or_sals_vs_nosals': float(np.exp(b)),
        'lcl95': float(np.exp(b - 1.96*se)),
        'ucl95': float(np.exp(b + 1.96*se)),
        'p_value': float(p),
        'mean_sw': float(np.mean(sw)),
        'max_sw': float(np.max(sw))
    }


def fit_ps_and_match_1to1(data, outcome, ps_covars):
    m = data[[outcome, 'sals'] + ps_covars].dropna().copy()
    if len(m) < 200:
        return None, None, None

    xps = design_matrix(m, ps_covars)
    xps = sm.add_constant(xps, has_constant='add')
    ps_mod = sm.Logit(m['sals'], xps).fit(disp=0, maxiter=400)
    ps = np.clip(ps_mod.predict(xps), 1e-4, 1 - 1e-4)
    m = m.reset_index(drop=False).rename(columns={'index': 'orig_index'})
    m['ps'] = ps
    m['logit_ps'] = np.log(ps / (1 - ps))

    # 1:1 nearest-neighbor matching without replacement, caliper = 0.2*SD(logit PS)
    cal = 0.2 * np.nanstd(m['logit_ps'].values)
    treated = m[m['sals'] == 1].copy().sample(frac=1.0, random_state=2026).reset_index(drop=True)
    controls = m[m['sals'] == 0].copy().sort_values('ps').reset_index(drop=True)

    avail_ps = controls['ps'].values.copy()
    avail_logit = controls['logit_ps'].values.copy()
    avail_idx = controls.index.values.copy()
    pairs = []
    for i, tr in treated.iterrows():
        if len(avail_ps) == 0:
            break
        tps = tr['ps']
        tlog = tr['logit_ps']
        pos = np.searchsorted(avail_ps, tps)
        cand = []
        if pos > 0:
            cand.append(pos - 1)
        if pos < len(avail_ps):
            cand.append(pos)
        if not cand:
            continue
        dists = [abs(avail_logit[c] - tlog) for c in cand]
        j_local = cand[int(np.argmin(dists))]
        if abs(avail_logit[j_local] - tlog) > cal:
            continue
        ctrl_row = controls.loc[avail_idx[j_local]]
        pairs.append({
            'pair_id': len(pairs) + 1,
            't_orig_index': int(tr['orig_index']),
            'c_orig_index': int(ctrl_row['orig_index']),
            'ps_t': float(tr['ps']),
            'ps_c': float(ctrl_row['ps']),
            'abs_ps_diff': float(abs(tr['ps'] - ctrl_row['ps'])),
            'y_t': float(tr[outcome]),
            'y_c': float(ctrl_row[outcome]),
        })
        avail_ps = np.delete(avail_ps, j_local)
        avail_logit = np.delete(avail_logit, j_local)
        avail_idx = np.delete(avail_idx, j_local)

    pairs = pd.DataFrame(pairs)
    if len(pairs) == 0:
        return m, pd.DataFrame(), None

    # Matched-pair OR using discordant pairs (McNemar framework)
    b = int(((pairs['y_t'] == 1) & (pairs['y_c'] == 0)).sum())
    c = int(((pairs['y_t'] == 0) & (pairs['y_c'] == 1)).sum())
    b_cc = b + 0.5
    c_cc = c + 0.5
    or_m = float(b_cc / c_cc)
    se = np.sqrt(1.0 / b_cc + 1.0 / c_cc)
    lcl = float(np.exp(np.log(or_m) - 1.96 * se))
    ucl = float(np.exp(np.log(or_m) + 1.96 * se))
    n_disc = b + c
    p_mcnemar = float(binomtest(min(b, c), n=n_disc, p=0.5, alternative='two-sided').pvalue) if n_disc > 0 else np.nan

    eff = {
        'n_pairs': int(len(pairs)),
        'n_disc_pairs': int(n_disc),
        'b_treat1_ctrl0': int(b),
        'c_treat0_ctrl1': int(c),
        'or_matched': or_m,
        'lcl95': lcl,
        'ucl95': ucl,
        'p_mcnemar': p_mcnemar,
        'event_rate_treat': float(pairs['y_t'].mean()),
        'event_rate_ctrl': float(pairs['y_c'].mean()),
        'mean_abs_ps_diff': float(pairs['abs_ps_diff'].mean()),
        'caliper': float(cal),
    }
    return m, pairs, eff


def smd_cont(x1, x0):
    v1 = np.nanvar(x1, ddof=1)
    v0 = np.nanvar(x0, ddof=1)
    d = np.nanmean(x1) - np.nanmean(x0)
    s = np.sqrt((v1 + v0) / 2.0)
    return float(d / s) if s > 0 else np.nan


def main():
    df = prep_data()

    # crude rates
    crude = []
    for out, ycol in [('goodcpc','y_goodcpc'), ('survadm','y_survadm'), ('surdc','y_surdc')]:
        t = df[df[ycol].isin([0,1])].copy()
        for g, nm in [(1.0,'SALS'), (0.0,'No-SALS')]:
            s = t[t['sals']==g][ycol]
            crude.append({'outcome':out,'group':nm,'n':int(len(s)),'event_rate':float(s.mean())})
    crude_df = pd.DataFrame(crude)
    crude_df.to_csv(OUT/'sals_vs_nosals_crude_rates.csv', index=False)

    # covariates
    base_covars = [
        'g_age','female','public_place','witnessed','bystander_cpr','shockable','YEAR','REGION',
        'hx_htn','hx_dm','hx_stroke','hx_pulm','hx_heart','hx_lc','hx_cancer','hx_crf'
    ]
    ext_covars = base_covars + ['RTI','STI','TTI']

    rows = []
    for out, ycol in [('goodcpc','y_goodcpc'), ('survadm','y_survadm'), ('surdc','y_surdc')]:
        # base adjusted model
        _, m1, r1 = fit_logit(df, ycol, base_covars)
        r1['outcome_name'] = out
        r1['model'] = 'multivariable_base'
        rows.append(r1)

        # extended adjusted model (includes time intervals)
        _, m2, r2 = fit_logit(df, ycol, ext_covars)
        r2['outcome_name'] = out
        r2['model'] = 'multivariable_extended_with_RTI_STI_TTI'
        rows.append(r2)

        # IPTW sensitivity (base confounders)
        iptw = fit_iptw(df, ycol, base_covars, ['shockable','witnessed','g_age','REGION'])
        if iptw is not None:
            iptw['outcome_name'] = out
            iptw['model'] = 'IPTW_sensitivity'
            rows.append(iptw)

    res_df = pd.DataFrame(rows)
    res_df.to_csv(OUT/'sals_vs_nosals_adjusted_effects.csv', index=False)

    # Extended model only summary
    ext_df = res_df[res_df['model'] == 'multivariable_extended_with_RTI_STI_TTI'].copy()
    ext_df[['outcome_name','n_model','event_rate','or_sals_vs_nosals','lcl95','ucl95','p_value']].to_csv(
        OUT/'sals_vs_nosals_extended_model_results.csv', index=False
    )

    # 1:1 PS matching (using extended covariates)
    ps_covars = ext_covars.copy()
    psm_rows = []
    smd_rows = []
    psm_adj_rows = []
    for out, ycol in [('goodcpc', 'y_goodcpc'), ('survadm', 'y_survadm')]:
        m_ps, pairs, eff = fit_ps_and_match_1to1(df, ycol, ps_covars)
        if eff is None:
            continue
        eff['outcome_name'] = out
        psm_rows.append(eff)
        pairs.to_csv(OUT / f'sals_vs_nosals_psm_pairs_{out}.csv', index=False)

        # Doubly robust style: outcome regression in matched cohort (cluster-robust by pair)
        mt = m_ps[m_ps['orig_index'].isin(pairs['t_orig_index'])].copy()
        mc = m_ps[m_ps['orig_index'].isin(pairs['c_orig_index'])].copy()
        mt['pair_id'] = pairs.set_index('t_orig_index').loc[mt['orig_index'], 'pair_id'].values
        mc['pair_id'] = pairs.set_index('c_orig_index').loc[mc['orig_index'], 'pair_id'].values
        mlong = pd.concat([mt, mc], ignore_index=True)
        Xraw = design_matrix(mlong, ['sals'] + ext_covars)
        X = sm.add_constant(Xraw, has_constant='add')
        y = mlong[ycol].astype(float)
        try:
            mfit = sm.Logit(y, X).fit(disp=0, maxiter=500)
            rr = mfit.get_robustcov_results(cov_type='cluster', groups=mlong['pair_id'])
            b = rr.params['sals']
            se = rr.bse['sals']
            pv = rr.pvalues['sals']
        except Exception:
            mfit = sm.Logit(y, X).fit_regularized(alpha=1.0, disp=0)
            b = mfit.params['sals']
            se = mfit.bse['sals'] if hasattr(mfit, 'bse') and 'sals' in mfit.bse.index else np.nan
            pv = mfit.pvalues['sals'] if hasattr(mfit, 'pvalues') and 'sals' in mfit.pvalues.index else np.nan

        psm_adj_rows.append({
            'outcome_name': out,
            'n_pairs': int(len(pairs)),
            'n_model': int(len(mlong)),
            'or_matched_adjusted': float(np.exp(b)),
            'lcl95': float(np.exp(b - 1.96 * se)) if pd.notna(se) else np.nan,
            'ucl95': float(np.exp(b + 1.96 * se)) if pd.notna(se) else np.nan,
            'p_value': float(pv) if pd.notna(pv) else np.nan
        })

        # SMD before matching
        before = m_ps.copy()
        after_t = before[before['orig_index'].isin(pairs['t_orig_index'])].copy()
        after_c = before[before['orig_index'].isin(pairs['c_orig_index'])].copy()
        for v in ['g_age','RTI','STI','TTI']:
            smd_b = smd_cont(before[before['sals']==1][v], before[before['sals']==0][v])
            smd_a = smd_cont(after_t[v], after_c[v])
            smd_rows.append({'outcome_name': out, 'variable': v, 'smd_before': smd_b, 'smd_after': smd_a})

    psm_df = pd.DataFrame(psm_rows)
    psm_df.to_csv(OUT/'sals_vs_nosals_psm_1to1_results.csv', index=False)
    pd.DataFrame(smd_rows).to_csv(OUT/'sals_vs_nosals_psm_1to1_smd.csv', index=False)
    pd.DataFrame(psm_adj_rows).to_csv(OUT/'sals_vs_nosals_psm_1to1_adjusted_results.csv', index=False)

    # report md
    def ptxt(p):
        if pd.isna(p):
            return 'NA'
        return '<0.001' if p < 0.001 else f'{p:.3f}'

    def df_to_md(df):
        cols = list(df.columns)
        lines = []
        lines.append("| " + " | ".join(cols) + " |")
        lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
        for _, row in df.iterrows():
            vals = []
            for c in cols:
                v = row[c]
                if pd.isna(v):
                    vals.append("")
                elif isinstance(v, (float, np.floating)):
                    vals.append(f"{v:.6g}")
                else:
                    vals.append(str(v))
            lines.append("| " + " | ".join(vals) + " |")
        return "\n".join(lines)

    with open(OUT/'sals_vs_nosals_report.md', 'w', encoding='utf-8') as w:
        w.write('# SALS vs No-SALS adjusted comparison\n\n')
        w.write('## Crude event rates\n\n')
        w.write(df_to_md(crude_df))
        w.write('\n\n## Adjusted effect of SALS (OR for SALS vs No-SALS)\n\n')
        show = res_df[['outcome_name','model','n_model','event_rate','or_sals_vs_nosals','lcl95','ucl95','p_value']].copy()
        w.write(df_to_md(show))
        w.write('\n\n## Extended model only (requested)\n\n')
        w.write(df_to_md(ext_df[['outcome_name','n_model','event_rate','or_sals_vs_nosals','lcl95','ucl95','p_value']]))
        w.write('\n\n## 1:1 Propensity Score Matching (extended covariates)\n\n')
        if len(psm_df):
            w.write(df_to_md(psm_df[['outcome_name','n_pairs','event_rate_treat','event_rate_ctrl','or_matched','lcl95','ucl95','p_mcnemar','mean_abs_ps_diff','caliper']]))
            if len(psm_adj_rows):
                w.write('\n\n### Matched cohort re-adjusted OR (extended covariates)\n\n')
                w.write(df_to_md(pd.DataFrame(psm_adj_rows)))
            w.write('\n\n### Matching balance (SMD)\n\n')
            w.write(df_to_md(pd.DataFrame(smd_rows)))
        else:
            w.write('No matched cohort was produced.\n')
        w.write('\n\n## Interpretation (Extended model + PSM)\n')
        for out in ['goodcpc','survadm','surdc']:
            t_ext = ext_df[ext_df['outcome_name'] == out]
            t_psm = psm_df[psm_df['outcome_name'] == out]
            t_psm_adj = pd.DataFrame(psm_adj_rows)
            t_psm_adj = t_psm_adj[t_psm_adj['outcome_name'] == out]
            if len(t_ext) == 1:
                r = t_ext.iloc[0]
                direction = '유리' if r['or_sals_vs_nosals'] > 1 else '불리'
                w.write(f"- {out} (확장모델): SALS군 OR {r['or_sals_vs_nosals']:.3f} (95% CI {r['lcl95']:.3f}-{r['ucl95']:.3f}, p={ptxt(r['p_value'])})로 {direction}한 방향.\n")
            if len(t_psm) == 1:
                r = t_psm.iloc[0]
                direction = '유리' if r['or_matched'] > 1 else '불리'
                w.write(f"- {out} (PSM 1:1, pair-level): OR {r['or_matched']:.3f} (95% CI {r['lcl95']:.3f}-{r['ucl95']:.3f}, McNemar p={ptxt(r['p_mcnemar'])})로 {direction}한 방향.\n")
            if len(t_psm_adj) == 1:
                r = t_psm_adj.iloc[0]
                direction = '유리' if r['or_matched_adjusted'] > 1 else '불리'
                w.write(f"- {out} (PSM 1:1 후 재보정): OR {r['or_matched_adjusted']:.3f} (95% CI {r['lcl95']:.3f}-{r['ucl95']:.3f}, p={ptxt(r['p_value'])})로 {direction}한 방향.\n")

    print('done')
    print(crude_df)
    print(res_df[['outcome_name','model','n_model','or_sals_vs_nosals','lcl95','ucl95','p_value']])
    print(psm_df)


if __name__ == '__main__':
    main()
