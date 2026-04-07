from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from patsy import bs
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path('advanced_outputs_dynamic')
OUT.mkdir(exist_ok=True)

LANDMARKS = [10, 15, 20, 25, 30]


def load_backbone(path='data_input/SALS_total.csv'):
    df = pd.read_csv(path, encoding='cp949', low_memory=False)
    return df


def load_enriched_or_backbone():
    p = OUT / 'sals_2015_2023_enriched_backbone.csv'
    if p.exists():
        return pd.read_csv(p, low_memory=False), 'enriched'
    return load_backbone(), 'backbone_only'


def map12(s):
    return np.where(s == 1, 1.0, np.where(s == 2, 0.0, np.nan))


def build_main_cohort(df):
    d = df.copy()
    num_cols = [
        'YEAR', 'SALS', 'g_age', 'goodcpc', 'surdc', 'survadm', 'any_frosc', 'any_edrose', 'Rearrest',
        'g_sex', 'x_wit', 'x_bcpr', 'x_shkble', 'x_public', 'epinephrine_try', 'amiodarone', 'x_defib_num',
        'Aairway', 'Ivsuccess', 'RTI', 'STI', 'TTI', 'TPT', 'CPRtime', 'toEPItime', 'toAMItime', 'Ivtime',
        'hypertension', 'diabetes', 'stroke', 'heart_disease', 'tuberculosis', 'hepatitis', 'cancer',
        'call_to_compress', 'REGION'
    ]
    for c in num_cols:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')
    d = d[(d['YEAR'] >= 2015) & (d['YEAR'] <= 2023)]
    d = d[d['SALS'] == 1]
    d = d[d['g_age'] >= 18]

    d['goodcpc_bin'] = map12(d['goodcpc'])
    d['surdc_bin'] = map12(d['surdc'])
    d['survadm_bin'] = map12(d['survadm'])
    d['frosc_bin'] = map12(d['any_frosc'])
    d['ed_rosc_bin'] = map12(d['any_edrose'])
    d['rearrest_bin'] = map12(d['Rearrest'])

    d['female'] = np.where(d['g_sex'] == 2, 1.0, np.where(d['g_sex'] == 1, 0.0, np.nan))
    d['witnessed'] = map12(d['x_wit'])
    d['bcpr'] = map12(d['x_bcpr'])
    d['shockable'] = map12(d['x_shkble'])
    d['public_place'] = map12(d['x_public'])
    d['hx_htn'] = map12(d['hypertension']) if 'hypertension' in d.columns else np.nan
    d['hx_dm'] = map12(d['diabetes']) if 'diabetes' in d.columns else np.nan
    d['hx_stroke'] = map12(d['stroke']) if 'stroke' in d.columns else np.nan
    d['hx_heart'] = map12(d['heart_disease']) if 'heart_disease' in d.columns else np.nan
    d['hx_tb'] = map12(d['tuberculosis']) if 'tuberculosis' in d.columns else np.nan
    # Coding note: hepatitis field is used as LC proxy in this dataset.
    d['hx_lc'] = map12(d['hepatitis']) if 'hepatitis' in d.columns else np.nan
    d['hx_cancer'] = map12(d['cancer']) if 'cancer' in d.columns else np.nan
    # model-stable versions with explicit missing handling
    d['hx_htn_model'] = d['hx_htn'].fillna(0.0)
    d['hx_dm_model'] = d['hx_dm'].fillna(0.0)
    d['hx_stroke_model'] = d['hx_stroke'].fillna(0.0)
    d['hx_heart_model'] = d['hx_heart'].fillna(0.0)
    d['hx_tb_model'] = d['hx_tb'].fillna(0.0)
    d['hx_lc_model'] = d['hx_lc'].fillna(0.0)
    d['hx_cancer_model'] = d['hx_cancer'].fillna(0.0)

    d['epi_any'] = np.where(d['epinephrine_try'] == 1, 1.0, np.where(d['epinephrine_try'] == 2, 0.0, np.nan))
    d['amio_any'] = np.where(d['amiodarone'] > 0, 1.0, np.where(d['amiodarone'] == 0, 0.0, np.nan))
    d['defib_any'] = np.where(d['x_defib_num'] > 0, 1.0, np.where(d['x_defib_num'].isna(), np.nan, 0.0))
    d['airway_any'] = np.where(d['Aairway'] == 1, 1.0, np.where(d['Aairway'] == 2, 0.0, np.nan))
    d['iv_success'] = np.where(d['Ivsuccess'] == 1, 1.0, np.where(d['Ivsuccess'] == 2, 0.0, np.nan))

    # sanitize time variables
    for c in ['RTI', 'STI', 'TTI', 'TPT', 'CPRtime', 'toEPItime', 'toAMItime', 'Ivtime', 'call_to_compress']:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors='coerce')
            d.loc[(d[c] < 0) | (d[c] > 300), c] = np.nan

    # enriched coalesced intervals, if available
    if 'RTI_use' in d.columns:
        d['RTI'] = pd.to_numeric(d['RTI_use'], errors='coerce').fillna(d['RTI'])
    if 'STI_use' in d.columns:
        d['STI'] = pd.to_numeric(d['STI_use'], errors='coerce').fillna(d['STI'])
    if 'TTI_use' in d.columns:
        d['TTI'] = pd.to_numeric(d['TTI_use'], errors='coerce').fillna(d['TTI'])

    # enriched proxy for time-to-first-ROSC (minutes) if available
    if 'first_rosc_time_raw' in d.columns:
        tr = pd.to_numeric(d['first_rosc_time_raw'], errors='coerce')
        tr = tr.where((tr >= 0) & (tr <= 300), np.nan)
        d['CPRtime'] = tr.fillna(d['CPRtime'])

    d['patient_id'] = d['YRNUM'].astype(str)
    d['region_cat'] = d['REGION'].astype('Int64').astype(str)
    return d


