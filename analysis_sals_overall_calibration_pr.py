import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path
import matplotlib.pyplot as plt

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


def pr_curve_stats(y,p):
    # returns precision, recall arrays and area under PR curve (trapezoid over recall)
    y=np.asarray(y).astype(int)
    p=np.asarray(p)
    order=np.argsort(-p)
    y_sorted=y[order]
    tp=np.cumsum(y_sorted)
    fp=np.cumsum(1-y_sorted)
    P=y.sum()
    if P==0:
        return np.array([1.0]), np.array([0.0]), np.nan
    recall=tp/P
    precision=tp/np.maximum(tp+fp,1)
    # prepend start point
    recall=np.concatenate(([0.0], recall))
    precision=np.concatenate(([precision[0] if len(precision) else 1.0], precision))
    # enforce monotonic precision envelope for stability
    for i in range(len(precision)-2,-1,-1):
        precision[i]=max(precision[i],precision[i+1])
    pr_auc=np.trapezoid(precision, recall)
    return precision, recall, float(pr_auc)


def calib_intercept_slope(y,p):
    y=np.asarray(y)
    p=np.clip(np.asarray(p),1e-6,1-1e-6)
    lp=np.log(p/(1-p))
    X=sm.add_constant(lp)
    try:
        m=sm.Logit(y,X).fit(disp=0)
        return float(m.params[0]), float(m.params[1])
    except Exception:
        return np.nan, np.nan


def stratified_folds(y,k=5,seed=42):
    rng=np.random.default_rng(seed)
    idx=np.arange(len(y))
    pos=idx[y==1]; neg=idx[y==0]
    rng.shuffle(pos); rng.shuffle(neg)
    ps=np.array_split(pos,k); ns=np.array_split(neg,k)
    folds=[]
    for i in range(k):
        te=np.concatenate([ps[i],ns[i]])
        tr=np.setdiff1d(idx,te,assume_unique=False)
        folds.append((tr,te))
    return folds


def build_df():
    df=pd.read_csv(INPUT,low_memory=False)
    cols=['SALS','goodcpc','survadm','g_age','g_sex','x_public','x_wit','x_bcpr','x_shkble','RTI','STI','TTI','x_defib_num','x_defib_suc','diabetes','heart_disease','stroke','cancer']
    for c in cols:
        if c in df.columns:
            df[c]=pd.to_numeric(df[c],errors='coerce')
    df=df[df['SALS']==1].copy()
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


def get_dataset(df,outcome,model_type):
    d=df[df[outcome].isin([1,2])].copy()
    d['y']=(d[outcome]==1).astype(int)
    common=['g_age','female','public_place','witnessed','bystander_cpr','shockable','RTI','STI','TTI','hx_dm','hx_heart','hx_stroke','hx_cancer']
    full=common+['x_defib_num','defib_success']
    vars_=full if model_type=='full' else common
    m=d[['y']+vars_].dropna().copy()
    m=m[(m['RTI'].between(1,60))&(m['STI'].between(1,120))&(m['TTI'].between(1,120))]
    if 'x_defib_num' in vars_:
        m=m[m['x_defib_num'].between(1,20)]
    return m, vars_


def cv_predictions(m,vars_):
    y=m['y'].values
    folds=stratified_folds(y,k=5,seed=42)
    p=np.zeros(len(m)); ok=np.zeros(len(m),dtype=bool)
    fold_rows=[]
    for i,(tr,te) in enumerate(folds,1):
        trd=m.iloc[tr]; ted=m.iloc[te]
        try:
            Xtr=sm.add_constant(trd[vars_],has_constant='add')
            mod=sm.Logit(trd['y'],Xtr).fit(disp=0)
            Xte=sm.add_constant(ted[vars_],has_constant='add')
            for c in mod.params.index:
                if c not in Xte.columns:
                    Xte[c]=0.0
            Xte=Xte[mod.params.index]
            pp=np.asarray(mod.predict(Xte))
            p[te]=pp; ok[te]=True
            _,_,pra=pr_curve_stats(ted['y'].values,pp)
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate':float(ted['y'].mean()),'auc':auc_mw(ted['y'].values,pp),'pr_auc':pra,'brier':brier(ted['y'].values,pp)})
        except Exception:
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate':float(ted['y'].mean()),'auc':np.nan,'pr_auc':np.nan,'brier':np.nan})
    return p,ok,pd.DataFrame(fold_rows)


