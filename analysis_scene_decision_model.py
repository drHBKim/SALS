import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path

INPUT='SALS2022_ver1.0.recovered.csv'
OUTDIR=Path('advanced_outputs')
OUTDIR.mkdir(exist_ok=True)

# 1) cohort
raw=pd.read_csv(INPUT,low_memory=False)
for c in ['SALS','x_shkble','goodcpc','any_frosc','g_age','g_sex','x_public','x_wit','x_bcpr','RTI','STI','TTI','x_defib_num','x_defib_suc','hypertension','diabetes','stroke','heart_disease','cancer']:
    if c in raw.columns:
        raw[c]=pd.to_numeric(raw[c],errors='coerce')

df=raw[(raw['SALS']==1)&(raw['x_shkble']==1)&(raw['goodcpc'].isin([1,2]))].copy()
df['y']=(df['goodcpc']==1).astype(int)

# 2) candidate variables available at/near scene decision
# binary recode
r=df.copy()
r['female']=(r['g_sex']==2).astype(float)
r['public_place']=(r['x_public']==1).astype(float)
r['witnessed']=(r['x_wit']==1).astype(float)
r['bystander_cpr']=(r['x_bcpr']==1).astype(float)
r['defib_success']=r['x_defib_suc'].map({1:1.0,2:0.0})
for v,newv in [('hypertension','hx_htn'),('diabetes','hx_dm'),('stroke','hx_stroke'),('heart_disease','hx_heart'),('cancer','hx_cancer')]:
    r[newv]=r[v].map({1:1.0,2:0.0})

cand=[
    'g_age','RTI','STI','TTI','x_defib_num','defib_success',
    'female','public_place','witnessed','bystander_cpr',
    'hx_htn','hx_dm','hx_stroke','hx_heart','hx_cancer'
]

# complete-case for model
m=r[['y']+cand].dropna().copy()
# keep plausible ranges
m=m[(m['RTI'].between(1,60))&(m['STI'].between(1,120))&(m['TTI'].between(1,120))&(m['x_defib_num'].between(1,20))]

# standardize continuous for l1 selection
cont=['g_age','RTI','STI','TTI','x_defib_num']
Z=m[cand].copy()
for c in cont:
    Z[c]=(Z[c]-Z[c].mean())/Z[c].std(ddof=0)

# 3) L1 selection (fit_regularized)
X_l1=sm.add_constant(Z,has_constant='add')
y=m['y']
l1=sm.Logit(y,X_l1).fit_regularized(alpha=2.0,disp=0)
coef=l1.params
selected=[v for v in cand if abs(coef.get(v,0))>1e-8]
if len(selected)<5:
    # fallback keep clinically core vars
    selected=['g_age','RTI','STI','TTI','x_defib_num','witnessed','bystander_cpr']

# 4) final model (unpenalized) on selected
X=sm.add_constant(m[selected],has_constant='add')
final=sm.Logit(y,X).fit(disp=0)

# simple auc
p=final.predict(X)
# Mann-Whitney U based AUC
pos=p[y==1].values
neg=p[y==0].values
auc=((pos[:,None]>neg[None,:]).mean()+0.5*(pos[:,None]==neg[None,:]).mean())

# 5) variable importance table
rows=[]
src_map={
    'g_age':'g_age','RTI':'RTI','STI':'STI','TTI':'TTI','x_defib_num':'x_defib_num',
    'defib_success':'x_defib_suc','female':'g_sex','public_place':'x_public',
    'witnessed':'x_wit','bystander_cpr':'x_bcpr','hx_htn':'hypertension','hx_dm':'diabetes',
    'hx_stroke':'stroke','hx_heart':'heart_disease','hx_cancer':'cancer'
}
for v in selected:
    b=final.params[v]; se=final.bse[v]
    src=src_map.get(v,v)
    miss=float(df[src].isna().mean()) if src in df.columns else np.nan
    rows.append({
        'variable':v,
        'beta':b,
        'OR':float(np.exp(b)),
        'LCL':float(np.exp(b-1.96*se)),
        'UCL':float(np.exp(b+1.96*se)),
        'p':float(final.pvalues[v]),
        'missing_rate_in_cohort':miss
    })
imp=pd.DataFrame(rows).sort_values('p')
imp.to_csv(OUTDIR/'scene_model_variable_importance.csv',index=False)

# 6) points score table (nomogram-like)
# scale: smallest abs beta among selected nonzero -> 5 points
nz=imp.loc[imp['beta'].abs()>0,'beta'].abs()
scale=5.0/max(nz.min(),1e-6)
score_rows=[]
for _,r0 in imp.iterrows():
    v=r0['variable']; b=r0['beta']
    pts=float(np.round(b*scale,1))
    score_rows.append({'variable':v,'beta':b,'points_per_unit':pts})
score=pd.DataFrame(score_rows).sort_values('points_per_unit',ascending=False)
score.to_csv(OUTDIR/'scene_model_score_table.csv',index=False)

# per-patient score and risk strata
S=m.copy()
for v in selected:
    pts=float(score.loc[score['variable']==v,'points_per_unit'].iloc[0])
    S[f'pts_{v}']=S[v]*pts
S['total_score']=S[[f'pts_{v}' for v in selected]].sum(axis=1)
S['pred_prob']=p
S['score_quartile']=pd.qcut(S['total_score'],4,labels=['Q1','Q2','Q3','Q4'])
byq=S.groupby('score_quartile',observed=False).agg(
    n=('y','size'),
    observed_goodcpc=('y','mean'),
    mean_pred_prob=('pred_prob','mean'),
    score_min=('total_score','min'),
    score_max=('total_score','max')
).reset_index()
byq.to_csv(OUTDIR/'scene_model_risk_by_score.csv',index=False)

# save patient-level scoring template (selected vars + score)
S[['y','total_score','pred_prob','score_quartile']+selected].to_csv(OUTDIR/'scene_model_scored_patients.csv',index=False)

# summary markdown
with open(OUTDIR/'scene_model_summary.md','w',encoding='utf-8') as w:
    w.write('# Scene Decision Model (SALS+shockable)\n\n')
    w.write(f'- Cohort n: {len(df)}\n')
    w.write(f'- Model dataset n (complete-case): {len(m)}\n')
    w.write(f'- Event rate (goodcpc=1): {y.mean():.3f}\n')
    w.write(f'- In-sample AUC: {auc:.3f}\n')
    w.write('- Selected variables (L1 + refit): ' + ', '.join(selected) + '\n\n')
    w.write('## Files\n')
    w.write('- scene_model_variable_importance.csv\n')
    w.write('- scene_model_score_table.csv\n')
    w.write('- scene_model_risk_by_score.csv\n')
    w.write('- scene_model_scored_patients.csv\n')

print('done')
print('selected',selected)
print('auc',round(float(auc),3),'n',len(m))
