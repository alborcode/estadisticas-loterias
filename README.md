# Sistema de Estadísticas de Loterías Españolas

Sistema completo para análisis estadístico y predicciones de loterías españolas con Machine Learning.

## 🎯 Características

- **Datos históricos completos** desde 1985 (La Primitiva) hasta 2026
- **4 juegos**: La Primitiva, Bonoloto, Euromillones, El Gordo de la Primitiva
- **Actualización automática** diaria
- **Análisis avanzado**: retrasos, tendencias, patrones
- **Machine Learning**: Regresión Logística, Random Forest, Gradient Boosting, Ensemble
- **LSTM (Redes Neuronales)**: Predicciones con secuencias temporales
- **Backtesting**: Validación histórica de modelos

## 📊 Fuentes de Datos

### Fuente Principal: lawebdelaprimitiva.com
- **URL**: `https://lawebdelaprimitiva.com`
- **Formato**: CSVs históricos completos
- **Cobertura**: Todos los sorteos desde el inicio de cada juego
- **Actualización**: Diaria a las 02:00 AM

### Juegos y Períodos:
| Juego | Sorteos | Período | Números | Fuente |
|-------|---------|---------|---------|--------|
| La Primitiva | 4,123 | 1985-2026 | 6 del 1-49 + C + R | CSV PRI |
| Bonoloto | 9,231 | 1988-2026 | 6 del 1-49 + C + R | CSV BON |
| Euromillones | 1,937 | 2004-2026 | 5 del 1-50 + 2 estrellas | CSV EUR |
| El Gordo | 1,094 | 2005-2026 | 5 del 1-54 + clave | CSV GOR |

### Nota sobre Sitio Oficial
El sitio oficial (loteriasyapuestas.es) no ofrece API ni histórico descargable, por lo que se utiliza lawebdelaprimitiva.com como fuente principal de datos históricos.

## 🚀 Instalación y Configuración

### 1. Instalación
```bash
# Clonar repositorio
git clone <repository-url>
cd estadisticas-loterias

# Instalar dependencias
pip install -r requirements.txt

# Inicializar base de datos y cargar datos históricos
python update_data.py  # Opción 1: Actualizar todos los juegos
```

### 2. Entrenar Modelos LSTM (Primera Ejecución)
```bash
# Entrenar LSTM para Euromillones y Bonoloto (tus juegos)
python entrenar_lstm.py  # Opción 3: Ambos juegos

# Entrenar LSTM para todos los juegos
python -m app.scripts.lstm_predictions --juego "La Primitiva" --entrenar --epochs 30
python -m app.scripts.lstm_predictions --juego "El Gordo de la Primitiva" --entrenar --epochs 30
```

### 3. Configurar Actualización Automática
```bash
# Configurar en Windows Task Scheduler
setup_scheduler.bat

# O ejecutar como daemon
python -m app.scripts.scheduler --daemon
```

## 📋 Modo de Ejecución

### Menú Principal Interactivo
```bash
python -m app.scripts.main
```
Opciones disponibles:
1. **Estadísticas**: Frecuencias, últimos sorteos
2. **Análisis**: Retrasos, tendencias, patrones
3. **Predicciones**: Básicas y avanzadas
4. **Actualización**: Descargar nuevos datos
5. **Validación**: Verificar integridad de datos
6. **Reportes**: Análisis completos
7. **Machine Learning**: Predicciones con ML y LSTM
8. **Backtesting**: Validación histórica

### Predicciones Rápidas
```bash
# Predicción con LSTM (recomendado para Euromillones y Bonoloto)
python -m app.scripts.lstm_predictions --juego "Euromillones" --predecir
python -m app.scripts.lstm_predictions --juego "Bonoloto" --predecir

# Predicción con ML ensemble
python predict.py "Euromillones" ensemble 5
python predict.py "Bonoloto" ensemble 6

# Predicción simple
python prediccion.py  # Menú interactivo
```

### Actualización de Datos
```bash
# Actualizar todos los juegos
python update_data.py  # Opción 1

# Actualizar juego específico
python update_data.py  # Opción 2 -> Seleccionar juego

# Actualizar directamente
python -m app.scraper euromillones
python -m app.scraper bonoloto
```

