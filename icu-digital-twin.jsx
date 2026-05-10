import React, { useState } from 'react';
import { Heart, Activity, Droplet, Brain, AlertTriangle, CheckCircle, FileText, Printer } from 'lucide-react';

export default function ICUDigitalTwin() {
  const [patient, setPatient] = useState({
    age: 68,
    gender: 'male',
    weight: 82,
    height: 175,
    ejectionFraction: 42,
    creatinine: 125,
    hemoglobin: 138,
    glucose: 8.2,
    hba1c: 7.8,
    diabetes: true,
    hypertension: true,
    ihd: true,
    copd: false,
    ckdStage: 3,
    surgeryType: 'CABG',
    cabgCount: 3,
    cpbDuration: 90
  });

  const [results, setResults] = useState(null);
  const [activeTab, setActiveTab] = useState('input');

  // Функції для розрахунку ризиків (спрощені моделі на основі клінічних даних)
  const calculateAFRisk = (p) => {
    let risk = 20; // базовий ризик
    if (p.age > 65) risk += 15;
    if (p.age > 70) risk += 10;
    if (p.ejectionFraction < 45) risk += 20;
    if (p.ejectionFraction < 35) risk += 15;
    if (p.hypertension) risk += 10;
    if (p.diabetes) risk += 8;
    if (p.surgeryType === 'CABG') risk += 15;
    if (p.surgeryType === 'Valve') risk += 20;
    if (p.cpbDuration > 90) risk += 12;
    return Math.min(Math.round(risk), 95);
  };

  const calculateAKIRisk = (p) => {
    let risk = 15;
    if (p.age > 65) risk += 10;
    if (p.creatinine > 120) risk += 15;
    if (p.creatinine > 150) risk += 20;
    if (p.ckdStage >= 3) risk += 15;
    if (p.diabetes) risk += 12;
    if (p.ejectionFraction < 40) risk += 10;
    if (p.cpbDuration > 90) risk += 10;
    return Math.min(Math.round(risk), 95);
  };

  const calculateLCORisk = (p) => {
    let risk = 10;
    if (p.ejectionFraction < 40) risk += 25;
    if (p.ejectionFraction < 30) risk += 20;
    if (p.age > 70) risk += 8;
    if (p.diabetes) risk += 7;
    if (p.cpbDuration > 120) risk += 15;
    if (p.surgeryType === 'Valve') risk += 10;
    return Math.min(Math.round(risk), 90);
  };

  const calculateBleedingRisk = (p) => {
    let risk = 8;
    if (p.age > 70) risk += 5;
    if (p.hemoglobin < 120) risk += 8;
    if (p.weight < 60) risk += 7;
    if (p.surgeryType === 'Aorta') risk += 15;
    if (p.cpbDuration > 120) risk += 10;
    if (p.ckdStage >= 3) risk += 6;
    return Math.min(Math.round(risk), 85);
  };

  const calculateStrokeRisk = (p) => {
    let risk = 3;
    if (p.age > 70) risk += 5;
    if (p.age > 75) risk += 5;
    if (p.hypertension) risk += 3;
    if (p.diabetes) risk += 3;
    if (p.surgeryType === 'Valve') risk += 4;
    if (p.surgeryType === 'Aorta') risk += 8;
    return Math.min(Math.round(risk), 75);
  };

  const handleCalculate = () => {
    const afRisk = calculateAFRisk(patient);
    const akiRisk = calculateAKIRisk(patient);
    const lcoRisk = calculateLCORisk(patient);
    const bleedingRisk = calculateBleedingRisk(patient);
    const strokeRisk = calculateStrokeRisk(patient);

    setResults({
      af: afRisk,
      aki: akiRisk,
      lco: lcoRisk,
      bleeding: bleedingRisk,
      stroke: strokeRisk
    });
    setActiveTab('results');
  };

  const getRiskLevel = (risk) => {
    if (risk >= 60) return { level: 'Високий', color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-300', icon: '🔴' };
    if (risk >= 30) return { level: 'Помірний', color: 'text-yellow-600', bg: 'bg-yellow-50', border: 'border-yellow-300', icon: '🟡' };
    return { level: 'Низький', color: 'text-green-600', bg: 'bg-green-50', border: 'border-green-300', icon: '🟢' };
  };

  const getRecommendations = (type, risk) => {
    const level = getRiskLevel(risk);
    
    const recommendations = {
      af: {
        high: [
          'Аміодарон 200 мг per os x2 за 24 год до операції',
          'Продовжити бета-блокатор до операції',
          'ЕКГ моніторинг безперервний 72 години',
          'Контроль електролітів: K+ >4.0, Mg2+ >1.0 ммоль/л',
          'Уникати гіпотермії (<36°C)'
        ],
        medium: [
          'ЕКГ моніторинг 48 годин',
          'Контроль електролітів щодоби',
          'Продовжити бета-блокатор'
        ],
        low: ['Стандартний протокол', 'ЕКГ моніторинг 24 години']
      },
      aki: {
        high: [
          'Оптимізація перфузії: MAP ≥65 мм рт.ст., СІ >2.4 л/хв/м²',
          'Уникати нефротоксичних препаратів (НПЗП, аміноглікозіди)',
          'Моніторинг креатиніну кожні 12 годин',
          'Адекватна гідратація (уникати гіповолемії)',
          'Розглянути N-ацетилцистеїн 600 мг x2'
        ],
        medium: [
          'Моніторинг креатиніну щодоби',
          'Підтримка адекватної перфузії',
          'Уникати нефротоксинів'
        ],
        low: ['Стандартний моніторинг', 'Контроль креатиніну на 1, 3, 7 добу']
      },
      lco: {
        high: [
          'Норадреналін готовий (0.03-0.05 мкг/кг/хв)',
          'Адреналін готовий (0.02-0.05 мкг/кг/хв)',
          'Інвазивний моніторинг серцевого викиду',
          'Повільна індукція анестезії',
          'ІАВК готова (розглянути превентивну установку)',
          'ЕхоКГ інтраопераційна обов\'язкова'
        ],
        medium: [
          'Інотропна підтримка готова',
          'Моніторинг ScvO2',
          'ЕхоКГ за показаннями'
        ],
        low: ['Стандартний протокол', 'Інотропи готові']
      },
      bleeding: {
        high: [
          'Cell Saver обов\'язково',
          'Транексамова кислота: болюс 1г + інфузія 1г/год',
          'Тромбоеластографія/ROTEM',
          'Компоненти крові готові (ЕМ 4 дози, ТМ 4 дози, СЗП 4 дози)',
          'Хірургічна техніка: мінімізувати травматизацію'
        ],
        medium: [
          'Транексамова кислота 1г болюс',
          'Компоненти крові готові',
          'Cell Saver за показаннями'
        ],
        low: ['Стандартний протокол', 'Транексамова кислота 1г']
      },
      stroke: {
        high: [
          'ЕхоКГ аорти на атеросклероз',
          'No-touch техніка канюляції аорти',
          'Ретроградна перфузія мозку (за показаннями)',
          'Строгий контроль глікемії (6-10 ммоль/л)',
          'Неврологічний огляд щодоби 7 діб'
        ],
        medium: [
          'ЕхоКГ аорти',
          'Контроль глікемії',
          'Неврологічний огляд'
        ],
        low: ['Стандартний протокол']
      }
    };

    if (level.level === 'Високий') return recommendations[type].high;
    if (level.level === 'Помірний') return recommendations[type].medium;
    return recommendations[type].low;
  };

  const ComplicationCard = ({ icon: Icon, title, risk, type }) => {
    const riskData = getRiskLevel(risk);
    const recommendations = getRecommendations(type, risk);

    return (
      <div className={`border-2 ${riskData.border} rounded-lg p-4 ${riskData.bg} mb-4`}>
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-3">
            <Icon className={`${riskData.color} w-6 h-6`} />
            <div>
              <h3 className="font-bold text-lg text-gray-800">{title}</h3>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-2xl">{riskData.icon}</span>
                <span className={`font-bold text-xl ${riskData.color}`}>
                  {riskData.level} ризик: {risk}%
                </span>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-3 bg-white rounded p-3">
          <h4 className="font-semibold text-gray-700 mb-2">📋 Рекомендації:</h4>
          <ul className="space-y-1">
            {recommendations.map((rec, idx) => (
              <li key={idx} className="text-sm text-gray-700 flex items-start gap-2">
                <span className="text-green-600 mt-0.5">•</span>
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    );
  };

  const handlePrint = () => {
    window.print();
  };

  const calculateBMI = () => {
    const heightM = patient.height / 100;
    return (patient.weight / (heightM * heightM)).toFixed(1);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-indigo-900 flex items-center gap-3">
                <Heart className="w-8 h-8 text-red-500" />
                ICU Digital Twin
              </h1>
              <p className="text-gray-600 mt-1">Прогнозування післяопераційних ускладнень</p>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-500">Демо-версія v1.0</div>
              <div className="text-sm text-gray-500">БУС-18, 2026</div>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-lg mb-6">
          <div className="flex border-b">
            <button
              onClick={() => setActiveTab('input')}
              className={`flex-1 py-3 px-4 font-semibold transition-colors ${
                activeTab === 'input'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              📝 Введення даних
            </button>
            <button
              onClick={() => setActiveTab('results')}
              disabled={!results}
              className={`flex-1 py-3 px-4 font-semibold transition-colors ${
                activeTab === 'results'
                  ? 'bg-indigo-600 text-white'
                  : results
                  ? 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  : 'bg-gray-100 text-gray-400 cursor-not-allowed'
              }`}
            >
              📊 Результати прогнозу
            </button>
          </div>

          {/* Input Tab */}
          {activeTab === 'input' && (
            <div className="p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Demographics */}
                <div className="bg-blue-50 rounded-lg p-4">
                  <h3 className="font-bold text-lg text-indigo-900 mb-4">👤 Демографія</h3>
                  
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Вік (років)</label>
                      <input
                        type="number"
                        value={patient.age}
                        onChange={(e) => setPatient({...patient, age: parseInt(e.target.value) || 0})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-indigo-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Стать</label>
                      <div className="flex gap-4">
                        <label className="flex items-center">
                          <input
                            type="radio"
                            checked={patient.gender === 'male'}
                            onChange={() => setPatient({...patient, gender: 'male'})}
                            className="mr-2"
                          />
                          Чоловіча
                        </label>
                        <label className="flex items-center">
                          <input
                            type="radio"
                            checked={patient.gender === 'female'}
                            onChange={() => setPatient({...patient, gender: 'female'})}
                            className="mr-2"
                          />
                          Жіноча
                        </label>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Вага (кг)</label>
                        <input
                          type="number"
                          value={patient.weight}
                          onChange={(e) => setPatient({...patient, weight: parseInt(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-indigo-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Зріст (см)</label>
                        <input
                          type="number"
                          value={patient.height}
                          onChange={(e) => setPatient({...patient, height: parseInt(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-indigo-500"
                        />
                      </div>
                    </div>

                    <div className="bg-indigo-100 rounded p-2 text-sm">
                      <span className="font-semibold">ІМТ:</span> {calculateBMI()} кг/м²
                    </div>
                  </div>
                </div>

                {/* Clinical Data */}
                <div className="bg-green-50 rounded-lg p-4">
                  <h3 className="font-bold text-lg text-green-900 mb-4">🔬 Лабораторія та ЕхоКГ</h3>
                  
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Фракція викиду (%)</label>
                      <input
                        type="number"
                        value={patient.ejectionFraction}
                        onChange={(e) => setPatient({...patient, ejectionFraction: parseInt(e.target.value) || 0})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Креатинін (мкмоль/л)</label>
                      <input
                        type="number"
                        value={patient.creatinine}
                        onChange={(e) => setPatient({...patient, creatinine: parseInt(e.target.value) || 0})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Гемоглобін (г/л)</label>
                      <input
                        type="number"
                        value={patient.hemoglobin}
                        onChange={(e) => setPatient({...patient, hemoglobin: parseInt(e.target.value) || 0})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500"
                      />
                    </div>

                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Глюкоза (ммоль/л)</label>
                        <input
                          type="number"
                          step="0.1"
                          value={patient.glucose}
                          onChange={(e) => setPatient({...patient, glucose: parseFloat(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">HbA1c (%)</label>
                        <input
                          type="number"
                          step="0.1"
                          value={patient.hba1c}
                          onChange={(e) => setPatient({...patient, hba1c: parseFloat(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-green-500"
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Comorbidities */}
                <div className="bg-orange-50 rounded-lg p-4">
                  <h3 className="font-bold text-lg text-orange-900 mb-4">🏥 Супутні захворювання</h3>
                  
                  <div className="space-y-2">
                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={patient.diabetes}
                        onChange={(e) => setPatient({...patient, diabetes: e.target.checked})}
                        className="mr-2 w-4 h-4"
                      />
                      <span className="text-sm">Цукровий діабет 2 типу</span>
                    </label>

                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={patient.hypertension}
                        onChange={(e) => setPatient({...patient, hypertension: e.target.checked})}
                        className="mr-2 w-4 h-4"
                      />
                      <span className="text-sm">Артеріальна гіпертензія</span>
                    </label>

                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={patient.ihd}
                        onChange={(e) => setPatient({...patient, ihd: e.target.checked})}
                        className="mr-2 w-4 h-4"
                      />
                      <span className="text-sm">Ішемічна хвороба серця</span>
                    </label>

                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={patient.copd}
                        onChange={(e) => setPatient({...patient, copd: e.target.checked})}
                        className="mr-2 w-4 h-4"
                      />
                      <span className="text-sm">ХОЗЛ</span>
                    </label>

                    <div className="mt-3">
                      <label className="block text-sm font-medium text-gray-700 mb-1">ХХН стадія</label>
                      <select
                        value={patient.ckdStage}
                        onChange={(e) => setPatient({...patient, ckdStage: parseInt(e.target.value)})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-orange-500"
                      >
                        <option value={0}>Немає</option>
                        <option value={1}>1</option>
                        <option value={2}>2</option>
                        <option value={3}>3</option>
                        <option value={4}>4</option>
                        <option value={5}>5</option>
                      </select>
                    </div>
                  </div>
                </div>

                {/* Surgery */}
                <div className="bg-purple-50 rounded-lg p-4">
                  <h3 className="font-bold text-lg text-purple-900 mb-4">🔪 Операція</h3>
                  
                  <div className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Тип операції</label>
                      <select
                        value={patient.surgeryType}
                        onChange={(e) => setPatient({...patient, surgeryType: e.target.value})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-purple-500"
                      >
                        <option value="CABG">Аортокоронарне шунтування (АКШ)</option>
                        <option value="Valve">Заміна клапана</option>
                        <option value="Aorta">Операція на аорті</option>
                        <option value="Combined">Комбінована</option>
                        <option value="Other">Інше</option>
                      </select>
                    </div>

                    {patient.surgeryType === 'CABG' && (
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Кількість шунтів</label>
                        <input
                          type="number"
                          value={patient.cabgCount}
                          onChange={(e) => setPatient({...patient, cabgCount: parseInt(e.target.value) || 0})}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-purple-500"
                        />
                      </div>
                    )}

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Очікувана тривалість ШК (хв)
                      </label>
                      <input
                        type="number"
                        value={patient.cpbDuration}
                        onChange={(e) => setPatient({...patient, cpbDuration: parseInt(e.target.value) || 0})}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-purple-500"
                      />
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 flex justify-center">
                <button
                  onClick={handleCalculate}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 px-8 rounded-lg shadow-lg transition-colors flex items-center gap-2"
                >
                  <Activity className="w-5 h-5" />
                  Розрахувати ризики
                </button>
              </div>
            </div>
          )}

          {/* Results Tab */}
          {activeTab === 'results' && results && (
            <div className="p-6">
              <div className="flex justify-between items-center mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-indigo-900">
                    Прогноз ускладнень для пацієнта {patient.age} років
                  </h2>
                  <p className="text-gray-600 mt-1">
                    {patient.surgeryType === 'CABG' && `АКШ x${patient.cabgCount}`}
                    {patient.surgeryType === 'Valve' && 'Заміна клапана'}
                    {patient.surgeryType === 'Aorta' && 'Операція на аорті'}
                    {patient.surgeryType === 'Combined' && 'Комбінована операція'}
                    {patient.surgeryType === 'Other' && 'Кардіохірургічна операція'}
                  </p>
                </div>
                <button
                  onClick={handlePrint}
                  className="bg-gray-600 hover:bg-gray-700 text-white font-semibold py-2 px-4 rounded flex items-center gap-2"
                >
                  <Printer className="w-4 h-4" />
                  Друк
                </button>
              </div>

              <div className="space-y-4">
                <ComplicationCard
                  icon={Activity}
                  title="Фібриляція передсердь"
                  risk={results.af}
                  type="af"
                />

                <ComplicationCard
                  icon={Droplet}
                  title="Гостре пошкодження нирок (AKI)"
                  risk={results.aki}
                  type="aki"
                />

                <ComplicationCard
                  icon={Heart}
                  title="Низький серцевий викид"
                  risk={results.lco}
                  type="lco"
                />

                <ComplicationCard
                  icon={AlertTriangle}
                  title="Кровотеча (ревізія)"
                  risk={results.bleeding}
                  type="bleeding"
                />

                <ComplicationCard
                  icon={Brain}
                  title="Інсульт"
                  risk={results.stroke}
                  type="stroke"
                />
              </div>

              <div className="mt-6 bg-blue-50 border-2 border-blue-300 rounded-lg p-4">
                <h3 className="font-bold text-blue-900 mb-2">ℹ️ Важлива інформація</h3>
                <ul className="text-sm text-gray-700 space-y-1">
                  <li>• Цей прогноз базується на спрощеній моделі для демонстраційних цілей</li>
                  <li>• Завжди використовуйте клінічне мислення та індивідуальний підхід</li>
                  <li>• AI - це інструмент допомоги, не замінник лікаря</li>
                  <li>• Рекомендації базуються на актуальних клінічних настановах</li>
                  <li>• Для точнішого прогнозу потрібна повноцінна ML модель</li>
                </ul>
              </div>

              <div className="mt-4 text-center text-sm text-gray-500">
                <p>Digital Twin Demo v1.0 | БУС-18, 2026 | Професор Мазур А.П.</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