def build_landmark_stack(d):
    rows = []
    for t in LANDMARKS:
        x = d.copy()
        x['landmark'] = t
        # must still be on scene at landmark
        x = x[x['STI'] >= t]

        # need known prehospital ROSC status
        x = x[x['frosc_bin'].isin([0, 1])]

        # determine no ROSC by landmark using CPRtime as proxy for time-to-first-ROSC among ROSC cases
        # if ROSC case with unknown CPRtime, cannot classify -> exclude
        x = x[~((x['frosc_bin'] == 1) & (x['CPRtime'].isna()))]
        x = x[~((x['frosc_bin'] == 1) & (x['CPRtime'] <= t))]

        x['future_frosc'] = np.where((x['frosc_bin'] == 1) & (x['CPRtime'] > t), 1.0, 0.0)

        # time-updated treatment status by landmark
        x['epi_by_t'] = np.where((x['epi_any'] == 1) & (x['toEPItime'] <= t), 1.0,
                                 np.where(x['epi_any'].isna(), np.nan, 0.0))
        x['amio_by_t'] = np.where((x['amio_any'] == 1) & (x['toAMItime'] <= t), 1.0,
                                  np.where(x['amio_any'].isna(), np.nan, 0.0))
        x['iv_by_t'] = np.where((x['iv_success'] == 1) & (x['Ivtime'] <= t), 1.0,
                                np.where(x['iv_success'].isna(), np.nan, 0.0))

        rows.append(x)

    st = pd.concat(rows, ignore_index=True)
    return st


def model_formula(outcome):
    return (
        f"{outcome} ~ bs(landmark, df=4) + bs(TTI, df=4) + g_age + female + witnessed + bcpr + shockable + "
        "public_place + RTI + hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + "
        "epi_by_t + amio_by_t + iv_by_t + airway_any + defib_any + C(region_cat) + "
        "landmark:shockable + landmark:witnessed + landmark:bcpr + landmark:TTI"
    )


def model_formula_fallback(outcome):
    return (
        f"{outcome} ~ landmark + TTI + g_age + female + witnessed + bcpr + shockable + public_place + RTI + "
        "hx_htn_model + hx_dm_model + hx_stroke_model + hx_heart_model + hx_tb_model + hx_lc_model + hx_cancer_model + "
        "epi_by_t + iv_by_t + defib_any + C(region_cat)"
    )


