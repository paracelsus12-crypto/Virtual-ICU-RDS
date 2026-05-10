import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score
import joblib
import json

np.random.seed(42)

print("🔬 Генерація навчальних даних для ICU Digital Twin v3.0 (ПРОСТОГО!)")
print("   P/F Ratio (PaO2/FiO2) вместо складної формули OI\n")

n_patients = 1000

data = {
    'age': np.random.normal(65, 10, n_patients).clip(30, 90).astype(int),
    'ejection_fraction': np.random.normal(50, 15, n_patients).clip(15, 80).astype(int),
    'creatinine': np.random.normal(100, 40, n_patients).clip(50, 300).astype(int),
    'hemoglobin': np.random.normal(130, 20, n_patients).clip(70, 180).astype(int),
    'glucose': np.random.normal(6.5, 2.5, n_patients).clip(3, 20).round(1),
    
    'diabetes': np.random.choice([0, 1], n_patients, p=[0.6, 0.4]),
    'hypertension': np.random.choice([0, 1], n_patients, p=[0.5, 0.5]),
    'ihd': np.random.choice([0, 1], n_patients, p=[0.4, 0.6]),
    'ckd_stage': np.random.choice([0, 1, 2, 3, 4], n_patients, p=[0.4, 0.2, 0.2, 0.15, 0.05]),
    
    'cpb_duration': np.random.normal(95, 25, n_patients).clip(40, 180).astype(int),
    'surgery_cabg': np.random.choice([0, 1], n_patients, p=[0.4, 0.6]),
    'surgery_valve': np.random.choice([0, 1], n_patients, p=[0.7, 0.3]),
    
    'pre_op_breathing': np.random.choice([0, 1, 2], n_patients, p=[0.6, 0.25, 0.15]),
    'pre_op_fio2': np.random.normal(35, 20, n_patients).clip(21, 100).astype(int),
    'pre_op_pao2': np.random.normal(85, 15, n_patients).clip(40, 150).astype(int),
    
    'post_op_breathing': np.random.choice([0, 1, 2], n_patients, p=[0.5, 0.35, 0.15]),
    'post_op_fio2': np.random.normal(40, 20, n_patients).clip(21, 100).astype(int),
    'post_op_pao2': np.random.normal(80, 18, n_patients).clip(40, 150).astype(int),
    
    'prbc_transfused': np.random.choice(range(0, 11), n_patients, p=[0.3, 0.2, 0.15, 0.1, 0.08, 0.06, 0.04, 0.03, 0.02, 0.01, 0.01]),
    'ffp_transfused': np.random.choice(range(0, 11), n_patients, p=[0.4, 0.15, 0.12, 0.1, 0.08, 0.06, 0.04, 0.03, 0.01, 0.005, 0.005]),
    
    'fev1': np.random.normal(75, 15, n_patients).clip(30, 100).astype(int),
    'smoking': np.random.choice([0, 1], n_patients, p=[0.6, 0.4]),
    'copd': np.random.choice([0, 1], n_patients, p=[0.8, 0.2]),
    'intubation_time': np.random.normal(8, 4, n_patients).clip(4, 24).astype(int),
}

df = pd.DataFrame(data)

# Розраховуємо P/F RATIO
df['pre_op_pf_ratio'] = (df['pre_op_pao2'] / (df['pre_op_fio2'] / 100)).round(0)
df['post_op_pf_ratio'] = (df['post_op_pao2'] / (df['post_op_fio2'] / 100)).round(0)
df['pf_change'] = ((df['post_op_pf_ratio'] - df['pre_op_pf_ratio']) / df['pre_op_pf_ratio'] * 100).round(1)
df['total_transfused'] = df['prbc_transfused'] + df['ffp_transfused']
df['transfusion_ratio'] = np.where(
    df['prbc_transfused'] > 0,
    (df['ffp_transfused'] / df['prbc_transfused']).round(2),
    0
)

