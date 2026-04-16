#!/usr/bin/env python3
"""
Sistema de Backtesting para validar predicciones históricas.
Prueba modelos contra datos reales pasados.
"""

import sqlite3
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from collections import Counter
from typing import List, Tuple, Dict, Any
import sys
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


class BacktestingEngine:
    """Motor de backtesting para modelos predictivos."""

    def __init__(self, juego_nombre: str):
        self.juego_nombre = juego_nombre
        self.juego_id = self._get_juego_id()
        self.datos = self._cargar_datos()

    def _get_juego_id(self) -> int:
        """Obtiene el ID del juego."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (self.juego_nombre,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def _cargar_datos(self) -> pd.DataFrame:
        """Carga datos históricos."""
        conn = get_connection()
        query = """
            SELECT fecha, numeros_json
            FROM sorteos 
            WHERE juego_id = ? 
            ORDER BY fecha ASC
        """
        df = pd.read_sql_query(query, conn, params=(self.juego_id,))
        conn.close()

        df["numeros"] = df["numeros_json"].apply(json.loads)
        df["fecha"] = pd.to_datetime(df["fecha"])

        return df

    def backtesting_basico(self, ventana=20, top_n=6):
        """
        Backtesting básico: predicción basada en frecuencias recientes.

        Args:
            ventana: Número de sorteos anteriores para calcular frecuencias
            top_n: Cuántos números predecir
        """
        print(f"\n{'=' * 60}")
        print(f"BACKTESTING BÁSICO - {self.juego_nombre}")
        print(f"{'=' * 60}")
        print(f"Ventana: {ventana} sorteos")
        print(f"Predicciones por sorteo: {top_n} números")

        resultados = {
            "total_sorteos": 0,
            "aciertos_totales": 0,
            "aciertos_por_cantidad": {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
            "aciertos_por_numero": {},
            "rendimiento_por_año": {},
        }

        # Empezar después de tener suficiente historial
        inicio = ventana

        for i in range(inicio, len(self.datos) - 1):
            # Datos hasta el momento i
            ventana_datos = self.datos.iloc[i - ventana : i]

            # Calcular frecuencias
            todos_numeros = []
            for numeros in ventana_datos["numeros"]:
                todos_numeros.extend(numeros)

            frecuencias = Counter(todos_numeros)

            # Predecir los top_n más frecuentes
            prediccion = [num for num, _ in frecuencias.most_common(top_n)]

            # Sorteo real
            real = self.datos.iloc[i + 1]["numeros"]

            # Calcular aciertos
            aciertos = set(prediccion) & set(real)

            # Registrar resultados
            resultados["total_sorteos"] += 1
            resultados["aciertos_totales"] += len(aciertos)
            resultados["aciertos_por_cantidad"][len(aciertos)] += 1

            # Por número
            for num in aciertos:
                resultados["aciertos_por_numero"][num] = (
                    resultados["aciertos_por_numero"].get(num, 0) + 1
                )

            # Por año
            año = self.datos.iloc[i + 1]["fecha"].year
            if año not in resultados["rendimiento_por_año"]:
                resultados["rendimiento_por_año"][año] = {
                    "aciertos": 0,
                    "predicciones": 0,
                }
            resultados["rendimiento_por_año"][año]["aciertos"] += len(aciertos)
            resultados["rendimiento_por_año"][año]["predicciones"] += top_n

        # Calcular métricas
        self._mostrar_resultados(resultados, top_n)

        return resultados

    def backtesting_retrasos(self, ventana=20, top_n=6):
        """
        Backtesting basado en números con mayor retraso.
        """
        print(f"\n{'=' * 60}")
        print(f"BACKTESTING RETRASOS - {self.juego_nombre}")
        print(f"{'=' * 60}")

        resultados = {
            "total_sorteos": 0,
            "aciertos_totales": 0,
            "aciertos_por_cantidad": {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
            "aciertos_por_numero": {},
            "rendimiento_por_año": {},
        }

        inicio = ventana * 2  # Necesitamos más historial para retrasos

        for i in range(inicio, len(self.datos) - 1):
            # Calcular retrasos
            retrasos = {}
            for num in range(1, 50):  # Asumiendo La Primitiva
                ultimo_indice = -1
                for j in range(i - 1, max(0, i - ventana * 2) - 1, -1):
                    if num in self.datos.iloc[j]["numeros"]:
                        ultimo_indice = j
                        break
                retrasos[num] = (
                    i - ultimo_indice if ultimo_indice != -1 else ventana * 2
                )

            # Predecir los top_n con mayor retraso
            prediccion = sorted(retrasos.items(), key=lambda x: x[1], reverse=True)[
                :top_n
            ]
            prediccion = [num for num, _ in prediccion]

            # Sorteo real
            real = self.datos.iloc[i + 1]["numeros"]

            # Calcular aciertos
            aciertos = set(prediccion) & set(real)

            # Registrar resultados
            resultados["total_sorteos"] += 1
            resultados["aciertos_totales"] += len(aciertos)
            resultados["aciertos_por_cantidad"][len(aciertos)] += 1

            for num in aciertos:
                resultados["aciertos_por_numero"][num] = (
                    resultados["aciertos_por_numero"].get(num, 0) + 1
                )

            año = self.datos.iloc[i + 1]["fecha"].year
            if año not in resultados["rendimiento_por_año"]:
                resultados["rendimiento_por_año"][año] = {
                    "aciertos": 0,
                    "predicciones": 0,
                }
            resultados["rendimiento_por_año"][año]["aciertos"] += len(aciertos)
            resultados["rendimiento_por_año"][año]["predicciones"] += top_n

        self._mostrar_resultados(resultados, top_n)

        return resultados

    def _mostrar_resultados(self, resultados, top_n):
        """Muestra resultados del backtesting."""
        print(f"\nResultados:")
        print(f"  Sorteos evaluados: {resultados['total_sorteos']}")
        print(f"  Aciertos totales: {resultados['aciertos_totales']}")
        print(f"  Predicciones totales: {resultados['total_sorteos'] * top_n}")

        if resultados["total_sorteos"] > 0:
            tasa_acierto = resultados["aciertos_totales"] / (
                resultados["total_sorteos"] * top_n
            )
            print(f"  Tasa de acierto: {tasa_acierto:.2%}")

            # Tasa aleatoria esperada
            tasa_aleatoria = top_n / 49  # Para La Primitiva
            print(f"  Tasa aleatoria esperada: {tasa_aleatoria:.2%}")

            if tasa_acierto > tasa_acierto:
                print(f"  Mejora sobre azar: +{(tasa_acierto - tasa_aleatoria):.2%}")

        print(f"\nDistribución de aciertos:")
        for cantidad, veces in sorted(resultados["aciertos_por_cantidad"].items()):
            if veces > 0:
                print(
                    f"  {cantidad} aciertos: {veces} veces ({veces / resultados['total_sorteos']:.1%})"
                )

        print(f"\nTop 10 números más predichos correctamente:")
        top_numeros = sorted(
            resultados["aciertos_por_numero"].items(), key=lambda x: x[1], reverse=True
        )[:10]
        for num, veces in top_numeros:
            print(f"  Número {num:2d}: {veces} aciertos")

        print(f"\nRendimiento por año:")
        for año in sorted(resultados["rendimiento_por_año"].keys()):
            datos = resultados["rendimiento_por_año"][año]
            if datos["predicciones"] > 0:
                tasa = datos["aciertos"] / datos["predicciones"]
                print(
                    f"  {año}: {tasa:.2%} ({datos['aciertos']}/{datos['predicciones']})"
                )


def ejecutar_backtesting(juego_nombre: str, metodo: str = "basico"):
    """Ejecuta backtesting para un juego."""
    engine = BacktestingEngine(juego_nombre)

    if engine.juego_id is None:
        print(f"Error: Juego '{juego_nombre}' no encontrado")
        return

    print(f"Datos cargados: {len(engine.datos)} sorteos")

    if metodo == "basico":
        resultados = engine.backtesting_basico(ventana=20, top_n=6)
    elif metodo == "retrasos":
        resultados = engine.backtesting_retrasos(ventana=20, top_n=6)
    else:
        print(f"Método '{metodo}' no reconocido")
        return

    return resultados


def menu_backtesting():
    """Menú interactivo de backtesting."""
    print("\n" + "=" * 60)
    print("SISTEMA DE BACKTESTING")
    print("=" * 60)

    # Listar juegos
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    print("\nJuegos disponibles:")
    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    try:
        sel = input("\nSelecciona juego (número): ").strip()
        if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
            print("Opción no válida")
            return

        juego = juegos[int(sel) - 1]

        print("\nMétodos de backtesting:")
        print("  1. Básico (frecuencias recientes)")
        print("  2. Retrasos (números atrasados)")

        metodo_opcion = input("\nSelecciona método (1-2): ").strip()

        if metodo_opcion == "1":
            metodo = "basico"
        elif metodo_opcion == "2":
            metodo = "retrasos"
        else:
            print("Opción no válida")
            return

        ejecutar_backtesting(juego, metodo)

    except EOFError:
        print("\nSaliendo...")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Backtesting para predicciones de loterías"
    )
    parser.add_argument("--juego", type=str, help="Nombre del juego")
    parser.add_argument(
        "--metodo",
        type=str,
        default="basico",
        choices=["basico", "retrasos"],
        help="Método de backtesting",
    )
    parser.add_argument("--menu", action="store_true", help="Mostrar menú interactivo")

    args = parser.parse_args()

    if args.menu or (not args.juego):
        menu_backtesting()
    else:
        ejecutar_backtesting(args.juego, args.metodo)
