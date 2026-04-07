from pathlib import Path
import glob, os, re
import numpy as np
import pandas as pd

OUT = Path('advanced_outputs_dynamic')
OUT.mkdir(exist_ok=True)

RAW_GLOB = 'data_input/*RAW_data*.xlsx'
BACKBONE = 'data_input/SALS_total.csv'


def detect_header_row(f, s):
    raw = pd.read_excel(f, sheet_name=s, header=None, nrows=20)
    target = ['재난번호', '구급보고서번호', 'SALS', 'NUM', 'NO']
    best_i, best_score = 0, -1
    for i in range(len(raw)):
        vals = [str(v) for v in raw.iloc[i, :140].tolist() if pd.notna(v)]
        score = sum(any(t in v for v in vals) for t in target)
        if score > best_score:
            best_i, best_score = i, score
    return best_i


def norm_text(x):
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    if s == '' or s.lower() == 'nan':
        return np.nan
    return s


def norm_disaster(x):
    s = norm_text(x)
    if pd.isna(s):
        return np.nan
    s = re.sub(r'\s+', '', s).upper()
    return s


def norm_report_raw(x):
    s = norm_text(x)
    if pd.isna(s):
        return np.nan
    s = re.sub(r'\s+', '', s).upper()
    return s


def norm_report_backbone(x):
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    if s == '' or s.lower() == 'nan':
        return np.nan
    # handle scientific notation text
    try:
        v = float(s)
        if np.isfinite(v):
            s = str(int(round(v)))
    except Exception:
        pass
    s = re.sub(r'\D', '', s)
    return s if s else np.nan


def pick_col(cols, candidates):
    for c in candidates:
        if c in cols:
            return c
    # loose contains fallback
    for c in cols:
        if any(k in c for k in candidates):
            return c
    return None


def extract_one_raw(f):
    xls = pd.ExcelFile(f)
    s = xls.sheet_names[0]
    hr = detect_header_row(f, s)
    df = pd.read_excel(f, sheet_name=s, header=hr)
    cols = [str(c).strip() for c in df.columns]
    df.columns = cols

    # key columns
    c_num = pick_col(cols, ['NUM', 'NO', '원자료순번', '2017NO', 'PreNo'])
    c_region = pick_col(cols, ['REGION', '지역'])
    c_dis = pick_col(cols, ['재난번호'])
    c_rep = pick_col(cols, ['구급보고서번호'])

    # timestamp columns
    c_call_d = pick_col(cols, ['신고년월일'])
    c_call_t = pick_col(cols, ['신고시각'])
    c_disp_d = pick_col(cols, ['출동년월일'])
    c_disp_t = pick_col(cols, ['출동시각'])
    c_arr_d = pick_col(cols, ['현장도착년월일'])
    c_arr_t = pick_col(cols, ['현장도착시각'])
    c_con_d = pick_col(cols, ['환자접촉년월일'])
    c_con_t = pick_col(cols, ['환자접촉시각', '현장도착(환자접촉)'])
    c_dep_d = pick_col(cols, ['현장출발년월일'])
    c_dep_t = pick_col(cols, ['현장출발시각'])
    c_hos_d = pick_col(cols, ['병원도착년월일'])
    c_hos_t = pick_col(cols, ['병원도착시각'])

    # selected enriched process columns
    c_epi_time = pick_col(cols, ['약물투여에피네프린투여시간', '약물투여-에피네프린', 'toEPI', '에피네프린'])
    c_amio_time = pick_col(cols, ['약물투여아미오다론투여시간', '약물투여-아미오다론', '아미오다론'])
    c_first_defib = pick_col(cols, ['최초 제세동 실시 일시', '도착 ~ 제세동까지 소요시간'])
    c_first_rosc = pick_col(cols, ['도착~ 첫 ROSC까지 소요시간', '현장도착 ~ 현장 ROSC 시간 (분)', '현장도착 ~ ROSC까지 시간'])
    c_ed_rosc = pick_col(cols, ['ER 도착 시 ROSC 유지 여부'])
    c_rearrest = pick_col(cols, ['Rearrest', 'ROSC후/ER_BST'])
    c_floor = pick_col(cols, ['현장 층 수'])
    c_elev = pick_col(cols, ['엘리베이터', '이용(엘리베이터/계단)'])

    out = pd.DataFrame({
        'raw_file': os.path.basename(f),
        'raw_sheet': s,
        'raw_header_row': hr,
        'raw_num': df[c_num] if c_num else np.nan,
        'raw_region': df[c_region] if c_region else np.nan,
        'disaster_no_raw': df[c_dis] if c_dis else np.nan,
        'report_no_raw': df[c_rep] if c_rep else np.nan,
        'call_date_raw': df[c_call_d] if c_call_d else np.nan,
        'call_time_raw': df[c_call_t] if c_call_t else np.nan,
        'dispatch_date_raw': df[c_disp_d] if c_disp_d else np.nan,
        'dispatch_time_raw': df[c_disp_t] if c_disp_t else np.nan,
        'scene_arrive_date_raw': df[c_arr_d] if c_arr_d else np.nan,
        'scene_arrive_time_raw': df[c_arr_t] if c_arr_t else np.nan,
        'patient_contact_date_raw': df[c_con_d] if c_con_d else np.nan,
        'patient_contact_time_raw': df[c_con_t] if c_con_t else np.nan,
        'scene_depart_date_raw': df[c_dep_d] if c_dep_d else np.nan,
        'scene_depart_time_raw': df[c_dep_t] if c_dep_t else np.nan,
        'hospital_arrive_date_raw': df[c_hos_d] if c_hos_d else np.nan,
        'hospital_arrive_time_raw': df[c_hos_t] if c_hos_t else np.nan,
        'first_epi_time_raw': df[c_epi_time] if c_epi_time else np.nan,
        'first_amio_time_raw': df[c_amio_time] if c_amio_time else np.nan,
        'first_defib_time_raw': df[c_first_defib] if c_first_defib else np.nan,
        'first_rosc_time_raw': df[c_first_rosc] if c_first_rosc else np.nan,
        'ed_rosc_raw': df[c_ed_rosc] if c_ed_rosc else np.nan,
        'rearrest_raw': df[c_rearrest] if c_rearrest else np.nan,
        'floor_raw': df[c_floor] if c_floor else np.nan,
        'elevator_raw': df[c_elev] if c_elev else np.nan,
    })

    # infer year from report number first, then call_date
    rep = out['report_no_raw'].astype(str)
    yr_rep = pd.to_numeric(rep.str.extract(r'(20\d{2})')[0], errors='coerce')
    dt = pd.to_datetime(out['call_date_raw'], errors='coerce')
    yr_dt = dt.dt.year
    out['raw_year'] = yr_rep.fillna(yr_dt)

    return out


