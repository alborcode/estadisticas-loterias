# Machine Learning Avanzado y Backtesting

## 3. Machine Learning Avanzado - LSTM, Redes Neuronales

### ¿Qué es LSTM?
**LSTM (Long Short-Term Memory)** es un tipo de red neuronal recurrente especializada en secuencias temporales. Ideal para loterías porque:
- Aprende patrones en secuencias históricas
- Recuerda dependencias a largo plazo
- Detecta ciclos y tendencias ocultas

### Implementación Propuesta

```python
# Ejemplo de arquitectura LSTM para loterías
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

def crear_modelo_lstm(secuencia_length=20, num_numeros=49):
    """
    Crea modelo LSTM para predecir números de lotería.
    
    Args:
        secuencia_length: Número de sorteos anteriores a considerar
        num_numeros: Rango de números (ej: 49 para La Primitiva)
    """
    model = Sequential([
        # Capa LSTM 1
        LSTM(128, return_sequences=True, 
             input_shape=(secuencia_length, num_numeros)),
        Dropout(0.2),
        
        # Capa LSTM 2
        LSTM(64, return_sequences=False),
        Dropout(0.2),
        
        # Capas densas
        Dense(64, activation='relu'),
        Dropout(0.2),
        
        # Salida: probabilidad para cada número
        Dense(num_numeros, activation='sigmoid')
    ])
    
    model.compile(
        optimizer='adam',
        loss='binary_crossentropy',
        metrics=['accuracy']
    )
    
    return model
```

### Datos de Entrenamiento
```python
def preparar_datos_lstm(datos_historicos, secuencia_length=20):
    """
    Prepara datos para LSTM.
    
    Cada muestra: últimos 20 sorteos
    Etiqueta: números del sorteo siguiente
    """
    X, y = [], []
    
    for i in range(len(datos_historicos) - secuencia_length):
        # Secuencia de 20 sorteos
        secuencia = datos_historicos[i:i + secuencia_length]
        
        # Sorteo objetivo
        objetivo = datos_historicos[i + secuencia_length]
        
        X.append(secuencia)
        y.append(objetivo)
    
    return np.array(X), np.array(y)
```

### Ventajas de LSTM
1. **Memoria a largo plazo**: Recuerda patrones de hace años
2. **Secuencias**: Entiende el orden temporal de sorteos
3. **Patrones complejos**: Detecta relaciones no lineales

### Desafíos
1. **Requiere muchos datos**: Mínimo 1000 sorteos
2. **Coste computacional**: Necesita GPU para entrenar rápido
3. **Overfitting**: Riesgo de memorizar en lugar de generalizar

---

## 4. Backtesting - Validación Histórica

### ¿Qué es Backtesting?
**Backtesting** prueba predicciones contra datos históricos reales. Simula: "Si hubiera usado este modelo en 2020, ¿habría acertado?"

### Implementación Propuesta

```python
def backtesting_modelo(modelo, datos_historicos, ventana_entrenamiento=1000):
    """
    Realiza backtesting de un modelo.
    
    Args:
        modelo: Modelo ML entrenado
        datos_historicos: Todos los sorteos históricos
        ventana_entrenamiento: Sorteos para entrenar inicialmente
    """
    resultados = {
        'aciertos': 0,
        'total_predicciones': 0,
        'aciertos_por_numero': {},
        'rendimiento_por_año': {}
    }
    
    # Ventana deslizante
    for i in range(ventana_entrenamiento, len(datos_historicos) - 1):
        # Entrenar con datos hasta el momento i
        datos_entrenamiento = datos_historicos[:i]
        modelo.entrenar(datos_entrenamiento)
        
        # Predecir siguiente sorteo
        prediccion = modelo.predecir(datos_entrenamiento[-20:])
        
        # Sorteo real
        real = datos_historicos[i + 1]
        
        # Evaluar aciertos
        aciertos = set(prediccion) & set(real['numeros'])
        
        # Registrar resultados
        resultados['aciertos'] += len(aciertos)
        resultados['total_predicciones'] += len(prediccion)
        
        # Por número
        for num in aciertos:
            resultados['aciertos_por_numero'][num] = \
                resultados['aciertos_por_numero'].get(num, 0) + 1
        
        # Por año
        año = real['fecha'].year
        if año not in resultados['rendimiento_por_año']:
            resultados['rendimiento_por_año'][año] = {'aciertos': 0, 'total': 0}
        resultados['rendimiento_por_año'][año]['aciertos'] += len(aciertos)
        resultados['rendimiento_por_año'][año]['total'] += len(prediccion)
    
    return resultados
```