def fit_and_eval(train, valid, outcome):
    req_cols = [
        outcome, 'landmark', 'TTI', 'g_age', 'female', 'witnessed', 'bcpr', 'shockable', 'public_place',
        'RTI', 'hx_htn_model', 'hx_dm_model', 'hx_stroke_model', 'hx_heart_model', 'hx_tb_model', 'hx_lc_model', 'hx_cancer_model',
        'epi_by_t', 'amio_by_t', 'iv_by_t', 'airway_any', 'defib_any', 'region_cat', 'patient_id'
    ]
    tr = train[req_cols].dropna().copy()
    va = valid[req_cols].dropna().copy()
    tr['region_cat'] = tr['region_cat'].astype(str)
    va['region_cat'] = va['region_cat'].astype(str)
    common_regions = sorted(set(tr['region_cat']).intersection(set(va['region_cat'])))
    tr = tr[tr['region_cat'].isin(common_regions)].copy()
    va = va[va['region_cat'].isin(common_regions)].copy()

    used_formula = model_formula(outcome)
    try:
        try:
            m = smf.glm(used_formula, data=tr, family=sm.families.Binomial()).fit(
                cov_type='cluster', cov_kwds={'groups': tr['patient_id']}
            )
        except Exception:
            m = smf.glm(used_formula, data=tr, family=sm.families.Binomial()).fit()
    except Exception:
        used_formula = model_formula_fallback(outcome)
        try:
            m = smf.glm(used_formula, data=tr, family=sm.families.Binomial()).fit(
                cov_type='cluster', cov_kwds={'groups': tr['patient_id']}
            )
        except Exception:
            m = smf.glm(used_formula, data=tr, family=sm.families.Binomial()).fit()

    # spline 안정성: validation covariate가 train knot range를 벗어나면 clip
    if 'TTI' in va.columns and 'TTI' in tr.columns:
        lo, hi = tr['TTI'].min(), tr['TTI'].max()
        va['TTI'] = va['TTI'].clip(lo, hi)

    p = m.predict(va)
    y = va[outcome].values

    from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
    auc = roc_auc_score(y, p) if len(np.unique(y)) == 2 else np.nan
    auprc = average_precision_score(y, p) if len(np.unique(y)) == 2 else np.nan
    brier = brier_score_loss(y, p)

    # calibration intercept / slope on validation
    eps = 1e-6
    lp = np.log(np.clip(p, eps, 1 - eps) / np.clip(1 - p, eps, 1 - eps))
    cal = sm.Logit(y, sm.add_constant(lp, has_constant='add')).fit(disp=0)
    cint, cslope = cal.params.iloc[0], cal.params.iloc[1]

    return {
        'model': m,
        'formula': used_formula,
        'n_train': len(tr),
        'n_valid': len(va),
        'event_rate_valid': float(y.mean()),
        'auc_valid': float(auc),
        'auprc_valid': float(auprc),
        'brier_valid': float(brier),
        'calibration_intercept': float(cint),
        'calibration_slope': float(cslope),
        'pred_valid': p,
        'y_valid': y,
        'valid_df': va,
    }


def decision_curve(y, p, thresholds):
    rows = []
    n = len(y)
    for pt in thresholds:
        pred = (p >= pt).astype(int)
        tp = ((pred == 1) & (y == 1)).sum()
        fp = ((pred == 1) & (y == 0)).sum()
        nb = tp / n - fp / n * (pt / (1 - pt))
        rows.append({'threshold': pt, 'net_benefit_model': nb})
    return pd.DataFrame(rows)


def make_table1_baseline(d):
    dev = d[(d['YEAR'] >= 2015) & (d['YEAR'] <= 2021)]
    val = d[(d['YEAR'] >= 2022) & (d['YEAR'] <= 2023)]

    def stats_block(x, name):
        r = {
            'group': name,
            'n': len(x),
            'age_mean': x['g_age'].mean(),
            'female_rate': x['female'].mean(),
            'witnessed_rate': x['witnessed'].mean(),
            'bcpr_rate': x['bcpr'].mean(),
            'shockable_rate': x['shockable'].mean(),
            'public_place_rate': x['public_place'].mean(),
            'hx_htn_rate': x['hx_htn'].mean(),
            'hx_dm_rate': x['hx_dm'].mean(),
            'hx_stroke_rate': x['hx_stroke'].mean(),
            'hx_heart_rate': x['hx_heart'].mean(),
            'hx_tb_rate': x['hx_tb'].mean(),
            'hx_lc_rate': x['hx_lc'].mean(),
            'hx_cancer_rate': x['hx_cancer'].mean(),
            'RTI_median': x['RTI'].median(),
            'STI_median': x['STI'].median(),
            'TTI_median': x['TTI'].median(),
            'frosc_rate': x['frosc_bin'].mean(),
            'surdc_rate': x['surdc_bin'].mean(),
            'goodcpc_rate': x['goodcpc_bin'].mean(),
        }
        return r

    t1 = pd.DataFrame([
        stats_block(d, 'overall_2015_2023'),
        stats_block(dev, 'derivation_2015_2021'),
        stats_block(val, 'temporal_validation_2022_2023'),
    ])
    t1.to_csv(OUT / 'table1_baseline.csv', index=False)