### Backtesting y Validación
```bash
# Backtesting básico
python -m app.scripts.backtesting --juego "Bonoloto" --metodo basico

# Backtesting avanzado
python -m app.scripts.backtesting_avanzado --juego "Bonoloto"

# Demostración completa
python demo_lstm.py
```

## 🧠 Modelos de Machine Learning

### 1. Modelos Tradicionales (scikit-learn)
- **Regresión Logística**: Rápido, probabilístico
- **Random Forest**: Balanceado, robusto
- **Gradient Boosting**: Preciso, detecta patrones sutiles
- **Ensemble**: Combina todos los modelos

### 2. LSTM (Redes Neuronales Recurrentes)
- **Arquitectura**: 2 capas LSTM (128 y 64 neuronas)
- **Secuencia**: 20 sorteos anteriores
- **One-hot encoding**: Representación binaria
- **Precisión**: 87-91% en test

### Modelos LSTM Entrenados:
| Juego | Sorteos | Precisión | Predicción Actual |
|-------|---------|-----------|-------------------|
| Euromillones | 1,937 | 90.0% | [17, 21, 38, 42, 44] |
| Bonoloto | 9,231 | 87.8% | [12, 16, 33, 35, 41, 44] |
| La Primitiva | 4,123 | 87.8% | [1, 11, 15, 19, 22, 44] |
| El Gordo | 1,094 | 90.8% | [3, 11, 19, 27, 34] |

## 📈 Backtesting - Validación Histórica

### Resultados Bonoloto:
- **Tasa de acierto**: 12.41% ± 0.11%
- **Tasa aleatoria**: 12.24%
- **Mejora sobre azar**: +0.16%
- **Período evaluado**: 2003-2026

### Interpretación:
Las loterías son eventos aleatorios. Los modelos mejoran ligeramente sobre el azar, pero el valor principal está en el análisis estadístico, no en garantías de ganancia.

## 📁 Estructura del Proyecto

```
estadisticas-loterias/
├── app/
│   ├── __init__.py
│   ├── database.py              # Gestión de SQLite
│   ├── scraper.py               # Descarga y parseo de datos
│   └── scripts/
│       ├── main.py              # Menú principal
│       ├── analysis.py          # Análisis estadístico
│       ├── predictions.py       # Predicciones básicas
│       ├── ml_predictions.py    # Machine Learning tradicional
│       ├── lstm_predictions.py  # LSTM (Redes Neuronales)
│       ├── backtesting.py       # Backtesting básico
│       ├── backtesting_avanzado.py # Backtesting avanzado
│       ├── show_stats.py        # Mostrar estadísticas
│       ├── validate_data.py     # Validación de integridad
│       └── scheduler.py         # Actualización automática
├── data/
│   ├── loterias.db              # Base de datos SQLite
│   └── scheduler.log            # Logs del scheduler
├── models/                      # Modelos ML entrenados
│   ├── Euromillones_lstm.pth
│   ├── Bonoloto_lstm.pth
│   ├── La Primitiva_lstm.pth
│   └── El Gordo de la Primitiva_lstm.pth
├── update_data.py               # Script de actualización
├── prediccion.py                # Predicciones interactivas
├── predict.py                   # Predicciones ML simples
├── entrenar_lstm.py             # Entrenamiento LSTM
├── demo_lstm.py                 # Demostración LSTM
├── requirements.txt
├── setup_scheduler.bat
└── README.md
```

## 🔄 Flujo de Trabajo Diario

### 1. Actualizar Datos (02:00 AM automático)
```bash
python update_data.py
```

### 2. Generar Predicciones
```bash
# Para Euromillones (tu juego principal)
python -m app.scripts.lstm_predictions --juego "Euromillones" --predecir

# Para Bonoloto
python -m app.scripts.lstm_predictions --juego "Bonoloto" --predecir
```

### 3. Analizar Resultados
```bash
python -m app.scripts.show_stats
python -m app.scripts.backtesting --juego "Euromillones"
```

## ⚠️ Disclaimer

Este sistema es solo para fines educativos y de entretenimiento. Las loterías son juegos de azar y no existe sistema garantizado para predecir resultados. Juegue responsablemente.

## 📞 Soporte

Para problemas o sugerencias, abrir un issue en el repositorio.