def calibration_bins(y,p,n_bins=10):
    bins=np.linspace(0,1,n_bins+1)
    idx=np.digitize(p,bins,right=True)
    rows=[]
    for b in range(1,n_bins+1):
        msk=(idx==b)
        if msk.sum()<30:
            continue
        rows.append({'bin':b,'n':int(msk.sum()),'pred_mean':float(p[msk].mean()),'obs_rate':float(y[msk].mean())})
    return pd.DataFrame(rows)


def main():
    df=build_df()
    scenarios=[('goodcpc','full'),('goodcpc','reduced'),('survadm','full'),('survadm','reduced')]
    summary=[]
    for out,mt in scenarios:
        m,vars_=get_dataset(df,out,mt)
        p,ok,fold=cv_predictions(m,vars_)
        y=m['y'].values
        y2=y[ok]; p2=p[ok]
        if len(y2)==0:
            continue
        pr_prec,pr_rec,pr_auc=pr_curve_stats(y2,p2)
        auc=auc_mw(y2,p2)
        br=brier(y2,p2)
        cint,cslope=calib_intercept_slope(y2,p2)

        tag=f'{out}_{mt}'
        fold.to_csv(OUT/f'sals_overall_{tag}_cv_with_pr.csv',index=False)
        cal=calibration_bins(y2,p2,10)
        cal.to_csv(OUT/f'sals_overall_{tag}_calibration_bins.csv',index=False)

        # calibration plot
        plt.figure(figsize=(5,5))
        plt.plot([0,1],[0,1],'k--',linewidth=1)
        if len(cal):
            plt.plot(cal['pred_mean'],cal['obs_rate'],marker='o')
        plt.xlabel('Predicted probability')
        plt.ylabel('Observed event rate')
        plt.title(f'Calibration: {tag} (5-fold CV)')
        plt.tight_layout()
        plt.savefig(OUT/f'sals_overall_{tag}_calibration_plot.png',dpi=180)
        plt.close()

        # PR curve plot
        plt.figure(figsize=(5,5))
        plt.plot(pr_rec,pr_prec)
        base_prev=float(y2.mean())
        plt.hlines(base_prev,0,1,linestyles='dashed',colors='gray',linewidth=1)
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title(f'PR curve: {tag} (AUC={pr_auc:.3f})')
        plt.tight_layout()
        plt.savefig(OUT/f'sals_overall_{tag}_pr_curve.png',dpi=180)
        plt.close()

        summary.append({
            'outcome':out,
            'model':mt,
            'n_model':len(m),
            'event_rate':float(y2.mean()),
            'auc_cv_5fold':auc,
            'pr_auc_cv_5fold':pr_auc,
            'brier_cv_5fold':br,
            'calibration_intercept_cv':cint,
            'calibration_slope_cv':cslope,
        })

    s=pd.DataFrame(summary)
    s.to_csv(OUT/'sals_overall_pr_calibration_summary.csv',index=False)

    with open(OUT/'sals_overall_pr_calibration_summary.md','w',encoding='utf-8') as w:
        w.write('# SALS Overall PR-AUC and Calibration (5-fold CV)\n\n')
        for _,r in s.iterrows():
            tag=f"{r['outcome']}_{r['model']}"
            w.write(f"## {tag}\n")
            w.write(f"- n: {int(r['n_model'])}\n")
            w.write(f"- event rate: {r['event_rate']:.3f}\n")
            w.write(f"- ROC AUC (CV): {r['auc_cv_5fold']:.3f}\n")
            w.write(f"- PR AUC (CV): {r['pr_auc_cv_5fold']:.3f}\n")
            w.write(f"- Brier (CV): {r['brier_cv_5fold']:.3f}\n")
            w.write(f"- calibration intercept/slope (CV): {r['calibration_intercept_cv']:.3f} / {r['calibration_slope_cv']:.3f}\n")
            w.write(f"- plots: `sals_overall_{tag}_calibration_plot.png`, `sals_overall_{tag}_pr_curve.png`\n\n")

    print('done')
    print(s.to_string(index=False))

if __name__=='__main__':
    main()
