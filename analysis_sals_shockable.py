import numpy as np
import pandas as pd
import statsmodels.api as sm

INPUT_CSV = 'SALS2022_ver1.0.recovered.csv'


def fit_logit(data: pd.DataFrame, x: str):
    X = data[[x, 'g_age', 'YEAR', 'g_sex']].copy()
    X = sm.add_constant(X, has_constant='add')
    y = data['y']
    m = sm.Logit(y, X).fit(disp=0)
    b, se = m.params[x], m.bse[x]
    orr = float(np.exp(b))
    lcl = float(np.exp(b - 1.96 * se))
    ucl = float(np.exp(b + 1.96 * se))
    return orr, lcl, ucl


def threshold_scan(data: pd.DataFrame, x: str, min_group: int = 60):
    vals = sorted(v for v in data[x].dropna().unique())
    out = []
    for k in vals:
        left = data[data[x] <= k]
        right = data[data[x] > k]
        if len(left) < min_group or len(right) < min_group:
            continue

        tmp = data.copy()
        tmp['thr'] = (tmp[x] <= k).astype(int)

        X = tmp[['thr', 'g_age', 'YEAR', 'g_sex']]
        X = sm.add_constant(X, has_constant='add')

        try:
            m = sm.Logit(tmp['y'], X).fit(disp=0)
            b, se = m.params['thr'], m.bse['thr']
            out.append(
                (
                    k,
                    len(left),
                    len(right),
                    left['y'].mean(),
                    right['y'].mean(),
                    np.exp(b),
                    np.exp(b - 1.96 * se),
                    np.exp(b + 1.96 * se),
                    m.pvalues['thr'],
                )
            )
        except Exception:
            pass

    if not out:
        return pd.DataFrame(
            columns=['k', 'n_le', 'n_gt', 'rate_le', 'rate_gt', 'OR_le_vs_gt', 'LCL', 'UCL', 'p']
        )

    return pd.DataFrame(
        out,
        columns=['k', 'n_le', 'n_gt', 'rate_le', 'rate_gt', 'OR_le_vs_gt', 'LCL', 'UCL', 'p'],
    ).sort_values('p')


