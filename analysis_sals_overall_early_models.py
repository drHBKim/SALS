import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path

INPUT='SALS2022_ver1.0.recovered.csv'
OUT=Path('advanced_outputs')
OUT.mkdir(exist_ok=True)


def auc_mw(y,p):
    y=np.asarray(y); p=np.asarray(p)
    pos=p[y==1]; neg=p[y==0]
    if len(pos)==0 or len(neg)==0:
        return np.nan
    return float((pos[:,None]>neg[None,:]).mean() + 0.5*(pos[:,None]==neg[None,:]).mean())


def brier(y,p):
    y=np.asarray(y); p=np.asarray(p)
    return float(np.mean((y-p)**2))


def stratified_folds(y,k=5,seed=42):
    rng=np.random.default_rng(seed)
    idx=np.arange(len(y))
    pos=idx[y==1]; neg=idx[y==0]
    rng.shuffle(pos); rng.shuffle(neg)
    pos_s=np.array_split(pos,k); neg_s=np.array_split(neg,k)
    folds=[]
    for i in range(k):
        te=np.concatenate([pos_s[i],neg_s[i]])
        tr=np.setdiff1d(idx,te,assume_unique=False)
        folds.append((tr,te))
    return folds


def fit_predict(train,test,vars_):
    Xtr=sm.add_constant(train[vars_],has_constant='add')
    ytr=train['y']
    m=sm.Logit(ytr,Xtr).fit(disp=0)
    Xte=sm.add_constant(test[vars_],has_constant='add')
    for c in m.params.index:
        if c not in Xte.columns:
            Xte[c]=0.0
    Xte=Xte[m.params.index]
    p=np.asarray(m.predict(Xte))
    return m,p


def build_base():
    df=pd.read_csv(INPUT,low_memory=False)
    cols=['SALS','goodcpc','survadm','g_age','g_sex','x_public','x_wit','x_bcpr','x_shkble','RTI','STI','TTI','x_defib_num','x_defib_suc','hypertension','diabetes','stroke','heart_disease','cancer']
    for c in cols:
        if c in df.columns:
            df[c]=pd.to_numeric(df[c],errors='coerce')
    df=df[df['SALS']==1].copy()

    # engineered vars available early
    df['female']=(df['g_sex']==2).astype(float)
    df['public_place']=(df['x_public']==1).astype(float)
    df['witnessed']=(df['x_wit']==1).astype(float)
    df['bystander_cpr']=(df['x_bcpr']==1).astype(float)
    df['shockable']=(df['x_shkble']==1).astype(float)
    df['defib_success']=df['x_defib_suc'].map({1:1.0,2:0.0})
    df['hx_dm']=df['diabetes'].map({1:1.0,2:0.0})
    df['hx_heart']=df['heart_disease'].map({1:1.0,2:0.0})
    df['hx_stroke']=df['stroke'].map({1:1.0,2:0.0})
    df['hx_cancer']=df['cancer'].map({1:1.0,2:0.0})

    return df


