#!/usr/bin/env python3
"""
Demostración de LSTM y backtesting para Euromillones y Bonoloto.
Ejecuta automáticamente todas las pruebas.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.scripts.lstm_predictions import LSTMPredictor
from app.scripts.backtesting_avanzado import BacktestingAvanzado


def demo_lstm():
    """Demostración de predicciones LSTM."""
    print("=" * 60)
    print("DEMOSTRACIÓN DE PREDICCIONES LSTM")
    print("=" * 60)

    juegos = ["Euromillones", "Bonoloto"]

    for juego in juegos:
        print(f"\n{'=' * 60}")
        print(f"PREDICCIÓN LSTM - {juego}")
        print(f"{'=' * 60}")

        predictor = LSTMPredictor(juego)

        if predictor.juego_id is None:
            print(f"Error: Juego '{juego}' no encontrado")
            continue

        print(f"Datos cargados: {len(predictor.datos)} sorteos")

        if predictor.cargar_modelo():
            prediccion = predictor.predecir(top_n=6)

            if prediccion:
                print(f"\nPredicción LSTM para {juego}:")
                print(f"  Números: {prediccion}")

                # Mostrar estadísticas
                print(f"\nEstadísticas del modelo:")
                print(f"  - Tipo: LSTM (Long Short-Term Memory)")
                print(f"  - Secuencia: 20 sorteos anteriores")
                print(f"  - Dispositivo: {predictor.device}")
        else:
            print(f"No se encontró modelo LSTM para {juego}")


def demo_backtesting():
    """Demostración de backtesting avanzado."""
    print("\n" + "=" * 60)
    print("DEMOSTRACIÓN DE BACKTESTING AVANZADO")
    print("=" * 60)

    # Probar con Bonoloto
    juego = "Bonoloto"
    print(f"\nBacktesting para {juego}...")

    engine = BacktestingAvanzado(juego)

    if engine.juego_id is None:
        print(f"Error: Juego '{juego}' no encontrado")
        return

    print(f"Datos cargados: {len(engine.datos)} sorteos")

    # Función de predicción simple
    def modelo_frecuencias(datos, ventana=20, top_n=6):
        from collections import Counter

        todos_numeros = []
        for numeros in datos["numeros"].iloc[-ventana:]:
            todos_numeros.extend(numeros)

        frecuencias = Counter(todos_numeros)
        return [num for num, _ in frecuencias.most_common(top_n)]

    # Ejecutar validación cruzada
    resultados = engine.validacion_cruzada_temporal(
        modelo_frecuencias, n_splits=3, ventana=20, top_n=6
    )

    # Análisis de errores
    print(f"\nAnálisis de errores:")
    engine.analisis_errores(modelo_frecuencias, ventana=20, top_n=6)


def main():
    """Función principal."""
    print("SISTEMA DE DEMOSTRACIÓN LSTM Y BACKTESTING")
    print("=" * 60)
    print("\nEste script ejecutará automáticamente:")
    print("  1. Predicciones LSTM para Euromillones y Bonoloto")
    print("  2. Backtesting avanzado para Bonoloto")
    print("\nIniciando demostración...")

    # Ejecutar demostraciones
    demo_lstm()
    demo_backtesting()

    print("\n" + "=" * 60)
    print("DEMOSTRACIÓN COMPLETADA")
    print("=" * 60)
    print("\nResumen:")
    print("  - Modelos LSTM entrenados para Euromillones y Bonoloto")
    print("  - Backtesting avanzado ejecutado")
    print("  - Sistema listo para uso diario")
    print("\nComandos útiles:")
    print("  python -m app.scripts.lstm_predictions --juego 'Euromillones' --predecir")
    print("  python -m app.scripts.lstm_predictions --juego 'Bonoloto' --predecir")
    print("  python -m app.scripts.backtesting_avanzado --juego 'Bonoloto'")
    print("  python -m app.scripts.main  # Opción 7 (ML) y 8 (Backtesting)")


if __name__ == "__main__":
    main()
