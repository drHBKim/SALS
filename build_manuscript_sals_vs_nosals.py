from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path('advanced_outputs')
OUT.mkdir(exist_ok=True)


def pfmt(p):
    if pd.isna(p):
        return 'NA'
    if p < 0.001:
        return '<0.001'
    return f'{p:.3f}'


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


def draw_box(ax, x, y, w, h, text, fc='#f7f7f7'):
    box = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.02',
                         linewidth=1.2, edgecolor='#333333', facecolor=fc)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=9.5)


def arrow(ax, x1, y1, x2, y2):
    ar = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=12, linewidth=1.2, color='#444444')
    ax.add_patch(ar)


def make_flowchart(flow):
    fig, ax = plt.subplots(figsize=(12, 8.5))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    draw_box(ax, 0.30, 0.88, 0.40, 0.09, f"SALS registry records\nN={flow['total']:,}", fc='#eaf4ff')
    draw_box(ax, 0.30, 0.74, 0.40, 0.09, f"Exclude: SALS code not 1/2\n(n={flow['excl_sals_code']:,})")
    draw_box(ax, 0.30, 0.60, 0.40, 0.09, f"Eligible SALS-vs-NoSALS cohort\nN={flow['eligible']:,}", fc='#e8f7ee')

    draw_box(ax, 0.03, 0.38, 0.30, 0.12,
             f"goodcpc analysis set\nN={flow['goodcpc_known']:,}\n"
             f"SALS={flow['goodcpc_sals']:,}, No-SALS={flow['goodcpc_nosals']:,}")
    draw_box(ax, 0.35, 0.38, 0.30, 0.12,
             f"survadm analysis set\nN={flow['survadm_known']:,}\n"
             f"SALS={flow['survadm_sals']:,}, No-SALS={flow['survadm_nosals']:,}")
    draw_box(ax, 0.67, 0.38, 0.30, 0.12,
             f"surdc analysis set\nN={flow['surdc_known']:,}\n"
             f"SALS={flow['surdc_sals']:,}, No-SALS={flow['surdc_nosals']:,}")

    draw_box(ax, 0.03, 0.16, 0.30, 0.12,
             f"Strict PSM 1:1 (goodcpc)\nExact: shockable+witnessed+REGION\nMatched pairs={flow['pairs_goodcpc']:,}")
    draw_box(ax, 0.35, 0.16, 0.30, 0.12,
             f"Strict PSM 1:1 (survadm)\nExact: shockable+witnessed+REGION\nMatched pairs={flow['pairs_survadm']:,}")
    draw_box(ax, 0.67, 0.16, 0.30, 0.12,
             f"Strict PSM 1:1 (surdc)\nExact: shockable+witnessed+REGION\nMatched pairs={flow['pairs_surdc']:,}")

    arrow(ax, 0.50, 0.88, 0.50, 0.83)
    arrow(ax, 0.50, 0.74, 0.50, 0.69)
    arrow(ax, 0.50, 0.60, 0.18, 0.50)
    arrow(ax, 0.50, 0.60, 0.50, 0.50)
    arrow(ax, 0.50, 0.60, 0.82, 0.50)
    arrow(ax, 0.18, 0.38, 0.18, 0.28)
    arrow(ax, 0.50, 0.38, 0.50, 0.28)
    arrow(ax, 0.82, 0.38, 0.82, 0.28)

    ax.set_title('Figure 1. Enrollment and analysis flowchart', fontsize=13, fontweight='bold', pad=10)
    fig.tight_layout()
    fig.savefig(OUT / 'figure1_sals_vs_nosals_flowchart.png', dpi=220)
    plt.close(fig)


