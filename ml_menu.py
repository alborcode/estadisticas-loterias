#!/usr/bin/env python3
"""
Menú interactivo para Machine Learning de loterías.
Permite seleccionar juego, modelo y generar predicciones.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.scripts.ml_predictions import entrenar_y_predecir, menu_ml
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


def menu_principal():
    """Menú principal interactivo."""
    while True:
        print("\n" + "=" * 60)
        print("SISTEMA DE MACHINE LEARNING PARA LOTERÍAS ESPAÑOLAS")
        print("=" * 60)

        print("\nOPCIONES:")
        print("  1. Predicción con ML para un juego")
        print("  2. Ver juegos disponibles")
        print("  3. Entrenar modelos para todos los juegos")
        print("  4. Predicción rápida (ensemble)")
        print("  0. Salir")

        try:
            opcion = input("\nSelecciona opción (0-4): ").strip()
        except EOFError:
            print("\nSaliendo...")
            break

        if opcion == "0":
            print("¡Hasta luego!")
            break

        elif opcion == "1":
            # Predicción para un juego específico
            juegos = mostrar_juegos()

            try:
                sel = input("\nSelecciona juego (número): ").strip()
                if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
                    print("Opción no válida")
                    continue

                juego = juegos[int(sel) - 1]

                print(f"\nModelos para {juego}:")
                print("  1. Regresión Logística")
                print("  2. Random Forest")
                print("  3. Gradient Boosting")
                print("  4. Ensemble (recomendado)")

                modelo_opcion = input("Selecciona modelo (1-4): ").strip()
                modelos = {
                    "1": "logistico",
                    "2": "random_forest",
                    "3": "gradient_boosting",
                    "4": "ensemble",
                }

                if modelo_opcion not in modelos:
                    print("Opción no válida")
                    continue

                modelo = modelos[modelo_opcion]

                try:
                    top_n = input("¿Cuántos números? (default 6): ").strip()
                    top_n = int(top_n) if top_n else 6
                except:
                    top_n = 6

                # Ejecutar predicción
                prediccion = entrenar_y_predecir(juego, modelo, top_n)

                if prediccion:
                    print(f"\n{'=' * 60}")
                    print(f"RESULTADO")
                    print(f"{'=' * 60}")
                    print(f"Juego: {juego}")
                    print(f"Modelo: {modelo}")
                    print(f"Números predichos: {prediccion}")
                    print(f"\nNota: Las loterías son eventos aleatorios.")

            except Exception as e:
                print(f"Error: {e}")

        elif opcion == "2":
            # Ver juegos disponibles
            mostrar_juegos()

        elif opcion == "3":
            # Entrenar para todos los juegos
            print("\nEntrenando modelos para todos los juegos...")
            juegos = mostrar_juegos()

            for juego in juegos:
                print(f"\n--- Entrenando {juego} ---")
                try:
                    entrenar_y_predecir(juego, "ensemble", 6)
                except Exception as e:
                    print(f"Error entrenando {juego}: {e}")

        elif opcion == "4":
            # Predicción rápida
            print("\nPREDICCIÓN RÁPIDA")
            print("Generando predicciones ensemble para todos los juegos...")

            juegos = mostrar_juegos()

            for juego in juegos:
                print(f"\n--- {juego} ---")
                try:
                    prediccion = entrenar_y_predecir(juego, "ensemble", 6)
                    if prediccion:
                        print(f"Números: {prediccion}")
                except Exception as e:
                    print(f"Error: {e}")

        else:
            print("Opción no válida")

        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    menu_principal()
