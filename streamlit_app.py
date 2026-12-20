import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
from datetime import datetime
import os

st.set_page_config(page_title="ICU Digital Twin v3", page_icon="❤️", layout="wide")

# ── Дисклеймер ────────────────────────────────────────────
if 'disclaimer_accepted' not in st.session_state:
    st.session_state.disclaimer_accepted = False

if not st.session_state.disclaimer_accepted:
    st.markdown("""
    <style>
    .disclaimer-box {
        max-width: 680px;
        margin: 80px auto;
        background: #ffffff;
        border-radius: 16px;
        padding: 48px 48px 40px;
        box-shadow: 0 4px 32px rgba(0,0,0,0.10);
        text-align: center;
    }
    .disclaimer-icon { font-size: 56px; margin-bottom: 12px; }
    .disclaimer-title { font-size: 24px; font-weight: 700; color: #1E40AF; margin-bottom: 4px; }
    .disclaimer-sub { font-size: 14px; color: #6B7280; margin-bottom: 28px; }
    .disclaimer-warning {
        background: #FFFBEB;
        border: 1.5px solid #F59E0B;
        border-radius: 10px;
        padding: 18px 20px;
        margin-bottom: 24px;
        text-align: left;
    }
    .disclaimer-warning-title { font-weight: 700; color: #B45309; font-size: 15px; margin-bottom: 8px; }
    .disclaimer-warning p { color: #78350F; font-size: 13px; margin: 4px 0; line-height: 1.6; }
    .disclaimer-list {
        background: #F0F9FF;
        border: 1px solid #BAE6FD;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 28px;
        text-align: left;
    }
    .disclaimer-list p { color: #0C4A6E; font-size: 13px; margin: 4px 0; line-height: 1.8; }
    </style>
    <div class="disclaimer-box">
        <div class="disclaimer-icon">🏥</div>
        <div class="disclaimer-title">ICU Digital Twin v3.0</div>
        <div class="disclaimer-sub">Система підтримки прийняття клінічних рішень</div>
        <div class="disclaimer-warning">
            <div class="disclaimer-warning-title">⚠️ Тільки для наукових та освітніх цілей</div>
            <p>Ця програма є <strong>інструментом для наукових досліджень та навчання</strong> і не є медичним виробом.</p>
            <p>Результати розрахунків <strong>не можуть бути підставою</strong> для встановлення діагнозу, призначення або зміни лікування.</p>
            <p>Усі клінічні рішення приймаються виключно <strong>кваліфікованим медичним персоналом</strong> на підставі повної клінічної картини.</p>
        </div>
        <div class="disclaimer-list">
            <p>✅ Використовується для наукових досліджень</p>
            <p>✅ Призначено для навчання лікарів та студентів</p>
            <p>⚠️ Моделі навчені переважно на синтетичних даних і не пройшли зовнішньої валідації</p>
            <p>❌ Не є сертифікованим медичним виробом (МВ)</p>
            <p>❌ Не замінює клінічне судження лікаря</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        if st.button("✅ Я розумію — Продовжити", type="primary", use_container_width=True):
            st.session_state.disclaimer_accepted = True
            st.rerun()
    st.stop()

@st.cache_resource
def load_models():
    models = {}
    base_path = os.getcwd()
    try:
        models['af'] = joblib.load(os.path.join(base_path, 'model_af.pkl'))
        models['aki'] = joblib.load(os.path.join(base_path, 'model_aki.pkl'))
        models['lco'] = joblib.load(os.path.join(base_path, 'model_lco.pkl'))
        models['bleeding'] = joblib.load(os.path.join(base_path, 'model_bleeding.pkl'))
        models['stroke'] = joblib.load(os.path.join(base_path, 'model_stroke.pkl'))
        models['arf'] = joblib.load(os.path.join(base_path, 'model_arf.pkl'))
        return models
    except Exception as e:
        st.error(f"Помилка завантаження моделей: {e}")
        return None

models = load_models()

st.markdown('<h1 style="text-align:center; color:#1E40AF;">❤️ ICU Digital Twin v3.0</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align:center; color:#6B7280;">Прогнозування ARF з P/F ratio (Horovitz Index) + TRALI</p>', unsafe_allow_html=True)
st.markdown("---")

with st.sidebar:
    st.info("""
    **v3.0 — СПРОЩЕНА ВЕРСІЯ**
    - ✅ P/F Ratio замість OI
    - ✅ PRE/POST-OP оксигенація
    - ✅ TRALI ризик від переливання
    - ✅ Просто і клінічно вірно!
    """)
    st.caption("Demo v3.0 | БУС-18, 2026")

tab1, tab2, tab3 = st.tabs(["📝 Введення даних", "📊 Результати", "ℹ️ Інформація"])

with tab1:
    st.markdown("### 👤 Дані пацієнта")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### Демографія")
        age = st.number_input("Вік", 18, 100, 68, 1)
        weight = st.number_input("Вага (кг)", 40, 200, 82, 1)
        height = st.number_input("Зріст (см)", 140, 220, 175, 1)
        bmi = weight / ((height/100) ** 2)
        st.metric("ІМТ", f"{bmi:.1f}")

    with col2:
        st.markdown("#### Лабораторія")
        ejection_fraction = st.slider("ФВ (%)", 15, 80, 42, 1)
        creatinine = st.number_input("Креатинін", 40, 500, 125, 5)
        hemoglobin = st.number_input("Гемоглобін (г/л)", 60, 200, 138, 5)
        glucose = st.number_input("Глюкоза (ммоль/л)", 3.0, 20.0, 8.2, 0.1)

    with col3:
        st.markdown("#### Коморбідності")
        diabetes = st.checkbox("Діабет", False)
        hypertension = st.checkbox("АГ", True)
        ihd = st.checkbox("ІХС", True)
        ckd_stage = st.select_slider("ХХН стадія", [0, 1, 2, 3, 4, 5], 3)

    col4, col5 = st.columns(2)
    with col4:
        st.markdown("#### Операція")
        surgery_type = st.selectbox("Тип", ["АКШ", "Заміна клапана", "Аорта"])
        cpb_duration = st.number_input("Тривалість ШК (хв)", 30, 300, 90, 5)

    with col5:
        st.markdown("#### Дихальна функція")
        fev1 = st.slider("FEV1 (%)", 30, 100, 75, 1)
        smoking = st.checkbox("Куріння", False)
        copd = st.checkbox("ХОЗЛ", False)
        intubation_time = st.number_input("Очік. інтубація (год)", 4, 24, 8, 1)

    st.markdown("---")
    st.markdown("#### 🫁 PRE-OP ОКСИГЕНАЦІЯ (ПЕРЕД ОПЕРАЦІЄЮ)")

    col_pre1, col_pre2, col_pre3 = st.columns(3)

    with col_pre1:
        pre_op_breathing = st.radio("Тип дихання",
                                    ["Самостійне (повітря)", "Самостійне (кисень)", "ШВЛ"],
                                    index=0, horizontal=False)
        pre_op_breathing_val = {"Самостійне (повітря)": 0, "Самостійне (кисень)": 1, "ШВЛ": 2}[pre_op_breathing]

        if pre_op_breathing_val > 0:
            pre_op_fio2 = st.slider("PRE-OP FiO2 (%)", 21, 100, 40)
            pre_op_pao2 = st.number_input("PRE-OP PaO2 (мм рт.ст.)", 40, 150, 85)
        else:
            pre_op_fio2 = 21
            pre_op_pao2 = 95

    with col_pre2:
        pre_op_pf = round(pre_op_pao2 / (pre_op_fio2 / 100), 0) if pre_op_fio2 > 0 else 0

        if pre_op_pf > 400:
            pf_risk = "🟢 Нормально"
        elif pre_op_pf > 300:
            pf_risk = "🟡 Помірна дисфункція"
        elif pre_op_pf > 200:
            pf_risk = "🟠 ARDS помірний"
        else:
            pf_risk = "🔴 ARDS важкий"

        st.metric("PRE-OP P/F Ratio", f"{pre_op_pf:.0f}", pf_risk)

    with col_pre3:
        if pre_op_breathing_val == 2:
            st.warning("⚠️ Пацієнт вже на ШВЛ! Високий ризик ARF!")
        else:
            st.empty()

    st.markdown("---")
    st.markdown("#### 🫁 POST-OP ОКСИГЕНАЦІЯ (ПІСЛЯ ОПЕРАЦІЇ)")

    col_post1, col_post2, col_post3 = st.columns(3)

    with col_post1:
        post_op_breathing = st.radio("Тип дихання",
                                     ["Самостійне (повітря)", "Самостійне (кисень)", "ШВЛ"],
                                     index=0, horizontal=False, key="post")
        post_op_breathing_val = {"Самостійне (повітря)": 0, "Самостійне (кисень)": 1, "ШВЛ": 2}[post_op_breathing]

        if post_op_breathing_val > 0:
            post_op_fio2 = st.slider("POST-OP FiO2 (%)", 21, 100, 40, key="post_fio2")
            post_op_pao2 = st.number_input("POST-OP PaO2 (мм рт.ст.)", 40, 150, 80, key="post_pao2")
        else:
            post_op_fio2 = 21
            post_op_pao2 = 95

    with col_post2:
        post_op_pf = round(post_op_pao2 / (post_op_fio2 / 100), 0) if post_op_fio2 > 0 else 0
        pf_change = round((pre_op_pf - post_op_pf) / pre_op_pf * 100, 0) if pre_op_pf > 0 else 0

        st.metric("POST-OP P/F Ratio", f"{post_op_pf:.0f}")
        st.metric("P/F Change", f"{pf_change:+.0f}%",
                  "🟢 Покращення" if pf_change < -20 else "🔴 Гіршення" if pf_change > 20 else "🟡 Стабільно")

    with col_post3:
        if post_op_breathing_val == 2:
            st.warning("⚠️ Все ще на ШВЛ! Ризик ARF!")

    st.markdown("---")
    st.markdown("#### 🩸 ПЕРЕЛИВАННЯ КРОВІ (TRALI РИЗИК)")

    col_trans1, col_trans2 = st.columns(2)

    with col_trans1:
        prbc = st.number_input("PRBC (одиниці)", 0, 20, 0, 1)
        ffp = st.number_input("FFP (одиниці)", 0, 30, 0, 1)

    with col_trans2:
        total_trans = prbc + ffp
        trans_ratio = ffp / prbc if prbc > 0 else 0

        st.metric("Всього переливань", f"{total_trans} од",
                  "🔴 Масивне" if total_trans > 15 else "🟠 Значне" if total_trans > 5 else "🟢 Помірне")
        st.metric("FFP/PRBC", f"{trans_ratio:.2f}" if prbc > 0 else "—")

    if prbc > 5 or total_trans > 15:
        st.error("🔴 TRALI РИЗИК! Масивне переливання!")

    calculate_button = st.button("🚀 Розрахувати ризики", type="primary", use_container_width=True)

with tab2:
    if models and calculate_button:
        surgery_cabg = 1 if "АКШ" in surgery_type else 0
        surgery_valve = 1 if "Заміна" in surgery_type else 0

        patient_data = pd.DataFrame({
            'age': [age], 'ejection_fraction': [ejection_fraction], 'creatinine': [creatinine],
            'hemoglobin': [hemoglobin], 'glucose': [glucose],
            'diabetes': [int(diabetes)], 'hypertension': [int(hypertension)], 'ihd': [int(ihd)],
            'ckd_stage': [ckd_stage], 'cpb_duration': [cpb_duration],
            'surgery_cabg': [surgery_cabg], 'surgery_valve': [surgery_valve],
            'pre_op_breathing': [pre_op_breathing_val], 'pre_op_fio2': [pre_op_fio2], 'pre_op_pao2': [pre_op_pao2],
            'pre_op_pf_ratio': [pre_op_pf],
            'post_op_breathing': [post_op_breathing_val], 'post_op_fio2': [post_op_fio2], 'post_op_pao2': [post_op_pao2],
            'post_op_pf_ratio': [post_op_pf], 'pf_change': [pf_change],
            'prbc_transfused': [prbc], 'ffp_transfused': [ffp], 'total_transfused': [total_trans],
            'transfusion_ratio': [trans_ratio],
            'fev1': [fev1], 'smoking': [int(smoking)], 'copd': [int(copd)], 'intubation_time': [intubation_time]
        })

        predictions = {}
        for comp, model in models.items():
            if comp == 'arf':
                arf_data = pd.DataFrame({
                    'pf_icu':   [post_op_pf],
                    'pao2_icu': [post_op_pao2],
                    'peep_icu': [4],
                    'mv_hours': [intubation_time],
                    'age':      [age],
                })
                proba = model.predict_proba(arf_data.values)[0][1] * 100
            else:
                proba = model.predict_proba(patient_data)[0][1] * 100
            predictions[comp] = proba

        def get_risk(risk):
            if risk >= 60: return "🔴 Високий ризик", "#DC2626"
            if risk >= 30: return "🟡 Помірний ризик", "#F59E0B"
            return "🟢 Низький ризик", "#10B981"

        complications = {
            'af': '⚡ Фібриляція передсердь',
            'aki': '💧 Гостре пошкодження нирок',
            'lco': '💔 Низький серцевий викид',
            'bleeding': '🩸 Кровотеча',
            'stroke': '🧠 Інсульт',
            'arf': '🫁 Гостра дихальна недостатність'
        }

        for comp_id, comp_name in complications.items():
            risk = predictions[comp_id]
            risk_text, risk_color = get_risk(risk)

            col_a, col_b = st.columns([2, 3])

            with col_a:
                st.markdown(f"### {comp_name}")
                st.markdown(f"<h2 style='color:{risk_color}; margin:0;'>{risk_text}: {risk:.0f}%</h2>", unsafe_allow_html=True)

                fig = go.Figure(go.Indicator(
                    mode="gauge+number", value=risk,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Ризик"},
                    gauge={'axis': {'range': [0, 100]},
                           'bar': {'color': risk_color},
                           'steps': [
                               {'range': [0, 30], 'color': "#D1FAE5"},
                               {'range': [30, 60], 'color': "#FEF3C7"},
                               {'range': [60, 100], 'color': "#FEE2E2"}
                           ]}
                ))
                fig.update_layout(height=200, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig, use_container_width=True)

            with col_b:
                st.markdown("#### Рекомендації:")
                if comp_id == 'arf':
                    if risk >= 60:
                        st.markdown("- CPAP/BiPAP профілактично\n- Ранна мобілізація\n- Контроль P/F ratio\n- Оптимізація гемодинаміки\n- Моніторинг TRALI ризику")
                    elif risk >= 30:
                        st.markdown("- Спостереження за дихальною функцією\n- Готовність до неін. вентиляції\n- Контроль переливання")
                    else:
                        st.markdown("- Стандартна профілактика\n- Плановий моніторинг")
            st.markdown("")

with tab3:
    st.markdown("### ℹ️ Про v3.0")
    st.markdown("""
    **Спрощена архітектура з P/F Ratio (Horovitz Index)**

    ✅ **P/F Ratio = PaO2 / FiO2** — простіше ніж OI!

    **Класифікація:**
    - P/F > 400: Нормально
    - P/F 300-400: Помірна дисфункція
    - P/F 200-300: ARDS помірний
    - P/F < 200: ARDS важкий

    **ARF предиктори:**
    - Вже на ШВЛ ДО операції
    - P/F ratio < 300
    - P/F гіршала > 30%
    - TRALI від масивного переливання (>5 PRBC)
    - COPD та низька FEV1
    """)

st.markdown("---")
st.caption("ICU Digital Twin v3.0 | ПРОСТО І КЛІНІЧНО! | БУС-18, 2026")
