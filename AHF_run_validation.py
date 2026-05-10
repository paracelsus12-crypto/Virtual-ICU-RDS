import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve, confusion_matrix, brier_score_loss
from sklearn.model_selection import StratifiedKFold, LeaveOneOut, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.calibration import calibration_curve
from scipy import stats
np.random.seed(42)
OUT = '/sessions/festive-ecstatic-maxwell/mnt/outputs'

# --- ЗАВАНТАЖЕННЯ ---
df = pd.read_csv(f'{OUT}/AHF_Nov_utf8.csv', sep=';')
print(f"N={len(df)}")

# --- ОЗНАКИ ---
df['mortality']   = (df['Exitus lethalis']=='так').astype(int)
df['sex_male']    = (df['Стать']=='Ч').astype(int)
df['urgency']     = (df['Ургентне втручання']=='так').astype(int)
df['vent_long']   = (df['ШВЛ >24 год']=='так').astype(int)
df['mech_support']= (~df['Механічна підтримка, вид'].isin(['ні'])).astype(int)
df.loc[df['Механічна підтримка, вид'].isna(),'mech_support'] = 0
df['cpb_min']     = pd.to_numeric(df['Тривалість ШК, хв'], errors='coerce').fillna(0)
def pc(v):
    s=str(v) if not pd.isna(v) else ''
    try: return float(s)
    except: return 0
df['clamp_min']   = df['Тривалість перетиснення аорти, хв'].apply(pc)
def pb(v):
    s=str(v) if not pd.isna(v) else ''
    if s=='мінімальна': return 100
    try: return float(s)
    except: return 200
blood_col = [c for c in df.columns if 'крово' in c][0]
df['blood_ml'] = df[blood_col].apply(pb)

# Коморбідності
cm = df['Супутні захворювання'].fillna('').str.lower()
df['c_ag']    = cm.str.contains(r'аг\b|гіпертенз').astype(int)
df['c_dm']    = cm.str.contains(r'цд\b|діабет').astype(int)
df['c_copd']  = cm.str.contains(r'хозл|хобл').astype(int)
df['c_ckd']   = cm.str.contains(r'хнн|ниркова').astype(int)
df['c_af']    = cm.str.contains(r'\bфп\b|фібриляція').astype(int)
df['c_icmp']  = cm.str.contains(r'ікмп|кардіоміо').astype(int)
df['c_stroke']= cm.str.contains(r'гпмк|інсульт').astype(int)
df['charlson']= df['c_ag']+df['c_dm']*2+df['c_copd']+df['c_ckd']*2+df['c_af']+df['c_icmp']*2+df['c_stroke']*2
op = df['Операція'].fillna('').str.lower()
df['op_cabg'] = op.str.contains(r'акш|мкш').astype(int)
df['op_valve']= op.str.contains(r'пак|плмк|плтк|протез').astype(int)
df['op_cath'] = op.str.contains(r'квг|стент').astype(int)
df['op_comb'] = op.str.contains(r'\+').astype(int)
df['euro_p']  = df['Вік']*0.07+(1-df['sex_male'])*0.5+df['urgency']*5.5+df['c_ckd']*2+df['c_dm']*1.5+df['c_copd']*1.5+df['c_stroke']*2.5+df['c_icmp']*2+df['charlson']*0.5

FEATS = ['Вік','sex_male','urgency','charlson','c_ag','c_dm','c_copd','c_ckd','c_af','c_icmp','c_stroke','cpb_min','clamp_min','blood_ml','op_cabg','op_valve','op_cath','op_comb','euro_p']
LABELS= ['Вік','Стать(Ч)','Ургентність','Charlson','АГ','ЦД','ХОЗЛ','ХНН','ФП','ІКМП','ГПМК','ЧасШК','ЧасЗатиску','Крово.','АКШ','Клапан','КВГ','Комбін.','EuroSCORE-пр.']
X = df[FEATS].fillna(0).values
y = df['mortality'].values

