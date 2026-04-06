import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path
import matplotlib.pyplot as plt

INPUT='SALS2022_ver1.0.recovered.csv'
OUT=Path('advanced_outputs')
OUT.mkdir(exist_ok=True)
RNG=np.random.default_rng(42)


def auc_mw(y, p):
    y=np.asarray(y)
    p=np.asarray(p)
    pos=p[y==1]
    neg=p[y==0]
    if len(pos)==0 or len(neg)==0:
        return np.nan
    return float((pos[:,None]>neg[None,:]).mean() + 0.5*(pos[:,None]==neg[None,:]).mean())


def brier(y,p):
    y=np.asarray(y)
    p=np.asarray(p)
    return float(np.mean((y-p)**2))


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


def build_data():
    raw=pd.read_csv(INPUT,low_memory=False)
    cols=['SALS','x_shkble','goodcpc','g_age','g_sex','x_public','x_wit','x_bcpr','RTI','STI','TTI','x_defib_num','x_defib_suc','hypertension','diabetes','stroke','heart_disease','cancer']
    for c in cols:
        raw[c]=pd.to_numeric(raw[c],errors='coerce')
    df=raw[(raw['SALS']==1)&(raw['x_shkble']==1)&(raw['goodcpc'].isin([1,2]))].copy()
    df['y']=(df['goodcpc']==1).astype(int)

    # engineered vars
    df['female']=(df['g_sex']==2).astype(float)
    df['public_place']=(df['x_public']==1).astype(float)
    df['witnessed']=(df['x_wit']==1).astype(float)
    df['bystander_cpr']=(df['x_bcpr']==1).astype(float)
    df['defib_success']=df['x_defib_suc'].map({1:1.0,2:0.0})
    df['hx_dm']=df['diabetes'].map({1:1.0,2:0.0})
    df['hx_heart']=df['heart_disease'].map({1:1.0,2:0.0})

    selected=['g_age','RTI','STI','TTI','x_defib_num','defib_success','female','public_place','witnessed','bystander_cpr','hx_dm','hx_heart']
    m=df[['y']+selected].dropna().copy()
    m=m[(m['RTI'].between(1,60))&(m['STI'].between(1,120))&(m['TTI'].between(1,120))&(m['x_defib_num'].between(1,20))]
    return m, selected


def fit_predict(train, test, vars_):
    Xtr=sm.add_constant(train[vars_],has_constant='add')
    ytr=train['y']
    model=sm.Logit(ytr,Xtr).fit(disp=0)
    Xte=sm.add_constant(test[vars_],has_constant='add')
    for c in model.params.index:
        if c not in Xte.columns:
            Xte[c]=0.0
    Xte=Xte[model.params.index]
    p=model.predict(Xte)
    return model, np.asarray(p)


def stratified_folds(y, k=5, seed=42):
    rng=np.random.default_rng(seed)
    idx=np.arange(len(y))
    pos=idx[y==1]
    neg=idx[y==0]
    rng.shuffle(pos); rng.shuffle(neg)
    pos_splits=np.array_split(pos,k)
    neg_splits=np.array_split(neg,k)
    folds=[]
    for i in range(k):
        test=np.concatenate([pos_splits[i],neg_splits[i]])
        train=np.setdiff1d(idx,test,assume_unique=False)
        folds.append((train,test))
    return folds