def combine_dt(d, t):
    dts = pd.to_datetime(d, errors='coerce')
    if t is None:
        return dts
    ts = pd.to_datetime(t, errors='coerce')
    # when t already datetime full, use directly
    full = ts.copy()
    # fallback: parse HH:MM[:SS]
    tstr = pd.Series(t).astype(str)
    hm = pd.to_timedelta(tstr.where(tstr.str.contains(':'), np.nan), errors='coerce')
    out = dts
    m = hm.notna() & dts.notna()
    out.loc[m] = dts.loc[m].dt.normalize() + hm.loc[m]
    m2 = out.isna() & full.notna()
    out.loc[m2] = full.loc[m2]
    return out


def main():
    bb = pd.read_csv(BACKBONE, encoding='cp949', low_memory=False)
    bb['YEAR'] = pd.to_numeric(bb['YEAR'], errors='coerce')
    bb['key_sn_norm'] = bb['key_sn'].map(norm_disaster)
    bb['gugub_norm'] = bb['gugub_n'].map(norm_report_backbone)

    raws = []
    for f in sorted(glob.glob(RAW_GLOB)):
        raws.append(extract_one_raw(f))
    raw = pd.concat(raws, ignore_index=True)

    raw['disaster_no_norm'] = raw['disaster_no_raw'].map(norm_disaster)
    raw['report_no_norm'] = raw['report_no_raw'].map(norm_report_raw)

    # deduplicate raw keys
    raw_dis = raw.dropna(subset=['disaster_no_norm', 'raw_year']).copy()
    raw_dis['raw_year'] = pd.to_numeric(raw_dis['raw_year'], errors='coerce')
    raw_dis = raw_dis.sort_values(['raw_file']).drop_duplicates(['raw_year', 'disaster_no_norm'], keep='first')

    raw_rep = raw.dropna(subset=['report_no_norm', 'raw_year']).copy()
    raw_rep['raw_year'] = pd.to_numeric(raw_rep['raw_year'], errors='coerce')
    raw_rep['report_no_digits'] = raw_rep['report_no_norm'].str.replace(r'\D', '', regex=True)
    raw_rep = raw_rep.sort_values(['raw_file']).drop_duplicates(['raw_year', 'report_no_digits'], keep='first')

    b = bb.copy()
    b['YEARi'] = pd.to_numeric(b['YEAR'], errors='coerce')

    m1 = b.merge(raw_dis, how='left', left_on=['YEARi', 'key_sn_norm'], right_on=['raw_year', 'disaster_no_norm'], suffixes=('', '_raw1'))

    # fallback via report number for unmatched
    unmatched = m1['raw_file'].isna()
    m2 = m1.loc[unmatched, b.columns.tolist()].merge(
        raw_rep, how='left', left_on=['YEARi', 'gugub_norm'], right_on=['raw_year', 'report_no_digits'], suffixes=('', '_raw2')
    )

    # stitch back
    keep_raw_cols = [c for c in raw.columns if c not in ['raw_year']]
    for c in keep_raw_cols:
        if c in m1.columns and c in m2.columns:
            m1.loc[unmatched, c] = m2[c].values
        elif c in m2.columns and c not in m1.columns:
            m1.loc[unmatched, c] = m2[c].values

    # build recomputed intervals from raw timestamps when available
    m1['dt_call'] = combine_dt(m1['call_date_raw'], m1['call_time_raw'])
    m1['dt_scene_arrive'] = combine_dt(m1['scene_arrive_date_raw'], m1['scene_arrive_time_raw'])
    m1['dt_scene_depart'] = combine_dt(m1['scene_depart_date_raw'], m1['scene_depart_time_raw'])
    m1['dt_hosp_arrive'] = combine_dt(m1['hospital_arrive_date_raw'], m1['hospital_arrive_time_raw'])

    m1['RTI_raw_calc'] = (m1['dt_scene_arrive'] - m1['dt_call']).dt.total_seconds() / 60.0
    m1['STI_raw_calc'] = (m1['dt_scene_depart'] - m1['dt_scene_arrive']).dt.total_seconds() / 60.0
    m1['TTI_raw_calc'] = (m1['dt_hosp_arrive'] - m1['dt_scene_depart']).dt.total_seconds() / 60.0

    for c in ['RTI_raw_calc', 'STI_raw_calc', 'TTI_raw_calc']:
        m1.loc[(m1[c] < 0) | (m1[c] > 300), c] = np.nan

    # coalesced intervals for modeling
    m1['RTI_use'] = pd.to_numeric(m1['RTI_raw_calc'], errors='coerce').fillna(pd.to_numeric(m1['RTI'], errors='coerce'))
    m1['STI_use'] = pd.to_numeric(m1['STI_raw_calc'], errors='coerce').fillna(pd.to_numeric(m1['STI'], errors='coerce'))
    m1['TTI_use'] = pd.to_numeric(m1['TTI_raw_calc'], errors='coerce').fillna(pd.to_numeric(m1['TTI'], errors='coerce'))

    out_csv = OUT / 'sals_2015_2023_enriched_backbone.csv'
    m1.to_csv(out_csv, index=False)

    # matching report
    rep = {
        'n_backbone_all': int(len(bb)),
        'n_backbone_2015_2023': int(bb['YEAR'].between(2015, 2023).sum()),
        'n_raw_rows_total': int(len(raw)),
        'n_matched_disaster': int(m1['raw_file'].notna().sum()),
        'match_rate_all': float(m1['raw_file'].notna().mean()),
        'n_with_raw_rti': int(m1['RTI_raw_calc'].notna().sum()),
        'n_with_raw_sti': int(m1['STI_raw_calc'].notna().sum()),
        'n_with_raw_tti': int(m1['TTI_raw_calc'].notna().sum()),
        'n_with_use_rti': int(m1['RTI_use'].notna().sum()),
        'n_with_use_sti': int(m1['STI_use'].notna().sum()),
        'n_with_use_tti': int(m1['TTI_use'].notna().sum()),
    }
    pd.DataFrame([rep]).to_csv(OUT / 'enriched_merge_report.csv', index=False)

    with open(OUT / 'enriched_merge_report.md', 'w', encoding='utf-8') as w:
        w.write('# Enriched Merge Report\n\n')
        for k, v in rep.items():
            w.write(f'- {k}: {v}\n')

    print('done')
    print(rep)


if __name__ == '__main__':
    main()
