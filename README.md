# 🏥 Digital Twin ICU

> A machine learning–based digital twin system for predicting postoperative complications in cardiac surgery intensive care patients.

---

## What is this?

This project builds a **digital twin** of a cardiac ICU patient — a computational model that simulates patient physiology and predicts the risk of life-threatening complications after cardiac surgery, including:

| Complication | Abbreviation |
|---|---|
| Acute Heart Failure | AHF |
| Acute Kidney Injury | AKI |
| Acute Respiratory Failure | ARF |
| Low Cardiac Output Syndrome | LCO |
| Atrial Fibrillation | AF |
| Stroke | Stroke |
| Bleeding | Bleeding |

The system is trained on real ICU data and outputs individual risk scores for each complication, enabling early clinical decision support.

---

## For Clinicians

You do **not** need to understand the code to use this system. The application runs in your browser via a Streamlit interface.

**What it does:**
- Accepts patient parameters (hemodynamics, labs, ventilation)
- Outputs real-time risk scores for 7 complications
- Displays validation dashboards and statistical reports

**What it does NOT do:**
- It does not make treatment decisions
- It is a decision-support tool, not a diagnostic device

---

## For Developers

### Project Structure

```
Digital_Twin_ICU/
│
├── streamlit_app.py                  # Main web application (Streamlit UI)
├── train_models.py                   # Model training pipeline
├── AHF_run_validation.py             # AHF model validation script
│
├── model_af.pkl                      # Trained model: Atrial Fibrillation
├── model_aki.pkl                     # Trained model: Acute Kidney Injury
├── model_arf.pkl                     # Trained model: Acute Respiratory Failure
├── model_bleeding.pkl                # Trained model: Bleeding
├── model_lco.pkl                     # Trained model: Low Cardiac Output
├── model_stroke.pkl                  # Trained model: Stroke
│
├── model_metrics.json                # Performance metrics (primary)
├── model_metrics_v3.json             # Performance metrics (v3)
├── model_metrics_with_respiratory.json
│
├── icu_training_data.csv             # Training dataset (primary)
├── icu_training_data_v3.csv
├── icu_training_data_with_respiratory.csv
│
├── AHF_Nov.csv / AHF_Nov_UTF-8.csv   # AHF validation data (November)
├── Resp_Nov_1.csv / Resp_Nov_1_utf8.csv
├── cases.csv                         # Case-level data
│
├── AHF_val_results.json              # AHF validation results
├── AHF_Statistical_Analysis.png     # Statistical analysis chart
├── AHF_validation_dashboard.png     # Validation dashboard image
│
├── Correct_Analysis_Report_n80.md    # Analysis report (n=80)
├── Correct_Statistical_Analysis_n80.xlsx
├── AHF_Statistical_Report.docx
├── AHF_Validation_Report.docx
├── Digital_Twin_Validation_Report.docx
│
├── icu-digital-twin.jsx              # React UI component
├── ЗАПУСК_Digital_Twin_на_Windows.bat  # Windows launcher script
└── Temp_1/                           # Temporary Excel files
```

### Tech Stack

- **Python** — core language
- **Streamlit** — web UI
- **scikit-learn** — ML models
- **pandas / numpy** — data processing
- **React (JSX)** — frontend component

### Installation

```bash
# Clone the repository
git clone https://github.com/paracelsus12-crypto/digital-twin-rds.git
cd digital-twin-rds

# Install dependencies
pip install streamlit scikit-learn pandas numpy joblib

# Run the app
streamlit run streamlit_app.py
```

**On Windows** — double-click `ЗАПУСК_Digital_Twin_на_Windows.bat`

### Retrain Models

```bash
python train_models.py
```

### Run AHF Validation

```bash
python AHF_run_validation.py
```

---

## Model Performance

Performance metrics are stored in `model_metrics.json`. Key metrics include AUC-ROC per complication. See `Digital_Twin_Validation_Report.docx` and `AHF_Validation_Report.docx` for full statistical analysis.

---

## Data

Training data is based on retrospective cardiac surgery ICU cases. Data files are included for reproducibility. Patient data has been anonymized.

---

## Author

**paracelsus12-crypto**  
[github.com/paracelsus12-crypto](https://github.com/paracelsus12-crypto)

---

## License

This project is provided for research and educational purposes.  
Clinical use requires independent validation and regulatory compliance.
