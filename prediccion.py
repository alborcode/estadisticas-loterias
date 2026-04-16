#!/usr/bin/env python3
"""
Script simple para predicciones de loterías.
Permite elegir juego y tipo de predicción.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.database import get_connection


def mostrar_juegos():
    """Muestra juegos disponibles."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    print("\nJUEGOS DISPONIBLES:")
    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    return juegos


def main():
    """Función principal."""
    print("=" * 60)
    print("SISTEMA DE PREDICCIONES DE LOTERÍAS")
    print("=" * 60)

    # Mostrar juegos disponibles
    juegos = mostrar_juegos()

    print("\nTIPOS DE PREDICCIÓN:")
    print("  1. Predicción simple (basada en retrasos/tendencias)")
    print("  2. Predicción con Machine Learning (ensemble)")
    print("  3. Predicción con ML (elegir modelo)")
    print("  0. Salir")

    try:
        opcion_tipo = input("\nSelecciona tipo de predicción (0-3): ").strip()
    except EOFError:
        print("\nSaliendo...")
        return

    if opcion_tipo == "0":
        print("Saliendo...")
        return

    # Seleccionar juego
    try:
        sel = input("\nSelecciona juego (número): ").strip()
        if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
            print("Opción no válida")
            return

        juego = juegos[int(sel) - 1]

        # Cantidad de números
        try:
            cantidad = input("¿Cuántos números predecir? (default 6): ").strip()
            cantidad = int(cantidad) if cantidad else 6
        except:
            cantidad = 6

        # Ejecutar predicción según tipo
        if opcion_tipo == "1":
            print(f"\nGenerando predicción simple para {juego}...")
            from app.scripts.predictions import generar_predicciones_balanceadas

            prediccion = generar_predicciones_balanceadas(juego, cantidad)

            if prediccion:
                print(f"\n{'=' * 60}")
                print(f"RESULTADO PREDICCIÓN SIMPLE")
                print(f"{'=' * 60}")
                print(f"Juego: {juego}")
                print(f"Números predichos: {prediccion}")

        elif opcion_tipo == "2":
            print(f"\nGenerando predicción con ML (ensemble) para {juego}...")
            from app.scripts.ml_predictions import entrenar_y_predecir

            prediccion = entrenar_y_predecir(juego, "ensemble", cantidad)

            if prediccion:
                print(f"\n{'=' * 60}")
                print(f"RESULTADO PREDICCIÓN ML (ENSEMBLE)")
                print(f"{'=' * 60}")
                print(f"Juego: {juego}")
                print(f"Números predichos: {prediccion}")

        elif opcion_tipo == "3":
            print("\nModelos ML disponibles:")
            print("  1. Regresión Logística")
            print("  2. Random Forest")
            print("  3. Gradient Boosting")

            modelo_opcion = input("Selecciona modelo (1-3): ").strip()
            modelos = {"1": "logistico", "2": "random_forest", "3": "gradient_boosting"}

            if modelo_opcion not in modelos:
                print("Opción no válida")
                return

            modelo = modelos[modelo_opcion]

            print(f"\nGenerando predicción con {modelo} para {juego}...")
            from app.scripts.ml_predictions import entrenar_y_predecir

            prediccion = entrenar_y_predecir(juego, modelo, cantidad)

            if prediccion:
                print(f"\n{'=' * 60}")
                print(f"RESULTADO PREDICCIÓN ML ({modelo.upper()})")
                print(f"{'=' * 60}")
                print(f"Juego: {juego}")
                print(f"Números predichos: {prediccion}")

        else:
            print("Opción no válida")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