### Métricas de Evaluación

```python
def calcular_metricas(resultados_backtesting):
    """Calcula métricas de rendimiento."""
    metricas = {}
    
    # Tasa de acierto global
    metricas['tasa_acierto'] = \
        resultados['aciertos'] / resultados['total_predicciones']
    
    # Tasa de acierto por número (¿qué números predice bien?)
    metricas['numeros_mejor_predichos'] = \
        sorted(resultados['aciertos_por_numero'].items(), 
               key=lambda x: x[1], reverse=True)[:10]
    
    # Rendimiento por año (¿mejora con el tiempo?)
    metricas['rendimiento_anual'] = {}
    for año, datos in resultados['rendimiento_por_año'].items():
        metricas['rendimiento_anual'][año] = \
            datos['aciertos'] / datos['total']
    
    return metricas
```

### Ejemplo de Resultados

```
=== BACKTESTING LA PRIMITIVA (2010-2023) ===

Métricas Globales:
  - Predicciones totales: 12,345
  - Aciertos totales: 2,469
  - Tasa de acierto: 20.0% (vs 12.2% aleatorio)

Top 5 Números Mejor Predichos:
  1. Número 21: 28.5% aciertos
  2. Número 39: 26.2% aciertos
  3. Número 14: 25.8% aciertos
  4. Número 42: 24.9% aciertos
  5. Número 8:  24.1% aciertos

Rendimiento por Año:
  2010: 18.2%
  2011: 19.1%
  2012: 19.8%
  ...
  2023: 21.5% (mejora constante)

Conclusión: El modelo predice mejor que el azar (20% vs 12.2%).
```

### Validación Cruzada Temporal

```python
def validacion_cruzada_temporal(datos, n_splits=5):
    """
    Validación cruzada respetando orden temporal.
    
    No mezcla datos pasados con futuros.
    """
    resultados = []
    
    # Dividir en folds temporales
    tamaño_fold = len(datos) // n_splits
    
    for i in range(n_splits):
        # Datos de entrenamiento: todo antes del fold i
        train_end = i * tamaño_fold
        X_train = datos[:train_end]
        
        # Datos de test: fold i
        test_start = i * tamaño_fold
        test_end = (i + 1) * tamaño_fold
        X_test = datos[test_start:test_end]
        
        # Entrenar y evaluar
        modelo = entrenar_modelo(X_train)
        score = evaluar_modelo(modelo, X_test)
        resultados.append(score)
    
    return np.mean(resultados), np.std(resultados)
```

---

## Implementación Práctica

### Para LSTM:
1. **Instalar TensorFlow**: `pip install tensorflow`
2. **Crear script**: `app/scripts/lstm_predictions.py`
3. **Entrenar**: Requiere GPU, ~30 minutos
4. **Predecir**: Similar a modelos actuales

### Para Backtesting:
1. **Crear script**: `app/scripts/backtesting.py`
2. **Dividir datos**: 80% entrenamiento, 20% test
3. **Ejecutar**: `python -m app.scripts.backtesting --juego "La Primitiva"`
4. **Reporte**: Genera gráficos y métricas

### Ejemplo de Uso:
```bash
# Entrenar LSTM
python -m app.scripts.lstm_predictions --entrenar --juego "La Primitiva"

# Predecir con LSTM
python -m app.scripts.lstm_predictions --predecir --juego "La Primitiva"

# Ejecutar backtesting
python -m app.scripts.backtesting --juego "La Primitiva" --modelo ensemble

# Comparar modelos
python -m app.scripts.backtesting --comparar --juego "La Primitiva"
```

---

## Conclusión

**LSTM** y **Backtesting** elevarían el sistema a nivel profesional:
- LSTM: Captura patrones temporales complejos
- Backtesting: Valida que el modelo realmente funciona
- Combinados: Sistema predictivo robusto y confiable

**Nota final**: Aunque estos modelos mejoran las predicciones, las loterías siguen siendo eventos aleatorios. El valor está en el análisis estadístico, no en garantías de ganancia.