def make_forest(ext, psm, psm_adj):
    outcomes = ['goodcpc', 'survadm', 'surdc']
    rows = []
    for out in outcomes:
        r = ext[ext['outcome_name'] == out].iloc[0]
        rows.append({'outcome': out, 'method': 'Extended multivariable', 'or': r['or_sals_vs_nosals'], 'lcl': r['lcl95'], 'ucl': r['ucl95']})
        r = psm[psm['outcome_name'] == out].iloc[0]
        rows.append({'outcome': out, 'method': 'Strict PSM pair-level', 'or': r['or_matched'], 'lcl': r['lcl95'], 'ucl': r['ucl95']})
        r = psm_adj[psm_adj['outcome_name'] == out].iloc[0]
        rows.append({'outcome': out, 'method': 'Strict PSM re-adjusted', 'or': r['or_matched_adjusted'], 'lcl': r['lcl95'], 'ucl': r['ucl95']})
    d = pd.DataFrame(rows)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.5), sharex=True)
    cmap = {'Extended multivariable': '#1f77b4', 'Strict PSM pair-level': '#2ca02c', 'Strict PSM re-adjusted': '#d62728'}
    title_map = {'goodcpc': 'Good CPC', 'survadm': 'Survival to admission', 'surdc': 'Survival to discharge'}

    for ax, out in zip(axes, outcomes):
        s = d[d['outcome'] == out].reset_index(drop=True)
        y = np.arange(len(s))[::-1]
        for i, row in s.iterrows():
            yy = y[i]
            ax.plot([row['lcl'], row['ucl']], [yy, yy], color=cmap[row['method']], linewidth=2)
            ax.scatter([row['or']], [yy], color=cmap[row['method']], s=48)
        ax.axvline(1.0, linestyle='--', color='gray', linewidth=1)
        ax.set_yticks(y)
        ax.set_yticklabels(s['method'])
        ax.set_xscale('log')
        ax.set_xlim(0.7, 2.1)
        ax.set_title(title_map[out])
        ax.grid(axis='x', alpha=0.25)
        ax.set_xlabel('OR (SALS vs No-SALS)')

    fig.suptitle('Figure 2. Core effect estimates across outcomes', fontsize=13, fontweight='bold')
    fig.tight_layout()
    fig.savefig(OUT / 'figure2_sals_vs_nosals_forest.png', dpi=220)
    plt.close(fig)


def make_loveplot(smd):
    # Collapse duplicated outcome rows to one row per variable using mean absolute SMDs
    d = smd.groupby('variable', as_index=False).agg(
        smd_before=('smd_before', 'mean'),
        smd_after=('smd_after', 'mean'),
    )
    d['abs_before'] = d['smd_before'].abs()
    d['abs_after'] = d['smd_after'].abs()
    d['reduction'] = d['abs_before'] - d['abs_after']

    # show variables with the largest improvement
    d = d.sort_values('reduction', ascending=False).head(12).sort_values('reduction', ascending=True)
    y = np.arange(len(d))

    fig, ax = plt.subplots(figsize=(9.5, 6.8))
    for i, row in d.reset_index(drop=True).iterrows():
        ax.plot([row['abs_after'], row['abs_before']], [i, i], color='#7f8c8d', linewidth=1.8, alpha=0.8)
    ax.scatter(d['abs_before'], y, color='#d62728', label='Before matching', s=50, zorder=3)
    ax.scatter(d['abs_after'], y, color='#2ca02c', label='After matching', s=50, zorder=3)
    ax.axvline(0.1, linestyle='--', color='gray', linewidth=1)
    ax.set_yticks(y)
    ax.set_yticklabels(d['variable'])
    ax.set_xlabel('Absolute standardized mean difference (|SMD|)')
    ax.set_title('Figure 3. Variables with largest balance improvement after strict matching')
    ax.grid(axis='x', alpha=0.2)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / 'figure3_sals_vs_nosals_loveplot.png', dpi=220)
    plt.close(fig)