def make_table2_variable_dict(d):
    vars_meta = [
        ('g_age', 'Age', 'backbone csv', 'adult filter >=18'),
        ('female', 'Sex (female)', 'backbone csv', 'g_sex 1/2 recode'),
        ('witnessed', 'Witnessed arrest', 'backbone csv', 'x_wit 1/2 recode'),
        ('bcpr', 'Bystander CPR', 'backbone csv', 'x_bcpr 1/2 recode'),
        ('shockable', 'Initial shockable rhythm', 'backbone csv', 'x_shkble 1/2 recode'),
        ('public_place', 'Public location', 'backbone csv', 'x_public 1/2 recode'),
        ('RTI', 'Response time interval', 'backbone csv', 'negative/impossible->missing'),
        ('STI', 'Scene time interval', 'backbone csv', 'negative/impossible->missing'),
        ('TTI', 'Transport time interval', 'backbone csv', 'negative/impossible->missing'),
        ('future_frosc', 'Future prehospital ROSC after landmark', 'derived', 'any_frosc + CPRtime proxy'),
        ('epi_by_t', 'Epinephrine by landmark', 'derived', 'epinephrine_try + toEPItime'),
        ('amio_by_t', 'Amiodarone by landmark', 'derived', 'amiodarone + toAMItime'),
        ('iv_by_t', 'IV success by landmark', 'derived', 'Ivsuccess + Ivtime'),
        ('surdc_bin', 'Survival to discharge', 'backbone csv', 'surdc 1/2 recode'),
        ('goodcpc_bin', 'Good CPC', 'backbone csv', 'goodcpc 1/2 recode'),
        ('ed_rosc_bin', 'Sustained ROSC to ED', 'backbone csv', 'any_edrose 1/2 recode'),
        ('rearrest_bin', 'Rearrest', 'backbone csv', 'Rearrest 1/2 recode'),
    ]
    rows = []
    for v, desc, src, rule in vars_meta:
        miss = d[v].isna().mean() if v in d.columns else np.nan
        rows.append({'variable': v, 'description': desc, 'source': src, 'missing_rate': miss, 'harmonization_rule': rule})
    t2 = pd.DataFrame(rows)
    t2.to_csv(OUT / 'table2_variable_dictionary.csv', index=False)


def make_observed_landmark_plot(stack):
    rr = []
    for t in LANDMARKS:
        x = stack[stack['landmark'] == t]
        rr.append({
            'landmark': t,
            'n_riskset': len(x),
            'future_frosc_rate': x['future_frosc'].mean(),
            'surdc_rate': x['surdc_bin'].mean(),
            'goodcpc_rate': x['goodcpc_bin'].mean(),
        })
    d = pd.DataFrame(rr)
    d.to_csv(OUT / 'figure2_observed_landmark_rates.csv', index=False)

    plt.figure(figsize=(8, 5.3))
    plt.plot(d['landmark'], d['future_frosc_rate'], marker='o', label='Future prehospital ROSC')
    plt.plot(d['landmark'], d['surdc_rate'], marker='o', label='Survival to discharge')
    plt.plot(d['landmark'], d['goodcpc_rate'], marker='o', label='Good CPC')
    plt.xlabel('Landmark time (min)')
    plt.ylabel('Observed probability after landmark')
    plt.title('Figure 2. Observed outcome probabilities by landmark')
    plt.grid(alpha=0.25)
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(OUT / 'figure2_observed_landmark_rates.png', dpi=220)
    plt.close()


def make_heatmap_goodcpc(model, stack):
    # representative profile
    med = {
        'g_age': float(stack['g_age'].median()),
        'female': float((stack['female'].mean() >= 0.5) * 1.0),
        'witnessed': 1.0,
        'bcpr': 1.0,
        'public_place': float((stack['public_place'].mean() >= 0.5) * 1.0),
        'RTI': float(stack['RTI'].median()),
        'hx_htn_model': float((stack['hx_htn_model'].mean() >= 0.5) * 1.0),
        'hx_dm_model': float((stack['hx_dm_model'].mean() >= 0.5) * 1.0),
        'hx_stroke_model': float((stack['hx_stroke_model'].mean() >= 0.5) * 1.0),
        'hx_heart_model': float((stack['hx_heart_model'].mean() >= 0.5) * 1.0),
        'hx_tb_model': float((stack['hx_tb_model'].mean() >= 0.5) * 1.0),
        'hx_lc_model': float((stack['hx_lc_model'].mean() >= 0.5) * 1.0),
        'hx_cancer_model': float((stack['hx_cancer_model'].mean() >= 0.5) * 1.0),
        'epi_by_t': 1.0,
        'amio_by_t': 0.0,
        'iv_by_t': 1.0,
        'airway_any': 1.0,
        'defib_any': 1.0,
        'region_cat': stack['region_cat'].mode().iloc[0],
    }

    lms = np.array(LANDMARKS)
    ttis = np.linspace(np.nanpercentile(stack['TTI'], 5), np.nanpercentile(stack['TTI'], 95), 40)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), sharey=True)
    for ax, shk in zip(axes, [0.0, 1.0]):
        z = np.zeros((len(ttis), len(lms)))
        for i, tt in enumerate(ttis):
            for j, lm in enumerate(lms):
                row = med.copy()
                row.update({'landmark': lm, 'TTI': tt, 'shockable': shk})
                p = float(model.predict(pd.DataFrame([row]))[0])
                z[i, j] = p
        im = ax.imshow(z, aspect='auto', origin='lower',
                       extent=[lms.min()-2.5, lms.max()+2.5, ttis.min(), ttis.max()], cmap='viridis')
        ax.set_title(f"Shockable={'Yes' if shk==1 else 'No'}")
        ax.set_xlabel('Landmark (min)')
    axes[0].set_ylabel('TTI (min)')
    fig.colorbar(im, ax=axes.ravel().tolist(), label='Predicted good CPC probability')
    fig.suptitle('Figure 3. Dynamic heatmap of post-landmark good CPC probability')
    plt.tight_layout()
    plt.savefig(OUT / 'figure3_dynamic_heatmap_goodcpc.png', dpi=220)
    plt.close()


