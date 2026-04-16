#!/usr/bin/env python3
"""
Script para entrenar modelos LSTM para Euromillones y Bonoloto.
Ejecuta el entrenamiento y guarda los modelos.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.scripts.lstm_predictions import LSTMPredictor


def entrenar_juego(juego_nombre, epochs=50):
    """Entrena LSTM para un juego específico."""
    print(f"\n{'=' * 60}")
    print(f"ENTRENANDO LSTM - {juego_nombre}")
    print(f"{'=' * 60}")

    predictor = LSTMPredictor(juego_nombre)

    if predictor.juego_id is None:
        print(f"Error: Juego '{juego_nombre}' no encontrado")
        return False

    print(f"Datos cargados: {len(predictor.datos)} sorteos")

    # Entrenar modelo
    history = predictor.entrenar(epochs=epochs)

    # Guardar modelo
    predictor.guardar_modelo()

    # Hacer una predicción de prueba
    print(f"\nPredicción de prueba:")
    prediccion = predictor.predecir(top_n=6)

    if prediccion:
        print(f"Números predichos: {prediccion}")

    return True


def main():
    """Función principal."""
    print("=" * 60)
    print("ENTRENAMIENTO DE MODELOS LSTM")
    print("=" * 60)

    print("\nEste script entrenará modelos LSTM para:")
    print("  1. Euromillones")
    print("  2. Bonoloto")
    print("  3. Ambos juegos")
    print("  0. Salir")

    try:
        opcion = input("\nSelecciona opción (0-3): ").strip()
    except EOFError:
        print("\nSaliendo...")
        return

    if opcion == "0":
        print("Saliendo...")
        return

    # Configurar épocas
    try:
        epochs = input("\nÉpocas de entrenamiento (default 50): ").strip()
        epochs = int(epochs) if epochs else 50
    except:
        epochs = 50

    print(f"\nEntrenando con {epochs} épocas...")
    print("Esto puede tardar varios minutos por juego.")

    if opcion == "1":
        # Euromillones
        print("\n" + "=" * 60)
        print("ENTRENANDO EUROMILLONES")
        print("=" * 60)
        entrenar_juego("Euromillones", epochs)

    elif opcion == "2":
        # Bonoloto
        print("\n" + "=" * 60)
        print("ENTRENANDO BONOLOTO")
        print("=" * 60)
        entrenar_juego("Bonoloto", epochs)

    elif opcion == "3":
        # Ambos
        print("\n" + "=" * 60)
        print("ENTRENANDO EUROMILLONES")
        print("=" * 60)
        exito1 = entrenar_juego("Euromillones", epochs)

        print("\n" + "=" * 60)
        print("ENTRENANDO BONOLOTO")
        print("=" * 60)
        exito2 = entrenar_juego("Bonoloto", epochs)

        if exito1 and exito2:
            print("\n¡Ambos modelos entrenados exitosamente!")
        else:
            print("\nHubo problemas con algunos entrenamientos.")

    else:
        print("Opción no válida")
        return

    print("\n" + "=" * 60)
    print("ENTRENAMIENTO COMPLETADO")
    print("=" * 60)
    print("\nModelos guardados en el directorio 'models/'")
    print("\nPara usar los modelos:")
    print("  python -m app.scripts.lstm_predictions --juego 'Euromillones' --predecir")
    print("  python -m app.scripts.lstm_predictions --juego 'Bonoloto' --predecir")
    print("\nO desde el menú principal:")
    print("  python -m app.scripts.main  # Opción 7 -> LSTM")


if __name__ == "__main__":
    main()
