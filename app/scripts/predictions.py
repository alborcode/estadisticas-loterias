import sqlite3
import json
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import random
import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection
from app.scripts.analysis import analizar_retrasos, analizar_tendencias


def generar_predicciones_retraso(juego_nombre: str, cantidad: int = 6):
    """
    Genera predicciones basadas en números con mayor retraso.
    """
    print(f"\n=== Predicciones basadas en RETRASO - {juego_nombre} ===")

    # Obtener números con mayor retraso
    retrasos = analizar_retrasos(juego_nombre, top_n=20)

    if not retrasos:
        print("No se pudieron analizar retrasos")
        return []

    # Seleccionar los 6 con mayor retraso
    numeros_seleccionados = [num for num, _ in retrasos[:cantidad]]
    numeros_seleccionados.sort()

    print(f"Números seleccionados (mayor retraso): {numeros_seleccionados}")
    print(f"Razón: Estos números llevan más sorteos sin salir")

    return numeros_seleccionados


def generar_predicciones_tendencia(juego_nombre: str, cantidad: int = 6):
    """
    Genera predicciones basadas en números en tendencia de alza.
    """
    print(f"\n=== Predicciones basadas en TENDENCIA - {juego_nombre} ===")

    # Obtener tendencias
    tendencias = analizar_tendencias(juego_nombre, ventana=50, top_n=20)

    if not tendencias:
        print("No se pudieron analizar tendencias")
        return []

    # Filtrar números en alza
    numeros_alza = [
        (num, info) for num, info in tendencias.items() if info["tendencia"] == "ALZA"
    ]

    # Ordenar por ratio
    numeros_alza.sort(key=lambda x: x[1]["ratio"], reverse=True)

    # Seleccionar los 6 con mayor ratio
    numeros_seleccionados = [num for num, _ in numeros_alza[:cantidad]]
    numeros_seleccionados.sort()

    print(f"Números seleccionados (tendencia alza): {numeros_seleccionados}")
    print(f"Razón: Estos números están apareciendo más frecuentemente recientemente")

    return numeros_seleccionados


def generar_predicciones_balanceadas(juego_nombre: str, cantidad: int = 6):
    """
    Genera predicciones balanceadas combinando retraso y tendencia.
    """
    print(f"\n=== Predicciones BALANCEADAS - {juego_nombre} ===")

    # Obtener retrasos
    retrasos = analizar_retrasos(juego_nombre, top_n=30)

    # Obtener tendencias
    tendencias = analizar_tendencias(juego_nombre, ventana=50, top_n=30)

    if not retrasos or not tendencias:
        print("No se pudieron obtener datos suficientes")
        return []

    # Combinar puntuaciones
    puntuaciones = {}

    # Puntuación por retraso (mayor retraso = mayor puntuación)
    for i, (num, info) in enumerate(retrasos):
        puntuaciones[num] = puntuaciones.get(num, 0) + (
            30 - i
        )  # 30 puntos para el más retrasado

    # Puntuación por tendencia
    for num, info in tendencias.items():
        if info["tendencia"] == "ALZA":
            puntuaciones[num] = puntuaciones.get(num, 0) + info["ratio"] * 10

    # Ordenar por puntuación total
    numeros_ordenados = sorted(puntuaciones.items(), key=lambda x: x[1], reverse=True)

    # Seleccionar los 6 con mayor puntuación
    numeros_seleccionados = [num for num, _ in numeros_ordenados[:cantidad]]
    numeros_seleccionados.sort()

    print(f"Números seleccionados (balanceados): {numeros_seleccionados}")
    print(f"Razón: Combinación de retraso y tendencia positiva")

    return numeros_seleccionados


def generar_predicciones_aleatorias_inteligentes(juego_nombre: str, cantidad: int = 6):
    """
    Genera predicciones aleatorias ponderadas por frecuencia histórica.
    """
    print(f"\n=== Predicciones ALEATORIAS INTELIGENTES - {juego_nombre} ===")

    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID del juego
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (juego_nombre,))
    result = cursor.fetchone()
    if not result:
        print(f"Juego '{juego_nombre}' no encontrado")
        return []

    juego_id = result[0]

    # Obtener frecuencias totales
    cursor.execute(
        """
        SELECT numeros_json 
        FROM sorteos 
        WHERE juego_id = ?
    """,
        (juego_id,),
    )

    frecuencias = Counter()
    for (numeros_json,) in cursor.fetchall():
        numeros = json.loads(numeros_json)
        frecuencias.update(numeros)

    # Crear lista ponderada
    lista_ponderada = []
    for num, freq in frecuencias.items():
        # Añadir el número 'freq' veces a la lista
        lista_ponderada.extend([num] * freq)

    # Seleccionar aleatoriamente
    numeros_seleccionados = []
    while len(numeros_seleccionados) < cantidad:
        num = random.choice(lista_ponderada)
        if num not in numeros_seleccionados:
            numeros_seleccionados.append(num)

    numeros_seleccionados.sort()

    print(f"Números seleccionados (aleatorio inteligente): {numeros_seleccionados}")
    print(f"Razón: Selección aleatoria ponderada por frecuencia histórica")

    conn.close()
    return numeros_seleccionados


