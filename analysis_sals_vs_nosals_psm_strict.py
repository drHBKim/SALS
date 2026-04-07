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
        'hypertension','diabetes','stroke','Puldz','heart_disease','LC','cancer','CRF','RTI','STI','TTI'
    ]
    df = pd.read_csv(INPUT, low_memory=False)[cols].copy()
    for c in cols:
        df[c] = to_num(df[c])

    df = df[df['SALS'].isin([1,2])].copy()
    df['sals'] = (df['SALS']==1).astype(float)
    df['y_goodcpc'] = np.where(df['goodcpc']==1,1.0,np.where(df['goodcpc']==2,0.0,np.nan))
    df['y_survadm'] = np.where(df['survadm']==1,1.0,np.where(df['survadm']==2,0.0,np.nan))
    df['y_surdc'] = np.where(df['surdc']==1,1.0,np.where(df['surdc']==2,0.0,np.nan))

    df['female'] = df['g_sex'].map({1:0.0,2:1.0})
    df['public_place'] = df['x_public'].map({1:1.0,2:0.0})
    df['witnessed'] = df['x_wit'].map({1:1.0,2:0.0})
    df['bystander_cpr'] = df['x_bcpr'].map({1:1.0,2:0.0})
    df['shockable'] = df['x_shkble'].map({1:1.0,2:0.0})

    for nm, src in [
        ('hx_htn','hypertension'),('hx_dm','diabetes'),('hx_stroke','stroke'),('hx_pulm','Puldz'),
        ('hx_heart','heart_disease'),('hx_lc','LC'),('hx_cancer','cancer'),('hx_crf','CRF')
    ]:
        df[nm] = df[src].map({1:1.0,2:0.0})

    for c in ['g_age','YEAR','RTI','STI','TTI']:
        df.loc[(df[c] < 0) | (df[c] > 5000), c] = np.nan

    return df


def design_matrix(df, covars):
    x = df[covars].copy()
    if 'REGION' in x.columns:
        x['REGION'] = x['REGION'].astype(int).astype(str)
        x = pd.get_dummies(x, columns=['REGION'], drop_first=True, dtype=float)
    return x


def smd_cont(x1, x0):
    v1 = np.nanvar(x1, ddof=1)
    v0 = np.nanvar(x0, ddof=1)
    s = np.sqrt((v1 + v0) / 2.0)
    return float((np.nanmean(x1) - np.nanmean(x0)) / s) if s > 0 else np.nan


def strict_match(data, outcome, ps_covars, exact_vars, caliper_factor=0.1):
    m = data[[outcome,'sals'] + list(dict.fromkeys(ps_covars + exact_vars))].dropna().copy()
    m = m.reset_index(drop=False).rename(columns={'index':'orig_index'})

    # exact strata key
    for v in exact_vars:
        if v == 'REGION':
            m[v] = m[v].astype(int)
        else:
            m[v] = m[v].astype(float)
    m['stratum'] = m[exact_vars].astype(str).agg('|'.join, axis=1)

    # propensity
    Xps = design_matrix(m, ps_covars)
    Xps = sm.add_constant(Xps, has_constant='add')
    ps_mod = sm.Logit(m['sals'], Xps).fit(disp=0, maxiter=500)
    m['ps'] = np.clip(ps_mod.predict(Xps), 1e-4, 1-1e-4)
    m['logit_ps'] = np.log(m['ps']/(1-m['ps']))
    cal = caliper_factor * np.nanstd(m['logit_ps'].values)

    pairs = []
    for st, g in m.groupby('stratum'):
        t = g[g['sals']==1].copy().sample(frac=1.0, random_state=2026)
        c = g[g['sals']==0].copy().sort_values('ps')
        if len(t)==0 or len(c)==0:
            continue
        avail_ps = c['ps'].values.copy()
        avail_log = c['logit_ps'].values.copy()
        avail_idx = c.index.values.copy()

        for _, tr in t.iterrows():
            if len(avail_ps)==0:
                break
            tps = tr['ps']; tlog = tr['logit_ps']
            pos = np.searchsorted(avail_ps, tps)
            cand = []
            if pos>0: cand.append(pos-1)
            if pos<len(avail_ps): cand.append(pos)
            if not cand:
                continue
            d = [abs(avail_log[j]-tlog) for j in cand]
            jloc = cand[int(np.argmin(d))]
            if abs(avail_log[jloc]-tlog) > cal:
                continue
            cr = c.loc[avail_idx[jloc]]
            pairs.append({
                'pair_id': len(pairs)+1,
                'stratum': st,
                't_orig_index': int(tr['orig_index']),
                'c_orig_index': int(cr['orig_index']),
                'ps_t': float(tr['ps']),
                'ps_c': float(cr['ps']),
                'abs_ps_diff': float(abs(tr['ps']-cr['ps'])),
                'y_t': float(tr[outcome]),
                'y_c': float(cr[outcome]),
            })
            avail_ps = np.delete(avail_ps, jloc)
            avail_log = np.delete(avail_log, jloc)
            avail_idx = np.delete(avail_idx, jloc)

    pairs = pd.DataFrame(pairs)
    if len(pairs)==0:
        return m, pairs, None, cal

    b = int(((pairs['y_t']==1) & (pairs['y_c']==0)).sum())
    c = int(((pairs['y_t']==0) & (pairs['y_c']==1)).sum())
    bcc = b + 0.5; ccc = c + 0.5
    or_m = bcc/ccc
    se = np.sqrt(1/bcc + 1/ccc)
    lcl = float(np.exp(np.log(or_m)-1.96*se))
    ucl = float(np.exp(np.log(or_m)+1.96*se))
    nd = b + c
    pm = float(binomtest(min(b,c), n=nd, p=0.5, alternative='two-sided').pvalue) if nd>0 else np.nan

    eff = {
        'n_pairs': int(len(pairs)),
        'n_disc_pairs': int(nd),
        'or_matched': float(or_m),
        'lcl95': lcl,
        'ucl95': ucl,
        'p_mcnemar': pm,
        'event_rate_treat': float(pairs['y_t'].mean()),
        'event_rate_ctrl': float(pairs['y_c'].mean()),
        'mean_abs_ps_diff': float(pairs['abs_ps_diff'].mean()),
        'caliper': float(cal),
    }
    return m, pairs, eff, cal