print(f"✅ Згенеровано {n_patients} пацієнтів з розширеним набором параметрів\n")
print(f"Розподіл PRE-OP дихання:")
print(f"  - Самостійне (повітря): {(df['pre_op_breathing']==0).sum()} ({(df['pre_op_breathing']==0).mean()*100:.1f}%)")
print(f"  - Самостійне (кисень): {(df['pre_op_breathing']==1).sum()} ({(df['pre_op_breathing']==1).mean()*100:.1f}%)")
print(f"  - ШВЛ: {(df['pre_op_breathing']==2).sum()} ({(df['pre_op_breathing']==2).mean()*100:.1f}%)")
print(f"\nPRE-OP P/F Ratio: {df['pre_op_pf_ratio'].mean():.0f} ± {df['pre_op_pf_ratio'].std():.0f}")
print(f"POST-OP P/F Ratio: {df['post_op_pf_ratio'].mean():.0f} ± {df['post_op_pf_ratio'].std():.0f}")
print(f"Середнє переливання: {df['total_transfused'].mean():.1f} ± {df['total_transfused'].std():.1f} од\n")

print("Генерація цільових змінних (ускладнення)...\n")

# 1. Фібриляція передсердь (AF)
af_prob = (
    0.15 + (df['age'] > 65) * 0.15 + (df['age'] > 70) * 0.10 +
    (df['ejection_fraction'] < 45) * 0.20 + (df['hypertension'] == 1) * 0.10 +
    (df['diabetes'] == 1) * 0.08 + (df['surgery_cabg'] == 1) * 0.12 +
    (df['surgery_valve'] == 1) * 0.18 + (df['cpb_duration'] > 90) * 0.12 +
    np.random.normal(0, 0.05, n_patients)
).clip(0, 0.95)
df['af'] = (np.random.random(n_patients) < af_prob).astype(int)

# 2. Гостре пошкодження нирок (AKI)
aki_prob = (
    0.10 + (df['age'] > 65) * 0.10 + (df['creatinine'] > 120) * 0.15 +
    (df['creatinine'] > 150) * 0.20 + (df['ckd_stage'] >= 3) * 0.15 +
    (df['diabetes'] == 1) * 0.12 + (df['ejection_fraction'] < 40) * 0.10 +
    (df['cpb_duration'] > 90) * 0.10 + np.random.normal(0, 0.05, n_patients)
).clip(0, 0.90)
df['aki'] = (np.random.random(n_patients) < aki_prob).astype(int)

# 3. Низький серцевий викид (LCO)
lco_prob = (
    0.08 + (df['ejection_fraction'] < 40) * 0.25 + (df['ejection_fraction'] < 30) * 0.20 +
    (df['age'] > 70) * 0.08 + (df['diabetes'] == 1) * 0.07 +
    (df['cpb_duration'] > 120) * 0.15 + (df['surgery_valve'] == 1) * 0.10 +
    np.random.normal(0, 0.05, n_patients)
).clip(0, 0.85)
df['lco'] = (np.random.random(n_patients) < lco_prob).astype(int)

# 4. Кровотеча
bleeding_prob = (
    0.06 + (df['age'] > 70) * 0.05 + (df['hemoglobin'] < 120) * 0.08 +
    (df['cpb_duration'] > 120) * 0.10 + (df['ckd_stage'] >= 3) * 0.06 +
    (df['prbc_transfused'] > 5) * 0.15 +
    np.random.normal(0, 0.04, n_patients)
).clip(0, 0.80)
df['bleeding'] = (np.random.random(n_patients) < bleeding_prob).astype(int)

# 5. Інсульт
stroke_prob = (
    0.02 + (df['age'] > 70) * 0.05 + (df['age'] > 75) * 0.05 +
    (df['hypertension'] == 1) * 0.03 + (df['diabetes'] == 1) * 0.03 +
    (df['surgery_valve'] == 1) * 0.04 + np.random.normal(0, 0.02, n_patients)
).clip(0, 0.70)
df['stroke'] = (np.random.random(n_patients) < stroke_prob).astype(int)