def main():
    data, vars_=build_data()
    y=data['y'].values

    # apparent fit
    m_app, p_app = fit_predict(data, data, vars_)
    auc_app=auc_mw(y,p_app)
    brier_app=brier(y,p_app)
    cint_app, cslope_app=calib_intercept_slope(y,p_app)

    # 5-fold CV
    folds=stratified_folds(y,k=5,seed=42)
    p_cv=np.zeros(len(data),dtype=float)
    ok=np.zeros(len(data),dtype=bool)
    fold_rows=[]
    for i,(tr,te) in enumerate(folds, start=1):
        train=data.iloc[tr].copy()
        test=data.iloc[te].copy()
        try:
            _, p=fit_predict(train,test,vars_)
            p_cv[te]=p
            ok[te]=True
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate_test':float(test['y'].mean()),'auc':auc_mw(test['y'].values,p),'brier':brier(test['y'].values,p)})
        except Exception:
            fold_rows.append({'fold':i,'n_test':len(te),'event_rate_test':float(test['y'].mean()),'auc':np.nan,'brier':np.nan})

    cv_df=pd.DataFrame(fold_rows)
    auc_cv=auc_mw(y[ok],p_cv[ok])
    brier_cv=brier(y[ok],p_cv[ok])
    cint_cv, cslope_cv=calib_intercept_slope(y[ok],p_cv[ok])

    # bootstrap optimism correction
    B=200
    auc_opt=[]
    brier_opt=[]
    n=len(data)
    idx=np.arange(n)
    for b in range(B):
        boot=RNG.choice(idx,size=n,replace=True)
        oob=np.setdiff1d(idx,np.unique(boot))
        train=data.iloc[boot].copy()
        try:
            mb,_=fit_predict(train,train,vars_)
        except Exception:
            continue
        # performance on bootstrap sample
        Xb=sm.add_constant(train[vars_],has_constant='add')
        for c in mb.params.index:
            if c not in Xb.columns:
                Xb[c]=0.0
        Xb=Xb[mb.params.index]
        pb=np.asarray(mb.predict(Xb))
        auc_train=auc_mw(train['y'].values,pb)
        brier_train=brier(train['y'].values,pb)

        # test on original dataset
        Xt=sm.add_constant(data[vars_],has_constant='add')
        for c in mb.params.index:
            if c not in Xt.columns:
                Xt[c]=0.0
        Xt=Xt[mb.params.index]
        pt=np.asarray(mb.predict(Xt))
        auc_test=auc_mw(data['y'].values,pt)
        brier_test=brier(data['y'].values,pt)

        auc_opt.append(auc_train-auc_test)
        # for brier lower is better -> optimism on -brier equivalent to (brier_test-brier_train)
        brier_opt.append(brier_test-brier_train)

    auc_opt_mean=float(np.mean(auc_opt)) if auc_opt else np.nan
    brier_opt_mean=float(np.mean(brier_opt)) if brier_opt else np.nan
    auc_corrected=auc_app-auc_opt_mean if np.isfinite(auc_opt_mean) else np.nan
    brier_corrected=brier_app+brier_opt_mean if np.isfinite(brier_opt_mean) else np.nan

    # save metrics
    metrics=pd.DataFrame([
        {'metric':'auc_apparent','value':auc_app},
        {'metric':'auc_cv_5fold','value':auc_cv},
        {'metric':'auc_bootstrap_optimism_corrected','value':auc_corrected},
        {'metric':'brier_apparent','value':brier_app},
        {'metric':'brier_cv_5fold','value':brier_cv},
        {'metric':'brier_bootstrap_optimism_corrected','value':brier_corrected},
        {'metric':'calibration_intercept_apparent','value':cint_app},
        {'metric':'calibration_slope_apparent','value':cslope_app},
        {'metric':'calibration_intercept_cv','value':cint_cv},
        {'metric':'calibration_slope_cv','value':cslope_cv},
        {'metric':'bootstrap_iterations_used','value':len(auc_opt)},
    ])
    metrics.to_csv(OUT/'scene_model_validation_metrics.csv',index=False)
    cv_df.to_csv(OUT/'scene_model_cv_fold_metrics.csv',index=False)

    # calibration plot using CV predictions
    bins=np.linspace(0,1,11)
    bidx=np.digitize(p_cv[ok],bins,right=True)
    cal_rows=[]
    for i in range(1,len(bins)+1):
        msk=(bidx==i)
        if msk.sum()<20:
            continue
        cal_rows.append({'bin':i,'n':int(msk.sum()),'pred_mean':float(p_cv[ok][msk].mean()),'obs_rate':float(y[ok][msk].mean())})
    cal=pd.DataFrame(cal_rows)
    cal.to_csv(OUT/'scene_model_calibration_bins.csv',index=False)

    plt.figure(figsize=(5,5))
    plt.plot([0,1],[0,1],'k--',linewidth=1)
    if len(cal):
        plt.plot(cal['pred_mean'],cal['obs_rate'],marker='o')
    plt.xlabel('Predicted probability')
    plt.ylabel('Observed good CPC rate')
    plt.title('Calibration (5-fold CV predictions)')
    plt.tight_layout()
    plt.savefig(OUT/'scene_model_calibration_plot.png',dpi=180)
    plt.close()

    # update summary
    with open(OUT/'scene_model_validation_summary.md','w',encoding='utf-8') as w:
        w.write('# Scene Model Internal Validation\n\n')
        w.write(f'- Dataset n: {len(data)}\\n')
        w.write(f'- Event rate: {y.mean():.3f}\\n')
        w.write(f'- AUC (apparent): {auc_app:.3f}\\n')
        w.write(f'- AUC (5-fold CV): {auc_cv:.3f}\\n')
        w.write(f'- AUC (bootstrap optimism-corrected): {auc_corrected:.3f}\\n')
        w.write(f'- Brier (apparent): {brier_app:.3f}\\n')
        w.write(f'- Brier (5-fold CV): {brier_cv:.3f}\\n')
        w.write(f'- Brier (bootstrap optimism-corrected): {brier_corrected:.3f}\\n')
        w.write(f'- Calibration slope (apparent): {cslope_app:.3f}\\n')
        w.write(f'- Calibration slope (CV): {cslope_cv:.3f}\\n')

    print('done')
    print('auc_app',round(auc_app,3),'auc_cv',round(auc_cv,3),'auc_corr',round(float(auc_corrected),3))
    print('brier_app',round(brier_app,3),'brier_cv',round(brier_cv,3),'brier_corr',round(float(brier_corrected),3))


if __name__=='__main__':
    main()