def generar_predicciones_euromillones():
    """
    Genera predicciones específicas para Euromillones (5 números + 2 estrellas).
    """
    print(f"\n=== Predicciones EUROMILLONES ===")

    # Obtener análisis para números
    print("\nNúmeros (1-50):")
    retrasos_numeros = analizar_retrasos("Euromillones", top_n=20)
    tendencias_numeros = analizar_tendencias("Euromillones", ventana=50, top_n=20)

    # Obtener análisis para estrellas
    print("\nEstrellas (1-12):")
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID de Euromillones
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", ("Euromillones",))
    result = cursor.fetchone()
    if not result:
        print("Euromillones no encontrado")
        return [], []

    juego_id = result[0]

    # Obtener estrellas
    cursor.execute(
        """
        SELECT estrellas_json 
        FROM sorteos 
        WHERE juego_id = ? 
        ORDER BY fecha DESC
    """,
        (juego_id,),
    )

    # Calcular retrasos de estrellas
    retrasos_estrellas = {}
    total_sorteos = 0

    for i, (estrellas_json,) in enumerate(cursor.fetchall()):
        if estrellas_json:
            estrellas = json.loads(estrellas_json)
            for estrella in estrellas:
                if estrella not in retrasos_estrellas:
                    retrasos_estrellas[estrella] = {
                        "ultimo_sorteo": i,
                        "sorteos_atras": i,
                    }
        total_sorteos += 1

    # Ordenar estrellas por retraso
    estrellas_ordenadas = sorted(
        retrasos_estrellas.items(), key=lambda x: x[1]["sorteos_atras"], reverse=True
    )

    print(f"Top 5 estrellas con mayor retraso:")
    for estrella, info in estrellas_ordenadas[:5]:
        print(f"  Estrella {estrella}: {info['sorteos_atras']} sorteos atrás")

    # Seleccionar números
    numeros_seleccionados = []
    if retrasos_numeros:
        # Combinar retraso y tendencia
        puntuaciones = {}
        for i, (num, info) in enumerate(retrasos_numeros):
            puntuaciones[num] = puntuaciones.get(num, 0) + (20 - i)

        if tendencias_numeros:
            for num, info in tendencias_numeros.items():
                if info["tendencia"] == "ALZA":
                    puntuaciones[num] = puntuaciones.get(num, 0) + info["ratio"] * 10

        numeros_ordenados = sorted(
            puntuaciones.items(), key=lambda x: x[1], reverse=True
        )
        numeros_seleccionados = [num for num, _ in numeros_ordenados[:5]]
        numeros_seleccionados.sort()

    # Seleccionar estrellas
    estrellas_seleccionadas = []
    if estrellas_ordenadas:
        estrellas_seleccionadas = [estrella for estrella, _ in estrellas_ordenadas[:2]]
        estrellas_seleccionadas.sort()

    print(f"\nPredicción Euromillones:")
    print(f"  Números: {numeros_seleccionados}")
    print(f"  Estrellas: {estrellas_seleccionadas}")

    conn.close()
    return numeros_seleccionados, estrellas_seleccionadas


def mostrar_todas_predicciones():
    """
    Muestra predicciones para todos los juegos.
    """
    juegos = ["La Primitiva", "Bonoloto", "Euromillones", "El Gordo de la Primitiva"]

    print("\n" + "=" * 60)
    print("PREDICCIONES PARA TODOS LOS JUEGOS")
    print("=" * 60)

    for juego in juegos:
        print(f"\n{'=' * 40}")
        print(f"JUEGO: {juego}")
        print(f"{'=' * 40}")

        if juego == "Euromillones":
            generar_predicciones_euromillones()
        else:
            # Generar diferentes tipos de predicciones
            print("\n1. Basado en retrasos:")
            generar_predicciones_retraso(juego, 6)

            print("\n2. Basado en tendencias:")
            generar_predicciones_tendencia(juego, 6)

            print("\n3. Predicción balanceada:")
            generar_predicciones_balanceadas(juego, 6)

        print(f"\n{'=' * 40}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generador de predicciones para loterías"
    )
    parser.add_argument("--juego", type=str, help="Nombre del juego")
    parser.add_argument(
        "--tipo",
        choices=["retraso", "tendencia", "balanceado", "aleatorio", "euromillones"],
        help="Tipo de predicción",
    )
    parser.add_argument(
        "--cantidad", type=int, default=6, help="Cantidad de números a predecir"
    )
    parser.add_argument(
        "--todos",
        action="store_true",
        help="Mostrar predicciones para todos los juegos",
    )

    args = parser.parse_args()

    if args.todos:
        mostrar_todas_predicciones()
    elif args.juego and args.tipo:
        if args.tipo == "retraso":
            generar_predicciones_retraso(args.juego, args.cantidad)
        elif args.tipo == "tendencia":
            generar_predicciones_tendencia(args.juego, args.cantidad)
        elif args.tipo == "balanceado":
            generar_predicciones_balanceadas(args.juego, args.cantidad)
        elif args.tipo == "aleatorio":
            generar_predicciones_aleatorias_inteligentes(args.juego, args.cantidad)
        elif args.tipo == "euromillones":
            generar_predicciones_euromillones()
    else:
        print("Uso:")
        print("  python -m app.scripts.predictions --todos")
        print(
            "  python -m app.scripts.predictions --juego 'La Primitiva' --tipo balanceado"
        )
        print("\nTipos de predicción:")
        print("  retraso: Basado en números que llevan mucho sin salir")
        print("  tendencia: Basado en números en tendencia de alza")
        print("  balanceado: Combina retraso y tendencia")
        print("  aleatorio: Aleatorio ponderado por frecuencia histórica")
        print("  euromillones: Específico para Euromillones")
