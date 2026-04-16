#!/usr/bin/env python3
"""
Backtesting avanzado para validar modelos predictivos.
Incluye validación cruzada temporal y métricas detalladas.
"""

import numpy as np
import pandas as pd
import json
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


class BacktestingAvanzado:
    """Sistema avanzado de backtesting."""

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

    def validacion_cruzada_temporal(self, modelo_func, n_splits=5, ventana=20, top_n=6):
        """
        Validación cruzada respetando orden temporal.

        Args:
            modelo_func: Función que entrena y predice
            n_splits: Número de divisiones temporales
            ventana: Tamaño de ventana para características
            top_n: Números a predecir
        """
        print(f"\n{'=' * 60}")
        print(f"VALIDACIÓN CRUZADA TEMPORAL - {self.juego_nombre}")
        print(f"{'=' * 60}")
        print(f"Splits: {n_splits}")
        print(f"Ventana: {ventana} sorteos")
        print(f"Predicciones por sorteo: {top_n}")

        resultados = {"scores": [], "aciertos_por_split": [], "rendimiento_por_año": {}}

        # Dividir datos en splits temporales
        tamaño_split = len(self.datos) // n_splits

        for split in range(n_splits - 1):  # Último split es para test final
            print(f"\n--- Split {split + 1}/{n_splits - 1} ---")

            # Datos de entrenamiento: todo antes del split actual
            train_end = (split + 1) * tamaño_split
            datos_train = self.datos.iloc[:train_end]

            # Datos de test: siguiente split
            test_start = train_end
            test_end = min((split + 2) * tamaño_split, len(self.datos))
            datos_test = self.datos.iloc[test_start:test_end]

            print(
                f"  Train: {len(datos_train)} sorteos ({datos_train['fecha'].min()} a {datos_train['fecha'].max()})"
            )
            print(
                f"  Test:  {len(datos_test)} sorteos ({datos_test['fecha'].min()} a {datos_test['fecha'].max()})"
            )

            # Entrenar y evaluar
            score = self._evaluar_split(
                datos_train, datos_test, modelo_func, ventana, top_n
            )
            resultados["scores"].append(score)
            resultados["aciertos_por_split"].append(score["aciertos_totales"])

            # Acumular por año
            for año, datos in score["rendimiento_por_año"].items():
                if año not in resultados["rendimiento_por_año"]:
                    resultados["rendimiento_por_año"][año] = {
                        "aciertos": 0,
                        "predicciones": 0,
                    }
                resultados["rendimiento_por_año"][año]["aciertos"] += datos["aciertos"]
                resultados["rendimiento_por_año"][año]["predicciones"] += datos[
                    "predicciones"
                ]

        # Calcular métricas globales
        self._mostrar_resultados_cv(resultados, top_n)

        return resultados

    def _evaluar_split(self, datos_train, datos_test, modelo_func, ventana, top_n):
        """Evalúa un split específico."""
        # Entrenar modelo (simplificado - en realidad necesitaríamos un modelo real)
        # Por ahora usamos frecuencias recientes como modelo simple

        aciertos_totales = 0
        predicciones_totales = 0
        rendimiento_por_año = {}

        # Usar ventana deslizante para predicciones
        for i in range(ventana, len(datos_test) - 1):
            # Datos hasta el momento i
            ventana_datos = pd.concat([datos_train, datos_test.iloc[:i]])

            # Calcular frecuencias
            todos_numeros = []
            for numeros in ventana_datos["numeros"].iloc[-ventana:]:
                todos_numeros.extend(numeros)

            frecuencias = Counter(todos_numeros)
            prediccion = [num for num, _ in frecuencias.most_common(top_n)]

            # Sorteo real
            real = datos_test.iloc[i + 1]["numeros"]

            # Calcular aciertos
            aciertos = set(prediccion) & set(real)

            aciertos_totales += len(aciertos)
            predicciones_totales += top_n

            # Por año
            año = datos_test.iloc[i + 1]["fecha"].year
            if año not in rendimiento_por_año:
                rendimiento_por_año[año] = {"aciertos": 0, "predicciones": 0}
            rendimiento_por_año[año]["aciertos"] += len(aciertos)
            rendimiento_por_año[año]["predicciones"] += top_n

        score = {
            "aciertos_totales": aciertos_totales,
            "predicciones_totales": predicciones_totales,
            "tasa_acierto": aciertos_totales / predicciones_totales
            if predicciones_totales > 0
            else 0,
            "rendimiento_por_año": rendimiento_por_año,
        }

        print(
            f"  Score: {score['tasa_acierto']:.2%} ({score['aciertos_totales']}/{score['predicciones_totales']})"
        )

        return score

    def _mostrar_resultados_cv(self, resultados, top_n):
        """Muestra resultados de validación cruzada."""
        print(f"\n{'=' * 60}")
        print("RESULTADOS VALIDACIÓN CRUZADA")
        print(f"{'=' * 60}")

        scores = resultados["scores"]

        # Métricas globales
        tasa_media = np.mean([s["tasa_acierto"] for s in scores])
        tasa_std = np.std([s["tasa_acierto"] for s in scores])

        print(f"\nTasa de acierto promedio: {tasa_media:.2%} ± {tasa_std:.2%}")

        # Tasa aleatoria esperada
        tasa_aleatoria = top_n / 49  # Para La Primitiva/Bonoloto
        print(f"Tasa aleatoria esperada: {tasa_aleatoria:.2%}")

        if tasa_media > tasa_aleatoria:
            print(f"Mejora sobre azar: +{(tasa_media - tasa_aleatoria):.2%}")
        else:
            print(f"Peor que azar: {(tasa_media - tasa_aleatoria):.2%}")

        # Detalle por split
        print(f"\nDetalle por split:")
        for i, score in enumerate(scores):
            print(
                f"  Split {i + 1}: {score['tasa_acierto']:.2%} "
                f"({score['aciertos_totales']}/{score['predicciones_totales']})"
            )

        # Rendimiento por año
        print(f"\nRendimiento por año (promedio):")
        años = sorted(resultados["rendimiento_por_año"].keys())
        for año in años:
            datos = resultados["rendimiento_por_año"][año]
            if datos["predicciones"] > 0:
                tasa = datos["aciertos"] / datos["predicciones"]
                print(
                    f"  {año}: {tasa:.2%} ({datos['aciertos']}/{datos['predicciones']})"
                )

    def comparar_modelos(self, modelos_dict, ventana=20, top_n=6):
        """
        Compara múltiples modelos.

        Args:
            modelos_dict: Dict con nombre -> función de predicción
        """
        print(f"\n{'=' * 60}")
        print(f"COMPARACIÓN DE MODELOS - {self.juego_nombre}")
        print(f"{'=' * 60}")

        resultados = {}

        for nombre_modelo, modelo_func in modelos_dict.items():
            print(f"\nEvaluando {nombre_modelo}...")

            # Usar validación cruzada
            score = self.validacion_cruzada_temporal(
                modelo_func, n_splits=3, ventana=ventana, top_n=top_n
            )

            tasa_media = np.mean([s["tasa_acierto"] for s in score["scores"]])
            resultados[nombre_modelo] = {"tasa_media": tasa_media, "detalles": score}

        # Mostrar comparación
        print(f"\n{'=' * 60}")
        print("RESULTADOS COMPARACIÓN")
        print(f"{'=' * 60}")

        # Ordenar por tasa de acierto
        modelos_ordenados = sorted(
            resultados.items(), key=lambda x: x[1]["tasa_media"], reverse=True
        )

        print(f"\nRanking de modelos:")
        for i, (nombre, datos) in enumerate(modelos_ordenados):
            print(f"  {i + 1}. {nombre}: {datos['tasa_media']:.2%}")

        # Modelo ganador
        mejor_modelo = modelos_ordenados[0][0]
        mejor_tasa = modelos_ordenados[0][1]["tasa_media"]

        print(f"\nModelo ganador: {mejor_modelo} ({mejor_tasa:.2%})")

        return resultados

    def analisis_errores(self, modelo_func, ventana=20, top_n=6):
        """
        Analiza los errores del modelo.

        Args:
            modelo_func: Función de predicción
            ventana: Ventana para características
            top_n: Números a predecir
        """
        print(f"\n{'=' * 60}")
        print(f"ANÁLISIS DE ERRORES - {self.juego_nombre}")
        print(f"{'=' * 60}")

        errores = {
            "falsos_positivos": [],  # Predichos pero no salieron
            "falsos_negativos": [],  # Salieron pero no predichos
            "aciertos": [],
        }

        # Evaluar en últimos 100 sorteos
        inicio = max(0, len(self.datos) - 100)

        for i in range(inicio, len(self.datos) - 1):
            # Datos hasta el momento i
            ventana_datos = self.datos.iloc[max(0, i - ventana) : i]

            # Predecir (usando frecuencias)
            todos_numeros = []
            for numeros in ventana_datos["numeros"]:
                todos_numeros.extend(numeros)

            frecuencias = Counter(todos_numeros)
            prediccion = [num for num, _ in frecuencias.most_common(top_n)]

            # Sorteo real
            real = self.datos.iloc[i + 1]["numeros"]

            # Analizar errores
            for num in prediccion:
                if num not in real:
                    errores["falsos_positivos"].append(num)

            for num in real:
                if num not in prediccion:
                    errores["falsos_negativos"].append(num)

            for num in set(prediccion) & set(real):
                errores["aciertos"].append(num)

        # Mostrar resultados
        print(f"\nEstadísticas de errores:")
        print(
            f"  Falsos positivos (predichos pero no salieron): {len(errores['falsos_positivos'])}"
        )
        print(
            f"  Falsos negativos (salieron pero no predichos): {len(errores['falsos_negativos'])}"
        )
        print(f"  Aciertos: {len(errores['aciertos'])}")

        # Números más problemáticos
        print(f"\nNúmeros más predichos incorrectamente (falsos positivos):")
        fp_counter = Counter(errores["falsos_positivos"])
        for num, count in fp_counter.most_common(10):
            print(f"  Número {num:2d}: {count} veces")

        print(f"\nNúmeros más fallados (falsos negativos):")
        fn_counter = Counter(errores["falsos_negativos"])
        for num, count in fn_counter.most_common(10):
            print(f"  Número {num:2d}: {count} veces")

        return errores