# --- МОДЕЛІ (5-fold замість LOO для швидкості) ---
cv5 = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

rf  = RandomForestClassifier(n_estimators=200, max_depth=5, min_samples_leaf=2, class_weight='balanced', random_state=42)
lr  = LogisticRegression(C=0.1, max_iter=500, class_weight='balanced', solver='liblinear', random_state=42)

Xs = StandardScaler().fit_transform(X)

rf_p  = cross_val_predict(rf,  X,  y, cv=cv5, method='predict_proba')[:,1]
lr_p  = cross_val_predict(lr,  Xs, y, cv=cv5, method='predict_proba')[:,1]

eu_raw = df['euro_p'].values
eu_p   = (eu_raw - eu_raw.min())/(eu_raw.max()-eu_raw.min()+1e-9)
eu_p   = np.clip(eu_p, 0.01, 0.99)

auc_rf = roc_auc_score(y, rf_p)
auc_lr = roc_auc_score(y, lr_p)
auc_eu = roc_auc_score(y, eu_p)
print(f"RF AUC={auc_rf:.3f}  LR AUC={auc_lr:.3f}  Euro AUC={auc_eu:.3f}")

# Youden threshold
def youden(yt, yp):
    fpr,tpr,thr = roc_curve(yt,yp)
    return thr[np.argmax(tpr-fpr)]

thr_rf = youden(y, rf_p)
thr_lr = youden(y, lr_p)
thr_eu = youden(y, eu_p)

def metrics(yt, yp, thr, name):
    yc=(yp>=thr).astype(int)
    tn,fp,fn,tp=confusion_matrix(yt,yc).ravel()
    s=tp/(tp+fn+1e-9); q=tn/(tn+fp+1e-9)
    ppv=tp/(tp+fp+1e-9); npv=tn/(tn+fn+1e-9)
    return dict(Model=name,AUC=roc_auc_score(yt,yp),Sens=s,Spec=q,PPV=ppv,NPV=npv,
                Acc=(tp+tn)/len(yt),Brier=brier_score_loss(yt,yp),
                TP=int(tp),TN=int(tn),FP=int(fp),FN=int(fn),Thr=float(thr))

m_rf = metrics(y, rf_p, thr_rf, 'Digital Twin RF')
m_lr = metrics(y, lr_p, thr_lr, 'Logistic Regression')
m_eu = metrics(y, eu_p, thr_eu, 'EuroSCORE-проксі')

# Bootstrap CI (200 iter — швидко)
def bci(yt, yp, n=200):
    a=[]
    for _ in range(n):
        i=np.random.choice(len(yt),len(yt),True)
        if len(np.unique(yt[i]))<2: continue
        a.append(roc_auc_score(yt[i],yp[i]))
    return np.percentile(a,[2.5,97.5])

ci_rf = bci(y, rf_p)
ci_lr = bci(y, lr_p)
ci_eu = bci(y, eu_p)

# HL test
def hl(yt, yp, g=5):
    d=pd.DataFrame({'y':yt,'p':yp})
    d['g']=pd.qcut(d['p'],g,labels=False,duplicates='drop')
    h=0
    for grp in d['g'].unique():
        s=d[d['g']==grp]; o=s['y'].sum(); e=s['p'].sum(); n=len(s)
        if e>0: h+=(o-e)**2/e
        if n-e>0: h+=(n-o-(n-e))**2/(n-e)
    return h, 1-stats.chi2.cdf(h,g-2)

hl_rf,p_hl_rf = hl(y,rf_p)
hl_lr,p_hl_lr = hl(y,lr_p)

# Feature importance
rf.fit(X,y)
imp_df = pd.DataFrame({'Feature':LABELS,'Importance':rf.feature_importances_}).sort_values('Importance',ascending=False)