def matched_readjusted_or(df_base, pairs, outcome, ext_covars):
    mt = df_base[df_base['orig_index'].isin(pairs['t_orig_index'])].copy()
    mc = df_base[df_base['orig_index'].isin(pairs['c_orig_index'])].copy()
    mt['pair_id'] = pairs.set_index('t_orig_index').loc[mt['orig_index'],'pair_id'].values
    mc['pair_id'] = pairs.set_index('c_orig_index').loc[mc['orig_index'],'pair_id'].values
    mlong = pd.concat([mt,mc], ignore_index=True)

    Xraw = design_matrix(mlong, ['sals'] + ext_covars)
    X = sm.add_constant(Xraw, has_constant='add')
    y = mlong[outcome]
    try:
        fit = sm.Logit(y,X).fit(disp=0,maxiter=500)
        b = fit.params['sals']
        se = fit.bse['sals']
        p = fit.pvalues['sals']
    except Exception:
        fit = sm.Logit(y,X).fit_regularized(alpha=1.0,disp=0)
        b = fit.params['sals']
        se = fit.bse['sals'] if hasattr(fit,'bse') and 'sals' in fit.bse.index else np.nan
        p = fit.pvalues['sals'] if hasattr(fit,'pvalues') and 'sals' in fit.pvalues.index else np.nan

    return {
        'n_model': int(len(mlong)),
        'or_matched_adjusted': float(np.exp(b)),
        'lcl95': float(np.exp(b-1.96*se)) if pd.notna(se) else np.nan,
        'ucl95': float(np.exp(b+1.96*se)) if pd.notna(se) else np.nan,
        'p_value': float(p) if pd.notna(p) else np.nan,
    }


def main():
    df = prep_data()
    ext_covars = [
        'g_age','female','public_place','witnessed','bystander_cpr','shockable','YEAR','REGION',
        'hx_htn','hx_dm','hx_stroke','hx_pulm','hx_heart','hx_lc','hx_cancer','hx_crf','RTI','STI','TTI'
    ]
    exact_vars = ['shockable','witnessed','REGION']

    rows = []
    smd_rows = []
    for out_name, ycol in [('goodcpc','y_goodcpc'),('survadm','y_survadm'),('surdc','y_surdc')]:
        m, pairs, eff, cal = strict_match(df, ycol, ext_covars, exact_vars, caliper_factor=0.1)
        if eff is None:
            continue
        eff['outcome_name'] = out_name
        eff['exact_vars'] = ','.join(exact_vars)
        rows.append(eff)
        pairs.to_csv(OUT/f'sals_vs_nosals_psm_strict_pairs_{out_name}.csv', index=False)

        adj = matched_readjusted_or(m, pairs, ycol, ext_covars)
        adj['outcome_name'] = out_name
        adj['n_pairs'] = int(len(pairs))
        rows.append({'outcome_name':out_name,'model':'matched_readjusted',**adj})

        mt = m[m['orig_index'].isin(pairs['t_orig_index'])]
        mc = m[m['orig_index'].isin(pairs['c_orig_index'])]
        smd_vars = [
            'g_age','YEAR','female','public_place','witnessed','bystander_cpr','shockable',
            'hx_htn','hx_dm','hx_stroke','hx_pulm','hx_heart','hx_lc','hx_cancer','hx_crf',
            'RTI','STI','TTI'
        ]
        for v in smd_vars:
            smd_rows.append({
                'outcome_name': out_name,
                'variable': v,
                'smd_before': smd_cont(m[m['sals']==1][v], m[m['sals']==0][v]),
                'smd_after': smd_cont(mt[v], mc[v]),
            })

    # split tables
    raw = [r for r in rows if 'or_matched' in r]
    adj = [r for r in rows if 'or_matched_adjusted' in r]
    pd.DataFrame(raw).to_csv(OUT/'sals_vs_nosals_psm_strict_1to1_results.csv', index=False)
    pd.DataFrame(adj).to_csv(OUT/'sals_vs_nosals_psm_strict_1to1_adjusted_results.csv', index=False)
    pd.DataFrame(smd_rows).to_csv(OUT/'sals_vs_nosals_psm_strict_1to1_smd.csv', index=False)

    with open(OUT/'sals_vs_nosals_psm_strict_report.md','w',encoding='utf-8') as w:
        w.write('# Strict PSM 1:1 (Exact + tight caliper)\n\n')
        w.write('- Exact matching vars: shockable, witnessed, REGION\n')
        w.write('- Caliper: 0.1 * SD(logit PS)\n\n')
        if len(raw):
            w.write('## Pair-level effect (McNemar OR)\n\n')
            w.write(pd.DataFrame(raw).to_string(index=False))
            w.write('\n\n')
        if len(adj):
            w.write('## Re-adjusted OR in matched cohort\n\n')
            w.write(pd.DataFrame(adj).to_string(index=False))
            w.write('\n\n')
        if len(smd_rows):
            w.write('## SMD before/after\n\n')
            w.write(pd.DataFrame(smd_rows).to_string(index=False))
            w.write('\n')

    print('done')
    print(pd.DataFrame(raw))
    print(pd.DataFrame(adj))


if __name__ == '__main__':
    main()