def modelo_frecuencias(datos, ventana=20, top_n=6):
    """Modelo simple basado en frecuencias."""
    # Implementación simplificada
    return [1, 2, 3, 4, 5, 6]  # Placeholder


def modelo_retrasos(datos, ventana=20, top_n=6):
    """Modelo basado en retrasos."""
    # Implementación simplificada
    return [10, 11, 12, 13, 14, 15]  # Placeholder


def ejecutar_backtesting_avanzado(juego_nombre: str):
    """Ejecuta backtesting avanzado."""
    engine = BacktestingAvanzado(juego_nombre)

    if engine.juego_id is None:
        print(f"Error: Juego '{juego_nombre}' no encontrado")
        return

    print(f"Datos cargados: {len(engine.datos)} sorteos")

    # Definir modelos a comparar
    modelos = {"Frecuencias": modelo_frecuencias, "Retrasos": modelo_retrasos}

    # Comparar modelos
    resultados = engine.comparar_modelos(modelos, ventana=20, top_n=6)

    # Análisis de errores del mejor modelo
    engine.analisis_errores(modelo_frecuencias, ventana=20, top_n=6)

    return resultados


def menu_backtesting_avanzado():
    """Menú interactivo de backtesting avanzado."""
    print("\n" + "=" * 60)
    print("BACKTESTING AVANZADO")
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

        print("\nOpciones:")
        print("  1. Validación cruzada temporal")
        print("  2. Comparar modelos")
        print("  3. Análisis de errores")

        opcion = input("\nSelecciona opción (1-3): ").strip()

        engine = BacktestingAvanzado(juego)

        if opcion == "1":
            engine.validacion_cruzada_temporal(modelo_frecuencias, n_splits=5)
        elif opcion == "2":
            modelos = {"Frecuencias": modelo_frecuencias, "Retrasos": modelo_retrasos}
            engine.comparar_modelos(modelos)
        elif opcion == "3":
            engine.analisis_errores(modelo_frecuencias)
        else:
            print("Opción no válida")

    except EOFError:
        print("\nSaliendo...")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Backtesting avanzado para loterías")
    parser.add_argument("--juego", type=str, help="Nombre del juego")
    parser.add_argument("--menu", action="store_true", help="Mostrar menú interactivo")

    args = parser.parse_args()

    if args.menu or (not args.juego):
        menu_backtesting_avanzado()
    else:
        ejecutar_backtesting_avanzado(args.juego)