# 6. ГОСТРА ДИХАЛЬНА НЕДОСТАТНІСТЬ (ARF) З P/F RATIO
arf_prob = (
    0.12 +
    # PRE-OP дихання
    (df['pre_op_breathing'] == 2) * 0.40 +
    (df['pre_op_breathing'] == 1) * 0.15 +
    (df['pre_op_pf_ratio'] < 300) * 0.25 +
    (df['pre_op_pf_ratio'] < 200) * 0.25 +
    # POST-OP динаміка
    (df['post_op_breathing'] == 2) * 0.35 +
    (df['pf_change'] > 30) * 0.20 +
    (df['post_op_pf_ratio'] < 250) * 0.15 +
    # ПЕРЕЛИВАННЯ (TRALI)
    (df['prbc_transfused'] > 5) * 0.20 +
    (df['total_transfused'] > 15) * 0.25 +
    (df['transfusion_ratio'] < 0.5) * 0.20 +
    # ДИХАЛЬНА ФУНКЦІЯ
    (df['age'] > 70) * 0.10 +
    (df['fev1'] < 50) * 0.18 +
    (df['copd'] == 1) * 0.25 +
    (df['smoking'] == 1) * 0.10 +
    (df['intubation_time'] > 12) * 0.15 +
    np.random.normal(0, 0.05, n_patients)
).clip(0, 0.95)

df['arf'] = (np.random.random(n_patients) < arf_prob).astype(int)

print(f"✅ Цільові змінні генеровані\n")
print(f"Розподіл ускладнень:")
print(f"  - AF: {df['af'].sum()} ({df['af'].mean()*100:.1f}%)")
print(f"  - AKI: {df['aki'].sum()} ({df['aki'].mean()*100:.1f}%)")
print(f"  - LCO: {df['lco'].sum()} ({df['lco'].mean()*100:.1f}%)")
print(f"  - Кровотеча: {df['bleeding'].sum()} ({df['bleeding'].mean()*100:.1f}%)")
print(f"  - Інсульт: {df['stroke'].sum()} ({df['stroke'].mean()*100:.1f}%)")
print(f"  - ARF: {df['arf'].sum()} ({df['arf'].mean()*100:.1f}%)")

df.to_csv('icu_training_data_v3.csv', index=False)
print("\n💾 Датасет збережено: icu_training_data_v3.csv")

feature_columns = [
    'age', 'ejection_fraction', 'creatinine', 'hemoglobin', 'glucose',
    'diabetes', 'hypertension', 'ihd', 'ckd_stage', 'cpb_duration',
    'surgery_cabg', 'surgery_valve',
    'pre_op_breathing', 'pre_op_fio2', 'pre_op_pao2', 'pre_op_pf_ratio',
    'post_op_breathing', 'post_op_fio2', 'post_op_pao2', 'post_op_pf_ratio', 'pf_change',
    'prbc_transfused', 'ffp_transfused', 'total_transfused', 'transfusion_ratio',
    'fev1', 'smoking', 'copd', 'intubation_time'
]

X = df[feature_columns]

models = {}
metrics = {}

print("\n🤖 Тренування ML моделей...\n")

for complication in ['af', 'aki', 'lco', 'bleeding', 'stroke', 'arf']:
    print(f"  Тренування моделі для {complication.upper()}...")
    
    y = df[complication]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=20,
        min_samples_leaf=10,
        random_state=42,
        class_weight='balanced'
    )
    
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    accuracy = accuracy_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)
    
    print(f"    ✅ Accuracy: {accuracy:.3f} | AUC: {auc:.3f}")
    
    model_path = f'model_{complication}.pkl'
    joblib.dump(model, model_path)
    
    models[complication] = model
    metrics[complication] = {'accuracy': accuracy, 'auc': auc}
    
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"    Топ-3 предиктори:")
    for idx, row in feature_importance.head(3).iterrows():
        print(f"      - {row['feature']}: {row['importance']:.3f}")
    
    print()

with open('model_metrics_v3.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print("=" * 80)
print("✅ ВСІ МОДЕЛІ НАТРЕНОВАНІ ТА ЗБЕРЕЖЕНІ!")
print("=" * 80)
print("\nФайли:")
print("  ✓ icu_training_data_v3.csv (датасет)")
print("  ✓ model_af.pkl")
print("  ✓ model_aki.pkl")
print("  ✓ model_lco.pkl")
print("  ✓ model_bleeding.pkl")
print("  ✓ model_stroke.pkl")
print("  ✓ model_arf.pkl (з P/F ratio + TRALI ризик!)")
print("  ✓ model_metrics_v3.json")
print("\n" + "=" * 80)
print("✨ V3.0 ГОТОВА! ПРОСТО, КЛІНІЧНО ВІРНО, ЕФЕКТИВНО!")
print("=" * 80)
