@echo off
REM ============================================================================
REM  ЗАПУСК DIGITAL TWIN ICU НА WINDOWS
REM  Digital Twin for Postoperative Complications Prediction
REM  Автор: Професор Andriy Petrovych Mazur, НІСХ ім. М.М. Амосова
REM  БУС-18 Майстер-клас, 2026
REM ============================================================================

echo.
echo ============================================================================
echo  DIGITAL TWIN ICU - УСТАНОВКА ТА ЗАПУСК
echo ============================================================================
echo.
echo  Цей скрипт автоматично:
echo  1. Установить необхідні Python пакети
echo  2. Запустить Streamlit Web додаток
echo  3. Відкриє браузер на http://localhost:8501
echo.
echo ============================================================================
echo.

REM Крок 1: Перевірити наявність Python
echo [КРОК 1] Перевірка наявності Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ПОМИЛКА! Python не встановлений!
    echo.
    echo Будь ласка, установіть Python з https://www.python.org/downloads/
    echo Під час установки ОБОВ'ЯЗКОВО виберіть "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo   ✓ Знайдено: %PYTHON_VERSION%
echo.

REM Крок 2: Установити необхідні пакети
echo [КРОК 2] Установка необхідних пакетів Python...
echo   - streamlit
echo   - scikit-learn
echo   - joblib
echo   - plotly
echo   - pandas
echo   - numpy
echo.

python -m pip install --upgrade pip >nul 2>&1

python -m pip install streamlit scikit-learn joblib plotly pandas numpy
if errorlevel 1 (
    echo.
    echo ПОМИЛКА при установці пакетів!
    echo.
    echo Спробуйте запустити PowerShell від адміністратора і виконайте:
    echo   python -m pip install --user streamlit scikit-learn joblib plotly pandas numpy
    echo.
    pause
    exit /b 1
)

echo   ✓ Всі пакети успішно встановлені!
echo.

REM Крок 3: Перевірити наявність файлів моделей
echo [КРОК 3] Перевірка наявності файлів моделей...

if not exist "streamlit_app.py" (
    echo ПОМИЛКА! Файл streamlit_app.py не знайдено!
    echo.
    echo Переконайтесь, що всі файли знаходяться в одній папці:
    echo   - streamlit_app.py
    echo   - model_af.pkl
    echo   - model_aki.pkl
    echo   - model_lco.pkl
    echo   - model_bleeding.pkl
    echo   - model_stroke.pkl
    echo   - icu_training_data.csv
    echo.
    pause
    exit /b 1
)

echo   ✓ Файл streamlit_app.py знайдено
echo.

for %%f in (model_af.pkl model_aki.pkl model_lco.pkl model_bleeding.pkl model_stroke.pkl) do (
    if exist "%%f" (
        echo   ✓ Знайдено: %%f
    ) else (
        echo   ⚠ УВАГА: %%f не знайдено!
    )
)
echo.

REM Крок 4: Запустити Streamlit
echo [КРОК 4] Запуск Streamlit Web додатку...
echo.
echo ============================================================================
echo.
echo   🚀 Додаток запускається!
echo.
echo   Браузер автоматично відкриється на: http://localhost:8501
echo.
echo   Якщо браузер не відкрився, перейдіть на: http://localhost:8501
echo.
echo   Для зупинки додатку натисніть: Ctrl + C
echo.
echo ============================================================================
echo.

REM Запустити додаток
python -m streamlit run streamlit_app.py

REM Якщо скрипт завершився з помилкою
if errorlevel 1 (
    echo.
    echo ПОМИЛКА при запуску додатку!
    echo.
    echo Спробуйте запустити вручну в PowerShell:
    echo   cd C:\path\to\digital_twin_icu
    echo   python -m streamlit run streamlit_app.py
    echo.
    pause
)