def main():
    df = pd.read_csv(INPUT_CSV, encoding='utf-8', low_memory=False)

    numeric_cols = [
        'SALS', 'x_shkble', 'x_defib_num', 'STI', 'CPRtime', 'goodcpc', 'ECMO',
        'g_age', 'YEAR', 'g_sex',
    ]
    for c in numeric_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')

    base = df[df['goodcpc'].isin([1, 2])].copy()
    base['y'] = (base['goodcpc'] == 1).astype(int)

    # Main cohort: SALS 시행 + shockable
    cohort = base[(base['SALS'] == 1) & (base['x_shkble'] == 1)].copy()

    # Subgroup: ECPR(ECMO=1)
    sg = cohort[cohort['ECMO'] == 1].copy()

    ad = cohort.dropna(subset=['x_defib_num', 'g_age', 'g_sex', 'YEAR'])
    ad = ad[(ad['x_defib_num'] >= 1) & (ad['x_defib_num'] <= 20)]

    at = cohort.dropna(subset=['STI', 'g_age', 'g_sex', 'YEAR'])
    at = at[(at['STI'] >= 1) & (at['STI'] <= 120)]

    ac = cohort.dropna(subset=['CPRtime', 'g_age', 'g_sex', 'YEAR'])
    ac = ac[(ac['CPRtime'] >= 1) & (ac['CPRtime'] <= 120)]

    sg_d = sg.dropna(subset=['x_defib_num', 'g_age', 'g_sex', 'YEAR'])
    sg_d = sg_d[(sg_d['x_defib_num'] >= 1) & (sg_d['x_defib_num'] <= 20)]

    sg_t = sg.dropna(subset=['STI', 'g_age', 'g_sex', 'YEAR'])
    sg_t = sg_t[(sg_t['STI'] >= 1) & (sg_t['STI'] <= 120)]

    sg_c = sg.dropna(subset=['CPRtime', 'g_age', 'g_sex', 'YEAR'])
    sg_c = sg_c[(sg_c['CPRtime'] >= 1) & (sg_c['CPRtime'] <= 120)]

    counts = [
        ('main_n', len(cohort), cohort['y'].mean()),
        ('main_defib_n', len(ad), ad['y'].mean()),
        ('main_sti_n', len(at), at['y'].mean()),
        ('main_cpr_n', len(ac), ac['y'].mean()),
        ('ecpr_n', len(sg), sg['y'].mean() if len(sg) else np.nan),
        ('ecpr_defib_n', len(sg_d), sg_d['y'].mean() if len(sg_d) else np.nan),
        ('ecpr_sti_n', len(sg_t), sg_t['y'].mean() if len(sg_t) else np.nan),
        ('ecpr_cpr_n', len(sg_c), sg_c['y'].mean() if len(sg_c) else np.nan),
    ]
    pd.DataFrame(counts, columns=['metric', 'n', 'goodcpc_rate']).to_csv('analysis_counts.csv', index=False)

    cont_rows = []
    for group, d, x in [
        ('main', ad, 'x_defib_num'),
        ('main', at, 'STI'),
        ('main', ac, 'CPRtime'),
        ('ecpr', sg_d, 'x_defib_num'),
        ('ecpr', sg_t, 'STI'),
        ('ecpr', sg_c, 'CPRtime'),
    ]:
        if len(d) >= 120 and d['y'].sum() >= 20:
            try:
                orr, lcl, ucl = fit_logit(d, x)
                cont_rows.append((group, x, len(d), orr, lcl, ucl))
            except Exception:
                cont_rows.append((group, x, len(d), np.nan, np.nan, np.nan))
        else:
            cont_rows.append((group, x, len(d), np.nan, np.nan, np.nan))

    pd.DataFrame(
        cont_rows,
        columns=['group', 'exposure', 'n', 'adj_OR_per_unit', 'LCL', 'UCL']
    ).to_csv('analysis_continuous_or.csv', index=False)

    scans = {
        'scan_main_defib.csv': threshold_scan(ad, 'x_defib_num', min_group=80),
        'scan_main_sti.csv': threshold_scan(at, 'STI', min_group=120),
        'scan_main_cprtime.csv': threshold_scan(ac, 'CPRtime', min_group=120),
        'scan_ecpr_defib.csv': threshold_scan(sg_d, 'x_defib_num', min_group=20),
        'scan_ecpr_sti.csv': threshold_scan(sg_t, 'STI', min_group=20),
        'scan_ecpr_cprtime.csv': threshold_scan(sg_c, 'CPRtime', min_group=20),
    }
    for fn, d in scans.items():
        d.to_csv(fn, index=False)

    with open('research_prelim_results.md', 'w', encoding='utf-8') as w:
        w.write('# SALS shockable 연구 1차 결과\n\n')
        w.write('## 코호트 정의\n')
        w.write('- Main: SALS=1 AND x_shkble=1 AND goodcpc in {1,2}\n')
        w.write('- ECPR subgroup: Main 중 ECMO=1\n\n')

        w.write('## 표본 수\n')
        for m, n, r in counts:
            w.write(f'- {m}: n={n}, goodcpc(1) 비율={r:.3f}\n')
        w.write('\n')

        w.write('## 연속형 노출 (보정 OR, 1단위 증가당)\n')
        for g, x, n, orr, lcl, ucl in cont_rows:
            if pd.notna(orr):
                w.write(f'- {g}/{x}: n={n}, adj OR={orr:.3f} ({lcl:.3f}-{ucl:.3f})\n')
            else:
                w.write(f'- {g}/{x}: n={n}, 추정 불안정 또는 표본 부족\n')


if __name__ == '__main__':
    main()