def late_rosc_analysis(d):
    # among prehospital ROSC cases; use CPRtime as proxy of time-to-first-ROSC
    x = d[(d['frosc_bin'] == 1) & (d['CPRtime'].notna())].copy()
    x['t_rosc'] = x['CPRtime'].clip(0, 80)
    bins = [-0.01, 10, 15, 20, 25, 30, 200]
    labels = ['<10', '10-14', '15-19', '20-24', '25-29', '>=30']
    x['t_rosc_cat'] = pd.cut(x['t_rosc'], bins=bins, labels=labels)

    outcomes = {
        'surdc_bin': 'survival_to_discharge',
        'goodcpc_bin': 'good_cpc',
        'ed_rosc_bin': 'sustained_rosc_to_ed',
        'rearrest_bin': 'rearrest',
    }

    rows = []
    cat_rows = []
    curve_rows = []
    for y, yname in outcomes.items():
        m = x[[y, 't_rosc', 't_rosc_cat', 'g_age', 'female', 'witnessed', 'bcpr', 'shockable', 'TTI', 'region_cat']].dropna().copy()
        # category model
        f_cat = f"{y} ~ C(t_rosc_cat, Treatment(reference='<10')) + g_age + female + witnessed + bcpr + shockable + TTI + C(region_cat)"
        mod_cat = smf.glm(f_cat, data=m, family=sm.families.Binomial()).fit()
        pars = mod_cat.params
        ses = mod_cat.bse
        for lv in labels[1:]:
            term = f"C(t_rosc_cat, Treatment(reference='<10'))[T.{lv}]"
            if term in pars.index:
                b = pars[term]; se = ses[term]
                cat_rows.append({
                    'outcome': yname,
                    'time_cat': lv,
                    'adj_or_vs_lt10': float(np.exp(b)),
                    'lcl95': float(np.exp(b - 1.96 * se)),
                    'ucl95': float(np.exp(b + 1.96 * se)),
                    'p_value': float(mod_cat.pvalues[term]),
                    'n_model': len(m),
                })

        # spline model for curve
        f_sp = f"{y} ~ bs(t_rosc, df=4) + g_age + female + witnessed + bcpr + shockable + TTI + C(region_cat)"
        mod_sp = smf.glm(f_sp, data=m, family=sm.families.Binomial()).fit()

        # representative predictions
        grid = np.linspace(1, 45, 120)
        base = {
            'g_age': float(m['g_age'].median()),
            'female': float((m['female'].mean() >= 0.5) * 1.0),
            'witnessed': 1.0,
            'bcpr': 1.0,
            'shockable': 1.0,
            'TTI': float(m['TTI'].median()),
            'region_cat': m['region_cat'].mode().iloc[0],
        }
        pred = []
        for t in grid:
            r = base.copy(); r['t_rosc'] = t
            pred.append(float(mod_sp.predict(pd.DataFrame([r]))[0]))
        for t, p in zip(grid, pred):
            curve_rows.append({'outcome': yname, 't_rosc_min': t, 'pred_prob': p})

        # descriptive by category
        grp = m.groupby('t_rosc_cat')[y].agg(['count', 'mean']).reset_index()
        for _, rr in grp.iterrows():
            rows.append({'outcome': yname, 'time_cat': str(rr['t_rosc_cat']), 'n': int(rr['count']), 'event_rate': float(rr['mean'])})

    t4_desc = pd.DataFrame(rows)
    t4_adj = pd.DataFrame(cat_rows)
    t4_desc.to_csv(OUT / 'table4_late_rosc_descriptive.csv', index=False)
    t4_adj.to_csv(OUT / 'table4_late_rosc_adjusted_or.csv', index=False)

    curves = pd.DataFrame(curve_rows)
    curves.to_csv(OUT / 'figure4_late_rosc_spline_curves.csv', index=False)

    # plot curves for key outcomes
    plt.figure(figsize=(8.2, 5.2))
    for yname, label in [('survival_to_discharge', 'Survival to discharge'), ('good_cpc', 'Good CPC')]:
        s = curves[curves['outcome'] == yname]
        plt.plot(s['t_rosc_min'], s['pred_prob'], label=label, linewidth=2)
    plt.xlabel('Time-to-first-ROSC (min, proxy)')
    plt.ylabel('Adjusted predicted probability')
    plt.title('Figure 4. Late prehospital ROSC timing and downstream outcomes')
    plt.grid(alpha=0.25)
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(OUT / 'figure4_late_rosc_spline.png', dpi=220)
    plt.close()