def run_for_outcome(df, out_var, label):
    d=df[df[out_var].isin([1,2])].copy()
    d['y']=(d[out_var]==1).astype(int)

    cand=['g_age','female','public_place','witnessed','bystander_cpr','shockable','RTI','STI','TTI','x_defib_num','defib_success','hx_dm','hx_heart','hx_stroke','hx_cancer']
    m=d[['y']+cand].dropna().copy()
    m=m[(m['RTI'].between(1,60))&(m['STI'].between(1,120))&(m['TTI'].between(1,120))]
    # x_defib_num/defib_success not always available -> allow NaN already dropped; if too much loss fallback without them
    if len(m)<3000:
        cand=[v for v in cand if v not in ['x_defib_num','defib_success']]
        m=d[['y']+cand].dropna().copy()
        m=m[(m['RTI'].between(1,60))&(m['STI'].between(1,120))&(m['TTI'].between(1,120))]

    # L1 selection
    cont=[v for v in ['g_age','RTI','STI','TTI','x_defib_num'] if v in cand]
    Z=m[cand].copy()
    for c in cont:
        sd=Z[c].std(ddof=0)
        if sd>0:
            Z[c]=(Z[c]-Z[c].mean())/sd
    Xl1=sm.add_constant(Z,has_constant='add')
    y=m['y']
    l1=sm.Logit(y,Xl1).fit_regularized(alpha=2.0,disp=0)
    sel=[v for v in cand if abs(l1.params.get(v,0))>1e-8]
    if len(sel)<6:
        core=[v for v in ['g_age','shockable','RTI','STI','TTI','witnessed','bystander_cpr','female','public_place'] if v in cand]
        sel=core

    # final fit
    mf,p_app=fit_predict(m,m,sel)
    auc_app=auc_mw(y,p_app); brier_app=brier(y,p_app)

    # CV
    folds=stratified_folds(y.values,k=5,seed=42)
    p_cv=np.zeros(len(m)); ok=np.zeros(len(m),dtype=bool)
    fold_rows=[]
    for i,(tr,te) in enumerate(folds,1):
        trd=m.iloc[tr]; ted=m.iloc[te]
        try:
            _,p=fit_predict(trd,ted,sel)
            p_cv[te]=p; ok[te]=True
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate':float(ted['y'].mean()),'auc':auc_mw(ted['y'],p),'brier':brier(ted['y'],p)})
        except Exception:
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate':float(ted['y'].mean()),'auc':np.nan,'brier':np.nan})
    auc_cv=auc_mw(y.values[ok],p_cv[ok]); brier_cv=brier(y.values[ok],p_cv[ok])

    # variable importance
    rows=[]
    src_map={
        'g_age':'g_age','female':'g_sex','public_place':'x_public','witnessed':'x_wit','bystander_cpr':'x_bcpr',
        'shockable':'x_shkble','RTI':'RTI','STI':'STI','TTI':'TTI','x_defib_num':'x_defib_num','defib_success':'x_defib_suc',
        'hx_dm':'diabetes','hx_heart':'heart_disease','hx_stroke':'stroke','hx_cancer':'cancer'
    }
    for v in sel:
        b=mf.params[v]; se=mf.bse[v]
        src=src_map.get(v,v)
        miss=float(d[src].isna().mean()) if src in d.columns else np.nan
        rows.append({'variable':v,'beta':float(b),'OR':float(np.exp(b)),'LCL':float(np.exp(b-1.96*se)),'UCL':float(np.exp(b+1.96*se)),'p':float(mf.pvalues[v]),'missing_rate_in_outcome_cohort':miss})
    imp=pd.DataFrame(rows).sort_values('p')

    # save
    imp.to_csv(OUT/f'sals_overall_{label}_variable_importance.csv',index=False)
    pd.DataFrame(fold_rows).to_csv(OUT/f'sals_overall_{label}_cv_folds.csv',index=False)
    pd.DataFrame([
        {'metric':'n_model', 'value':len(m)},
        {'metric':'event_rate', 'value':float(y.mean())},
        {'metric':'auc_apparent','value':auc_app},
        {'metric':'auc_cv_5fold','value':auc_cv},
        {'metric':'brier_apparent','value':brier(y,p_app)},
        {'metric':'brier_cv_5fold','value':brier_cv},
    ]).to_csv(OUT/f'sals_overall_{label}_metrics.csv',index=False)

    # risk strata
    S=m.copy()
    S['pred_prob']=p_app
    S['risk_quartile']=pd.qcut(S['pred_prob'],4,labels=['Q1','Q2','Q3','Q4'])
    byq=S.groupby('risk_quartile',observed=False).agg(n=('y','size'),obs_event=('y','mean'),pred_mean=('pred_prob','mean')).reset_index()
    byq.to_csv(OUT/f'sals_overall_{label}_risk_quartiles.csv',index=False)

    return {
        'label':label,
        'n_outcome_cohort':len(d),
        'n_model':len(m),
        'event_rate':float(y.mean()),
        'selected':sel,
        'auc_app':auc_app,
        'auc_cv':auc_cv,
        'brier_app':brier_app,
        'brier_cv':brier_cv,
    }


def main():
    df=build_base()
    r1=run_for_outcome(df,'goodcpc','goodcpc')
    r2=run_for_outcome(df,'survadm','survadm')

    with open(OUT/'sals_overall_early_models_summary.md','w',encoding='utf-8') as w:
        w.write('# SALS Overall Early-variable Models\n\n')
        for r in [r1,r2]:
            w.write(f"## {r['label']}\\n")
            w.write(f"- outcome cohort n: {r['n_outcome_cohort']}\\n")
            w.write(f"- model n (complete-case): {r['n_model']}\\n")
            w.write(f"- event rate: {r['event_rate']:.3f}\\n")
            w.write(f"- selected vars: {', '.join(r['selected'])}\\n")
            w.write(f"- AUC apparent/CV: {r['auc_app']:.3f} / {r['auc_cv']:.3f}\\n")
            w.write(f"- Brier apparent/CV: {r['brier_app']:.3f} / {r['brier_cv']:.3f}\\n\\n")

    print('done')
    print(r1)
    print(r2)

if __name__=='__main__':
    main()