def main():
    ext = pd.read_csv(OUT / 'sals_vs_nosals_extended_model_results.csv')
    psm = pd.read_csv(OUT / 'sals_vs_nosals_psm_strict_1to1_results.csv')
    psm_adj = pd.read_csv(OUT / 'sals_vs_nosals_psm_strict_1to1_adjusted_results.csv')
    smd = pd.read_csv(OUT / 'sals_vs_nosals_psm_strict_1to1_smd.csv')

    raw = pd.read_csv('SALS2022_ver1.0.recovered.csv', low_memory=False)
    total = len(raw)
    excl_sals_code = int((~raw['SALS'].isin([1, 2])).sum())
    elig = int((raw['SALS'].isin([1, 2])).sum())

    g = raw[(raw['SALS'].isin([1, 2])) & (raw['goodcpc'].isin([1, 2]))]
    a = raw[(raw['SALS'].isin([1, 2])) & (raw['survadm'].isin([1, 2]))]
    d = raw[(raw['SALS'].isin([1, 2])) & (raw['surdc'].isin([1, 2]))]

    flow = {
        'total': total,
        'excl_sals_code': excl_sals_code,
        'eligible': elig,
        'goodcpc_known': len(g),
        'goodcpc_sals': int((g['SALS'] == 1).sum()),
        'goodcpc_nosals': int((g['SALS'] == 2).sum()),
        'survadm_known': len(a),
        'survadm_sals': int((a['SALS'] == 1).sum()),
        'survadm_nosals': int((a['SALS'] == 2).sum()),
        'surdc_known': len(d),
        'surdc_sals': int((d['SALS'] == 1).sum()),
        'surdc_nosals': int((d['SALS'] == 2).sum()),
        'pairs_goodcpc': int(psm[psm['outcome_name'] == 'goodcpc']['n_pairs'].iloc[0]),
        'pairs_survadm': int(psm[psm['outcome_name'] == 'survadm']['n_pairs'].iloc[0]),
        'pairs_surdc': int(psm[psm['outcome_name'] == 'surdc']['n_pairs'].iloc[0]),
    }

    t1 = pd.DataFrame([flow])
    t1.to_csv(OUT / 'table1_flow_counts.csv', index=False)

    t2 = ext.copy()
    t2['analysis'] = 'Extended multivariable'
    t2 = t2[['analysis', 'outcome_name', 'n_model', 'or_sals_vs_nosals', 'lcl95', 'ucl95', 'p_value']].rename(columns={'or_sals_vs_nosals': 'OR'})

    t3a = psm[['outcome_name', 'n_pairs', 'or_matched', 'lcl95', 'ucl95', 'p_mcnemar']].copy()
    t3a['analysis'] = 'Strict PSM pair-level'
    t3a = t3a.rename(columns={'or_matched': 'OR', 'p_mcnemar': 'p_value'})

    t3b = psm_adj[['outcome_name', 'n_pairs', 'n_model', 'or_matched_adjusted', 'lcl95', 'ucl95', 'p_value']].copy()
    t3b['analysis'] = 'Strict PSM re-adjusted'
    t3b = t3b.rename(columns={'or_matched_adjusted': 'OR'})

    t2b = pd.concat([
        t2[['analysis', 'outcome_name', 'n_model', 'OR', 'lcl95', 'ucl95', 'p_value']],
        t3a.assign(n_model=t3a['n_pairs'] * 2)[['analysis', 'outcome_name', 'n_model', 'OR', 'lcl95', 'ucl95', 'p_value']],
        t3b[['analysis', 'outcome_name', 'n_model', 'OR', 'lcl95', 'ucl95', 'p_value']],
    ], ignore_index=True)
    t2b.to_csv(OUT / 'table2_effect_estimates.csv', index=False)

    # Table 3: one row per variable (no outcome-wise repetition)
    smd_uni = smd.groupby('variable', as_index=False).agg(
        smd_before=('smd_before', 'mean'),
        smd_after=('smd_after', 'mean'),
    )
    smd_uni['abs_before'] = smd_uni['smd_before'].abs()
    smd_uni['abs_after'] = smd_uni['smd_after'].abs()
    smd_uni['reduction'] = smd_uni['abs_before'] - smd_uni['abs_after']
    smd_uni = smd_uni.sort_values('reduction', ascending=False)
    smd_uni.to_csv(OUT / 'table3_balance_smd.csv', index=False)

    make_flowchart(flow)
    make_forest(ext, psm, psm_adj)
    make_loveplot(smd)

    eg = ext[ext['outcome_name'] == 'goodcpc'].iloc[0]
    ea = ext[ext['outcome_name'] == 'survadm'].iloc[0]
    ed = ext[ext['outcome_name'] == 'surdc'].iloc[0]
    pg = psm[psm['outcome_name'] == 'goodcpc'].iloc[0]
    pa = psm[psm['outcome_name'] == 'survadm'].iloc[0]
    pdc = psm[psm['outcome_name'] == 'surdc'].iloc[0]
    ag = psm_adj[psm_adj['outcome_name'] == 'goodcpc'].iloc[0]
    aa = psm_adj[psm_adj['outcome_name'] == 'survadm'].iloc[0]
    ad = psm_adj[psm_adj['outcome_name'] == 'surdc'].iloc[0]

    with open(OUT / 'manuscript_methods_results_sals_vs_nosals.md', 'w', encoding='utf-8') as w:
        w.write('# Methods and Results: SALS vs No-SALS\n\n')
        w.write('## Methods\n')
        w.write('본 연구는 SALS registry(`SALS2022_ver1.0.recovered.csv`) 기반 후향적 관찰연구이다. '
                '노출군은 SALS 시행군(`SALS=1`), 대조군은 SALS 비시행군(`SALS=2`)으로 정의하였다. '
                '평가 결과는 생존입원(`survadm`), 생존퇴원(`surdc`), 좋은 신경학적 예후(`goodcpc`)로 정의했고, 각 결과는 코드 1(사건)과 2(비사건)만 포함했다.\n\n')
        w.write('주 분석은 확장 다변량 로지스틱 회귀로 수행했다. 보정 공변량은 연령, 성별, 발생장소, 목격 여부, 목격자 CPR, shockable rhythm, '
                '연도, 지역, 과거력(고혈압/당뇨/뇌졸중/폐질환/심질환/간질환/암/신부전), 시간변수(RTI/STI/TTI)였다. '
                '민감도 분석으로 strict PSM 1:1(무복원, caliper=0.1*SD(logit PS), exact matching on shockable/witnessed/REGION)을 적용했고, '
                'pair-level OR(McNemar)와 matched cohort 재보정 OR를 산출했다.\n\n')

        w.write('## Results\n')
        w.write(f"전체 {flow['total']:,}건 중 SALS 코드가 1/2인 환자 {flow['eligible']:,}건이 비교 코호트에 포함되었다. "
                f"goodcpc 분석 가능 {flow['goodcpc_known']:,}건(SALS {flow['goodcpc_sals']:,}, No-SALS {flow['goodcpc_nosals']:,}), "
                f"survadm 분석 가능 {flow['survadm_known']:,}건(SALS {flow['survadm_sals']:,}, No-SALS {flow['survadm_nosals']:,}), "
                f"surdc 분석 가능 {flow['surdc_known']:,}건(SALS {flow['surdc_sals']:,}, No-SALS {flow['surdc_nosals']:,})이었다.\n\n")

        w.write('확장 다변량 모델에서 SALS군은 세 outcome 모두에서 유의하게 높은 odds를 보였다: '
                f"goodcpc OR {eg['or_sals_vs_nosals']:.3f} (95% CI {eg['lcl95']:.3f}-{eg['ucl95']:.3f}, p={pfmt(eg['p_value'])}), "
                f"survadm OR {ea['or_sals_vs_nosals']:.3f} (95% CI {ea['lcl95']:.3f}-{ea['ucl95']:.3f}, p={pfmt(ea['p_value'])}), "
                f"surdc OR {ed['or_sals_vs_nosals']:.3f} (95% CI {ed['lcl95']:.3f}-{ed['ucl95']:.3f}, p={pfmt(ed['p_value'])}).\n\n")

        w.write('Strict PSM 1:1 후 pair-level OR는 '
                f"goodcpc {pg['or_matched']:.3f} (95% CI {pg['lcl95']:.3f}-{pg['ucl95']:.3f}, p={pfmt(pg['p_mcnemar'])}), "
                f"survadm {pa['or_matched']:.3f} (95% CI {pa['lcl95']:.3f}-{pa['ucl95']:.3f}, p={pfmt(pa['p_mcnemar'])}), "
                f"surdc {pdc['or_matched']:.3f} (95% CI {pdc['lcl95']:.3f}-{pdc['ucl95']:.3f}, p={pfmt(pdc['p_mcnemar'])})였다.\n\n")

        w.write('매칭 후 재보정 OR는 '
                f"goodcpc {ag['or_matched_adjusted']:.3f} (95% CI {ag['lcl95']:.3f}-{ag['ucl95']:.3f}, p={pfmt(ag['p_value'])}), "
                f"survadm {aa['or_matched_adjusted']:.3f} (95% CI {aa['lcl95']:.3f}-{aa['ucl95']:.3f}, p={pfmt(aa['p_value'])}), "
                f"surdc {ad['or_matched_adjusted']:.3f} (95% CI {ad['lcl95']:.3f}-{ad['ucl95']:.3f}, p={pfmt(ad['p_value'])})였다.\n\n")

        w.write('Figure 3에서 확장 공변량 중 매칭 전후 차이가 크게 줄어든 변수들을 중심으로 제시했으며, 대부분의 변수에서 |SMD|가 감소했다.\n\n')

        w.write('## Tables\n')
        w.write('- Table 1: `table1_flow_counts.csv`\n')
        w.write('- Table 2: `table2_effect_estimates.csv`\n')
        w.write('- Table 3: `table3_balance_smd.csv`\n\n')

        w.write('### Table 2 (embedded)\n\n')
        w.write(df_to_md(t2b))
        w.write('\n\n### Table 3 (embedded)\n\n')
        w.write(df_to_md(smd_uni))
        w.write('\n\n')

        w.write('## Figures\n')
        w.write('### Figure 1. Enrollment/Exclusion Flowchart\n')
        w.write('![Figure 1](figure1_sals_vs_nosals_flowchart.png)\n\n')
        w.write('### Figure 2. Core Effect Estimates\n')
        w.write('![Figure 2](figure2_sals_vs_nosals_forest.png)\n\n')
        w.write('### Figure 3. Largest Balance Improvements Before/After Matching\n')
        w.write('![Figure 3](figure3_sals_vs_nosals_loveplot.png)\n')

    print('done')


if __name__ == '__main__':
    main()