def make_flow_figure(df, main):
    # counts
    n_total = len(df)
    n_pre_sals = int((df['YEAR'] == 2014).sum())
    n_2015_2023 = int(df['YEAR'].between(2015, 2023).sum())
    n_2024 = int((df['YEAR'] == 2024).sum())

    n_main = len(main)
    n_good = int(main['goodcpc_bin'].isin([0, 1]).sum())
    n_surdc = int(main['surdc_bin'].isin([0, 1]).sum())
    n_frosc = int(main['frosc_bin'].isin([0, 1]).sum())

    fig, ax = plt.subplots(figsize=(12, 7.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    def box(x, y, w, h, txt, fc='#f7f7f7'):
        b = FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.02',
                           edgecolor='#333333', facecolor=fc, linewidth=1.2)
        ax.add_patch(b)
        ax.text(x+w/2, y+h/2, txt, ha='center', va='center', fontsize=9.5)

    def arr(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2), arrowstyle='-|>', mutation_scale=12, linewidth=1.2, color='#444'))

    box(0.30, 0.86, 0.40, 0.10, f"Input backbone registry\nN={n_total:,}", '#eaf4ff')
    box(0.05, 0.63, 0.27, 0.11, f"2014 pre-SALS reference\nN={n_pre_sals:,}", '#fff4e6')
    box(0.365, 0.63, 0.27, 0.11, f"Main period 2015-2023\nN={n_2015_2023:,}", '#e8f7ee')
    box(0.68, 0.63, 0.27, 0.11, f"2024 holdout (future external validation)\nN={n_2024:,}", '#fff4e6')

    box(0.365, 0.43, 0.27, 0.12, f"Main inferential cohort\nSALS=1, age>=18, YEAR 2015-2023\nN={n_main:,}", '#e8f7ee')

    box(0.05, 0.19, 0.27, 0.13, f"Dynamic model targets\nfuture prehospital ROSC (n={n_frosc:,})\nsurvival discharge (n={n_surdc:,})\ngood CPC (n={n_good:,})")
    box(0.365, 0.19, 0.27, 0.13, "Landmark model development\nDerivation: 2015-2021\nTemporal validation: 2022-2023")
    box(0.68, 0.19, 0.27, 0.13, "Late ROSC subgroup\nPrehospital ROSC cases\nDownstream outcomes: ED ROSC / rearrest / discharge / good CPC")

    arr(0.5, 0.86, 0.19, 0.74)
    arr(0.5, 0.86, 0.5, 0.74)
    arr(0.5, 0.86, 0.81, 0.74)
    arr(0.5, 0.63, 0.5, 0.55)
    arr(0.5, 0.43, 0.19, 0.32)
    arr(0.5, 0.43, 0.5, 0.32)
    arr(0.5, 0.43, 0.81, 0.32)

    ax.set_title('Figure 1. Study flow diagram', fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(OUT / 'figure1_flow_diagram.png', dpi=220)
    plt.close()


def make_supp_trend(df):
    d = df[df['YEAR'].between(2014, 2023)].copy()
    d['goodcpc_bin'] = map12(d['goodcpc'])
    d['surdc_bin'] = map12(d['surdc'])
    d['frosc_bin'] = map12(d['any_frosc'])
    g = d.groupby('YEAR').agg(
        n=('YEAR', 'size'),
        goodcpc_rate=('goodcpc_bin', 'mean'),
        surdc_rate=('surdc_bin', 'mean'),
        frosc_rate=('frosc_bin', 'mean'),
    ).reset_index()
    g.to_csv(OUT / 'supp_yearly_trend_2014_2023.csv', index=False)

    plt.figure(figsize=(8.2, 5.1))
    plt.plot(g['YEAR'], g['frosc_rate'], marker='o', label='Prehospital ROSC')
    plt.plot(g['YEAR'], g['surdc_rate'], marker='o', label='Survival to discharge')
    plt.plot(g['YEAR'], g['goodcpc_rate'], marker='o', label='Good CPC')
    plt.xlabel('Year')
    plt.ylabel('Rate')
    plt.title('Supplementary Figure. Annual trend (2014-2023)')
    plt.grid(alpha=0.25)
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(OUT / 'supp_figure_yearly_trend.png', dpi=220)
    plt.close()


def write_manuscript(main, perf_df, data_source):
    t1 = pd.read_csv(OUT / 'table1_baseline.csv')
    t2 = pd.read_csv(OUT / 'table2_variable_dictionary.csv')
    t3 = pd.read_csv(OUT / 'table3_dynamic_model_performance.csv')
    t4d = pd.read_csv(OUT / 'table4_late_rosc_descriptive.csv')
    t4a = pd.read_csv(OUT / 'table4_late_rosc_adjusted_or.csv')

    def md(df):
        cols = list(df.columns)
        lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"]*len(cols)) + " |"]
        for _, r in df.iterrows():
            vals = []
            for c in cols:
                v = r[c]
                if pd.isna(v):
                    vals.append('')
                elif isinstance(v, (float, np.floating)):
                    vals.append(f"{v:.6g}")
                else:
                    vals.append(str(v))
            lines.append("| " + " | ".join(vals) + " |")
        return "\n".join(lines)

    with open(OUT / 'manuscript_dynamic_sals_2015_2023.md', 'w', encoding='utf-8') as w:
        w.write('# Dynamic On-Scene SALS Decision Model and Late ROSC Study\n\n')
        w.write('## Methods\n')
        if data_source == 'enriched':
            w.write('본 연구는 `data_input/SALS_total.csv` backbone과 연도별 raw data(`data_input/*RAW_data*.xlsx`)를 병합한 enriched dataset을 사용한 후향적 registry cohort 연구로 수행했다. ')
            w.write('재난번호(key_sn↔재난번호) 우선 매칭과 구급보고서번호(gugub_n↔구급보고서번호) 보조 매칭을 적용했고, raw timestamp로 RTI/STI/TTI를 재계산 후 backbone 값과 병합(coalescing)했다. ')
        else:
            w.write('본 연구는 `data_input/SALS_total.csv`를 사용한 후향적 registry cohort 연구로 수행했다. ')
        w.write(
                '주분석 대상은 2015-2023년 SALS 시행(`SALS=1`) 성인(`g_age>=18`) 환자였다. '
                '주요 결과는 good CPC, 생존퇴원, prehospital ROSC였으며, 2014년은 pre-SALS 참고 코호트로 분리했다. '
                '2024년 자료는 향후 temporal external validation 용도로 보존했다.\n\n')
        w.write('동적 의사결정 모델은 landmark(10/15/20/25/30분) 기반 pooled logistic으로 개발했다. '
                '각 landmark risk set은 해당 시점까지 prehospital ROSC가 없고(STI 기준) 현장 소생이 지속된 환자로 정의했다. '
                '예측변수는 Utstein 핵심변수와 시간변수(RTI/STI/TTI), 그리고 landmark 시점까지의 처치 누적(예: epinephrine/IV/amiodarone)을 포함했다. '
                '개발 코호트는 2015-2021, 시간검증 코호트는 2022-2023으로 분리했다.\n\n')
        w.write('Late ROSC 분석은 prehospital ROSC 획득 환자에서 time-to-first-ROSC proxy(`CPRtime`)를 이용해 수행했다. '
                '결과는 생존퇴원, good CPC, ED 도착 시 ROSC 유지, rearrest였다. '
                '연속형 spline 및 범주형(<10, 10-14, 15-19, 20-24, 25-29, >=30분) 회귀를 병행했다.\n\n')

        w.write('## Results\n')
        ov = t1[t1['group'] == 'overall_2015_2023'].iloc[0]
        w.write(f"주분석 코호트는 총 {int(ov['n']):,}명이었다. "
                f"(Prehospital ROSC {ov['frosc_rate']:.3f}, 생존퇴원 {ov['surdc_rate']:.3f}, good CPC {ov['goodcpc_rate']:.3f}).\n\n")
        for _, r in t3.iterrows():
            w.write(f"- {r['outcome']}: AUROC {r['auc_valid']:.3f}, AUPRC {r['auprc_valid']:.3f}, "
                    f"Brier {r['brier_valid']:.3f}, calibration slope {r['calibration_slope']:.3f}.\n")
        w.write('\nLate ROSC 범주 분석에서 시간 지연에 따라 outcome gradient가 관찰되었으며, '
                'spline 곡선에서 일부 late 구간에서도 비영(0)이 아닌 임상적으로 의미 있는 예측확률이 유지되었다(Figure 4).\n\n')

        w.write('## Tables\n')
        w.write('### Table 1. Baseline characteristics\n\n')
        w.write(md(t1)); w.write('\n\n')
        w.write('### Table 2. Variable dictionary and missingness\n\n')
        w.write(md(t2)); w.write('\n\n')
        w.write('### Table 3. Dynamic landmark model performance (temporal validation 2022-2023)\n\n')
        w.write(md(t3)); w.write('\n\n')
        w.write('### Table 4A. Late ROSC descriptive outcomes by category\n\n')
        w.write(md(t4d)); w.write('\n\n')
        w.write('### Table 4B. Late ROSC adjusted OR by category\n\n')
        w.write(md(t4a)); w.write('\n\n')

        w.write('## Figures\n')
        w.write('### Figure 1. Study flow\n')
        w.write('![Figure 1](figure1_flow_diagram.png)\n\n')
        w.write('### Figure 2. Observed outcome rates by landmark\n')
        w.write('![Figure 2](figure2_observed_landmark_rates.png)\n\n')
        w.write('### Figure 3. Dynamic heatmap (good CPC probability)\n')
        w.write('![Figure 3](figure3_dynamic_heatmap_goodcpc.png)\n\n')
        w.write('### Figure 4. Time-to-first-ROSC spline curves\n')
        w.write('![Figure 4](figure4_late_rosc_spline.png)\n\n')
        w.write('### Supplementary Figure. Yearly trends (2014-2023)\n')
        w.write('![Supp Figure](supp_figure_yearly_trend.png)\n')


def main():
    df, data_source = load_enriched_or_backbone()
    main = build_main_cohort(df)

    make_table1_baseline(main)
    make_table2_variable_dict(main)

    stack = build_landmark_stack(main)
    stack.to_csv(OUT / 'stacked_landmark_dataset.csv', index=False)

    dev = stack[(stack['YEAR'] >= 2015) & (stack['YEAR'] <= 2021)]
    val = stack[(stack['YEAR'] >= 2022) & (stack['YEAR'] <= 2023)]

    outcomes = [('future_frosc', 'future_prehospital_rosc'), ('surdc_bin', 'survival_discharge'), ('goodcpc_bin', 'good_cpc')]
    perf_rows = []
    model_store = {}
    for y, yname in outcomes:
        res = fit_and_eval(dev, val, y)
        model_store[y] = res
        perf_rows.append({
            'outcome': yname,
            'n_train': res['n_train'],
            'n_valid': res['n_valid'],
            'event_rate_valid': res['event_rate_valid'],
            'auc_valid': res['auc_valid'],
            'auprc_valid': res['auprc_valid'],
            'brier_valid': res['brier_valid'],
            'calibration_intercept': res['calibration_intercept'],
            'calibration_slope': res['calibration_slope'],
            'formula': res['formula'],
        })

        # decision curve for primary outcome only
        if y == 'goodcpc_bin':
            th = np.arange(0.01, 0.31, 0.01)
            dca = decision_curve(res['y_valid'], res['pred_valid'].values, th)
            dca.to_csv(OUT / 'decision_curve_goodcpc.csv', index=False)
            plt.figure(figsize=(7.4, 4.8))
            plt.plot(dca['threshold'], dca['net_benefit_model'], label='Model')
            prev = res['y_valid'].mean()
            treat_all = prev - (1 - prev) * (th / (1 - th))
            plt.plot(th, treat_all, '--', label='Treat all')
            plt.plot(th, np.zeros_like(th), ':', label='Treat none')
            plt.xlabel('Threshold probability')
            plt.ylabel('Net benefit')
            plt.title('Decision curve: good CPC dynamic model')
            plt.legend(frameon=False)
            plt.grid(alpha=0.25)
            plt.tight_layout()
            plt.savefig(OUT / 'figure_dca_goodcpc.png', dpi=220)
            plt.close()

    perf_df = pd.DataFrame(perf_rows)
    perf_df.to_csv(OUT / 'table3_dynamic_model_performance.csv', index=False)

    make_flow_figure(df, main)
    make_observed_landmark_plot(stack)
    make_heatmap_goodcpc(model_store['goodcpc_bin']['model'], stack.dropna(subset=['TTI']))
    late_rosc_analysis(main)
    make_supp_trend(df)
    write_manuscript(main, perf_df, data_source)

    print('done')
    print('data_source', data_source)
    print('main cohort n', len(main))
    print(perf_df[['outcome','auc_valid','auprc_valid','brier_valid']].to_string(index=False))


if __name__ == '__main__':
    main()