# Secondary
y_vent = df['vent_long'].values
rf_vent= cross_val_predict(rf, X, y_vent, cv=cv5, method='predict_proba')[:,1]
auc_vent = roc_auc_score(y_vent, rf_vent)
y_mech = df['mech_support'].values
auc_mech = None
if y_mech.sum()>=4:
    rf_mech= cross_val_predict(rf, X, y_mech, cv=cv5, method='predict_proba')[:,1]
    auc_mech = roc_auc_score(y_mech, rf_mech)

# Subgroups
def sg_auc(mask,name):
    if mask.sum()<4: return None
    return round(roc_auc_score(y[mask], rf_p[mask]),3)

sg = {
    'urgent':  sg_auc(df['urgency'].values==1, 'Ургентні'),
    'planned': sg_auc(df['urgency'].values==0, 'Планові'),
    'age70+':  sg_auc(df['Вік'].values>=70, 'Вік≥70'),
    'age_lt70':sg_auc(df['Вік'].values<70,  'Вік<70'),
    'vent':    sg_auc(df['vent_long'].values==1, 'ШВЛ>24год'),
}

# --- PRINT SUMMARY ---
print("\n========== VALIDATION RESULTS ==========")
for m,ci in [(m_rf,ci_rf),(m_lr,ci_lr),(m_eu,ci_eu)]:
    print(f"{m['Model']:25s}: AUC={m['AUC']:.3f} ({ci[0]:.3f}–{ci[1]:.3f})  Sens={m['Sens']:.2f}  Spec={m['Spec']:.2f}  PPV={m['PPV']:.2f}  NPV={m['NPV']:.2f}  Brier={m['Brier']:.3f}")
print(f"\nHL-test RF:  p={p_hl_rf:.3f}  ({'GOOD CAL' if p_hl_rf>0.05 else 'POOR CAL'})")
print(f"HL-test LR:  p={p_hl_lr:.3f}")
print(f"\nTop-3 features: {', '.join(imp_df.head(3)['Feature'].tolist())}")
print(f"Secondary: vent_long AUC={auc_vent:.3f}  mech_support AUC={auc_mech or 'N/A'}")
print(f"Subgroups: {sg}")

# --- SAVE JSON ---
res = {
    'digital_twin_rf': {**{k:float(v) if isinstance(v,(float,np.floating)) else v for k,v in m_rf.items()},
                         'AUC_CI_lo':float(ci_rf[0]),'AUC_CI_hi':float(ci_rf[1]),'HL_p':float(p_hl_rf)},
    'logistic_regression': {**{k:float(v) if isinstance(v,(float,np.floating)) else v for k,v in m_lr.items()},
                              'AUC_CI_lo':float(ci_lr[0]),'AUC_CI_hi':float(ci_lr[1])},
    'euro_proxy': {'AUC':float(m_eu['AUC']),'AUC_CI_lo':float(ci_eu[0]),'AUC_CI_hi':float(ci_eu[1])},
    'secondary': {'vent_long_AUC':float(auc_vent), 'mech_support_AUC':float(auc_mech) if auc_mech else None},
    'subgroups': sg,
    'feature_importance': imp_df.to_dict('records'),
    'cohort': {'n':45,'mortality_pct':float(y.mean()*100),'urgent_pct':float(df['urgency'].mean()*100)},
    'rf_probs': rf_p.tolist(), 'y': y.tolist(),
    'lr_probs': lr_p.tolist(), 'eu_probs': eu_p.tolist(),
    'vent_probs': rf_vent.tolist(), 'y_vent': y_vent.tolist(),
    'thr_rf': float(thr_rf), 'thr_lr': float(thr_lr),
    'age_survived': df[df['mortality']==0]['Вік'].tolist(),
    'age_deceased': df[df['mortality']==1]['Вік'].tolist(),
}
with open(f'{OUT}/val_results.json','w',encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("\n✅ val_results.json saved")
