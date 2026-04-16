#!/usr/bin/env python3
"""
Script simple para predicciones ML de loterías.
Uso: python predict.py [juego] [modelo] [numeros]
Ejemplo: python predict.py "La Primitiva" ensemble 6
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.scripts.ml_predictions import entrenar_y_predecir
from app.database import get_connection


def listar_juegos():
    """Lista juegos disponibles."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()
    return juegos


def main():
    """Función principal."""
    if len(sys.argv) < 2:
        print("USO: python predict.py [juego] [modelo] [numeros]")
        print("\nJuegos disponibles:")
        juegos = listar_juegos()
        for i, juego in enumerate(juegos, 1):
            print(f"  {i}. {juego}")

        print("\nModelos disponibles:")
        print("  - logistico")
        print("  - random_forest")
        print("  - gradient_boosting")
        print("  - ensemble (recomendado)")

        print("\nEjemplos:")
        print('  python predict.py "La Primitiva" ensemble 6')
        print('  python predict.py "Bonoloto" logistico 5')
        print('  python predict.py "Euromillones" random_forest 5')
        return

    # Obtener parámetros
    juego = sys.argv[1]
    modelo = sys.argv[2] if len(sys.argv) > 2 else "ensemble"
    try:
        numeros = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    except:
        numeros = 6

    # Verificar que el juego existe
    juegos = listar_juegos()
    if juego not in juegos:
        print(f"Error: Juego '{juego}' no encontrado.")
        print("Juegos disponibles:")
        for j in juegos:
            print(f"  - {j}")
        return

    # Ejecutar predicción
    print(f"\nGenerando predicción para {juego}...")
    prediccion = entrenar_y_predecir(juego, modelo, numeros)

    if prediccion:
        print(f"\n{'=' * 60}")
        print(f"RESULTADO FINAL")
        print(f"{'=' * 60}")
        print(f"Juego: {juego}")
        print(f"Modelo: {modelo}")
        print(f"Números predichos: {prediccion}")
        print(f"\n¡Buena suerte!")


if __name__ == "__main__":
    main()
