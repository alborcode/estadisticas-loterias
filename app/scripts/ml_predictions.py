#!/usr/bin/env python3
"""
Sistema de Machine Learning para predicciones avanzadas de loterías.
Implementa múltiples algoritmos: Regresión Logística, Random Forest, etc.
"""

import sqlite3
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from typing import List, Tuple, Dict, Any
import sys
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# ML Libraries
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


class MLPredictor:
    """Clase principal para predicciones con Machine Learning."""

    def __init__(self, juego_nombre: str):
        self.juego_nombre = juego_nombre
        self.juego_id = self._get_juego_id()
        self.datos = self._cargar_datos()
        self.modelos = {}
        self.scaler = StandardScaler()

    def _get_juego_id(self) -> int:
        """Obtiene el ID del juego."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (self.juego_nombre,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def _cargar_datos(self) -> pd.DataFrame:
        """Carga datos históricos en DataFrame."""
        conn = get_connection()
        query = """
            SELECT fecha, numeros_json, complementario, reintegro, joker, estrellas_json
            FROM sorteos 
            WHERE juego_id = ? 
            ORDER BY fecha ASC
        """
        df = pd.read_sql_query(query, conn, params=(self.juego_id,))
        conn.close()

        # Procesar números
        df["numeros"] = df["numeros_json"].apply(json.loads)
        df["fecha"] = pd.to_datetime(df["fecha"])

        # Crear características adicionales
        df["dia_semana"] = df["fecha"].dt.dayofweek
        df["mes"] = df["fecha"].dt.month
        df["dia_mes"] = df["fecha"].dt.day

        return df

    def preparar_datos_ml(self, ventana: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """Prepara datos para entrenamiento de ML."""
        print(f"Preparando datos con ventana de {ventana} sorteos...")

        X = []  # Características
        y = []  # Etiquetas (números ganadores)

        # Para cada sorteo (excepto los primeros 'ventana')
        for i in range(ventana, len(self.datos)):
            # Características: estadísticas de los últimos 'ventana' sorteos
            ventana_datos = self.datos.iloc[i - ventana : i]

            # 1. Frecuencias de números en ventana
            todos_numeros = []
            for numeros in ventana_datos["numeros"]:
                todos_numeros.extend(numeros)

            frecuencias = Counter(todos_numeros)

            # 2. Números que no han salido en ventana
            todos_posibles = (
                set(range(1, 50))
                if self.juego_nombre in ["La Primitiva", "Bonoloto"]
                else set(range(1, 55))
            )
            numeros_salidos = set(todos_numeros)
            numeros_no_salidos = list(todos_posibles - numeros_salidos)

            # 3. Retraso de cada número
            retrasos = {}
            for num in todos_posibles:
                ultimo_indice = -1
                for j in range(i - 1, max(0, i - ventana * 2) - 1, -1):
                    if num in self.datos.iloc[j]["numeros"]:
                        ultimo_indice = j
                        break
                retrasos[num] = (
                    i - ultimo_indice if ultimo_indice != -1 else ventana * 2
                )

            # Crear vector de características para este sorteo
            caracteristicas = []

            # Frecuencias normalizadas
            for num in range(1, 50):  # Para La Primitiva/Bonoloto
                if num in frecuencias:
                    caracteristicas.append(frecuencias[num] / ventana)
                else:
                    caracteristicas.append(0)

            # Retrasos normalizados
            for num in range(1, 50):
                caracteristicas.append(retrasos.get(num, ventana * 2) / (ventana * 2))

            # Números que no han salido (binario)
            for num in range(1, 50):
                caracteristicas.append(1 if num in numeros_no_salidos else 0)

            # Características temporales
            caracteristicas.append(ventana_datos["dia_semana"].mean() / 6)
            caracteristicas.append(ventana_datos["mes"].mean() / 12)
            caracteristicas.append(ventana_datos["dia_mes"].mean() / 31)

            X.append(caracteristicas)

            # Etiqueta: números ganadores (simplificado a probabilidades)
            # Para clasificación binaria: cada número es 1 si salió, 0 si no
            etiqueta = [
                1 if num in self.datos.iloc[i]["numeros"] else 0 for num in range(1, 50)
            ]
            y.append(etiqueta)

        return np.array(X), np.array(y)

    def entrenar_modelo_logistico(self, X: np.ndarray, y: np.ndarray):
        """Entrena modelo de regresión logística para cada número."""
        print("Entrenando modelo de Regresión Logística...")

        self.modelos["logistico"] = []

        # Entrenar un modelo para cada número (1-49)
        for num_idx in range(49):
            if num_idx % 10 == 0:
                print(f"  Entrenando modelo para número {num_idx + 1}...")

            # Modelo de regresión logística
            modelo = LogisticRegression(
                max_iter=1000, random_state=42, class_weight="balanced"
            )

            # Entrenar con etiquetas binarias para este número
            modelo.fit(X, y[:, num_idx])
            self.modelos["logistico"].append(modelo)

        print("[OK] Modelo de Regresión Logística entrenado")

    def entrenar_modelo_random_forest(self, X: np.ndarray, y: np.ndarray):
        """Entrena modelo Random Forest."""
        print("Entrenando modelo Random Forest...")

        self.modelos["random_forest"] = []

        # Entrenar un modelo para cada número
        for num_idx in range(49):
            if num_idx % 10 == 0:
                print(f"  Entrenando RF para número {num_idx + 1}...")

            modelo = RandomForestClassifier(
                n_estimators=50,
                max_depth=10,
                random_state=42,
                class_weight="balanced",
                n_jobs=-1,
            )

            modelo.fit(X, y[:, num_idx])
            self.modelos["random_forest"].append(modelo)

        print("[OK] Modelo Random Forest entrenado")

    def entrenar_modelo_gradient_boosting(self, X: np.ndarray, y: np.ndarray):
        """Entrena modelo Gradient Boosting."""
        print("Entrenando modelo Gradient Boosting...")

        self.modelos["gradient_boosting"] = []

        # Entrenar para los números más frecuentes (top 20)
        todos_numeros = []
        for numeros in self.datos["numeros"]:
            todos_numeros.extend(numeros)

        frecuencias = Counter(todos_numeros)
        numeros_top = [num for num, _ in frecuencias.most_common(20)]

        for num in numeros_top:
            num_idx = num - 1
            print(f"  Entrenando GB para número {num}...")

            modelo = GradientBoostingClassifier(
                n_estimators=50, max_depth=5, random_state=42
            )

            modelo.fit(X, y[:, num_idx])
            self.modelos["gradient_boosting"].append((num, modelo))

        print("[OK] Modelo Gradient Boosting entrenado")

    def predecir_logistico(self, top_n: int = 6) -> List[int]:
        """Predicciones con Regresión Logística."""
        if "logistico" not in self.modelos:
            print("Error: Modelo no entrenado")
            return []

        # Usar últimos datos para predicción
        ventana = 10
        ultima_ventana = self.datos.iloc[-ventana:]

        # Calcular características para predicción
        todos_numeros = []
        for numeros in ultima_ventana["numeros"]:
            todos_numeros.extend(numeros)

        frecuencias = Counter(todos_numeros)
        retrasos = {}
        for num in range(1, 50):
            ultimo_indice = -1
            for j in range(
                len(self.datos) - 1, max(0, len(self.datos) - ventana * 2) - 1, -1
            ):
                if num in self.datos.iloc[j]["numeros"]:
                    ultimo_indice = j
                    break
            retrasos[num] = (
                len(self.datos) - ultimo_indice if ultimo_indice != -1 else ventana * 2
            )

        # Crear vector de características
        caracteristicas = []
        for num in range(1, 50):
            caracteristicas.append(frecuencias.get(num, 0) / ventana)

        for num in range(1, 50):
            caracteristicas.append(retrasos.get(num, ventana * 2) / (ventana * 2))

        todos_posibles = set(range(1, 50))
        numeros_salidos = set(todos_numeros)
        for num in range(1, 50):
            caracteristicas.append(1 if num not in numeros_salidos else 0)

        caracteristicas.append(ultima_ventana["dia_semana"].mean() / 6)
        caracteristicas.append(ultima_ventana["mes"].mean() / 12)
        caracteristicas.append(ultima_ventana["dia_mes"].mean() / 31)

        X_pred = np.array([caracteristicas])

        # Predecir probabilidad para cada número
        probabilidades = []
        for num_idx, modelo in enumerate(self.modelos["logistico"]):
            prob = modelo.predict_proba(X_pred)[0][1]  # Probabilidad de clase 1
            probabilidades.append((num_idx + 1, prob))

        # Ordenar por probabilidad
        probabilidades.sort(key=lambda x: x[1], reverse=True)

        # Seleccionar top_n números
        prediccion = [num for num, _ in probabilidades[:top_n]]
        prediccion.sort()

        return prediccion

    def predecir_random_forest(self, top_n: int = 6) -> List[int]:
        """Predicciones con Random Forest."""
        if "random_forest" not in self.modelos:
            print("Error: Modelo no entrenado")
            return []

        # Similar a logistico pero con Random Forest
        ventana = 10
        ultima_ventana = self.datos.iloc[-ventana:]

        todos_numeros = []
        for numeros in ultima_ventana["numeros"]:
            todos_numeros.extend(numeros)

        frecuencias = Counter(todos_numeros)
        retrasos = {}
        for num in range(1, 50):
            ultimo_indice = -1
            for j in range(
                len(self.datos) - 1, max(0, len(self.datos) - ventana * 2) - 1, -1
            ):
                if num in self.datos.iloc[j]["numeros"]:
                    ultimo_indice = j
                    break
            retrasos[num] = (
                len(self.datos) - ultimo_indice if ultimo_indice != -1 else ventana * 2
            )

        caracteristicas = []
        for num in range(1, 50):
            caracteristicas.append(frecuencias.get(num, 0) / ventana)

        for num in range(1, 50):
            caracteristicas.append(retrasos.get(num, ventana * 2) / (ventana * 2))

        todos_posibles = set(range(1, 50))
        numeros_salidos = set(todos_numeros)
        for num in range(1, 50):
            caracteristicas.append(1 if num not in numeros_salidos else 0)

        caracteristicas.append(ultima_ventana["dia_semana"].mean() / 6)
        caracteristicas.append(ultima_ventana["mes"].mean() / 12)
        caracteristicas.append(ultima_ventana["dia_mes"].mean() / 31)

        X_pred = np.array([caracteristicas])

        probabilidades = []
        for num_idx, modelo in enumerate(self.modelos["random_forest"]):
            prob = modelo.predict_proba(X_pred)[0][1]
            probabilidades.append((num_idx + 1, prob))

        probabilidades.sort(key=lambda x: x[1], reverse=True)
        prediccion = [num for num, _ in probabilidades[:top_n]]
        prediccion.sort()

        return prediccion

    def predecir_gradient_boosting(self, top_n: int = 6) -> List[int]:
        """Predicciones con Gradient Boosting."""
        if "gradient_boosting" not in self.modelos:
            print("Error: Modelo no entrenado")
            return []

        # Similar a los anteriores pero solo para números top
        ventana = 10
        ultima_ventana = self.datos.iloc[-ventana:]

        todos_numeros = []
        for numeros in ultima_ventana["numeros"]:
            todos_numeros.extend(numeros)

        frecuencias = Counter(todos_numeros)
        retrasos = {}
        for num in range(1, 50):
            ultimo_indice = -1
            for j in range(
                len(self.datos) - 1, max(0, len(self.datos) - ventana * 2) - 1, -1
            ):
                if num in self.datos.iloc[j]["numeros"]:
                    ultimo_indice = j
                    break
            retrasos[num] = (
                len(self.datos) - ultimo_indice if ultimo_indice != -1 else ventana * 2
            )

        caracteristicas = []
        for num in range(1, 50):
            caracteristicas.append(frecuencias.get(num, 0) / ventana)

        for num in range(1, 50):
            caracteristicas.append(retrasos.get(num, ventana * 2) / (ventana * 2))

        todos_posibles = set(range(1, 50))
        numeros_salidos = set(todos_numeros)
        for num in range(1, 50):
            caracteristicas.append(1 if num not in numeros_salidos else 0)

        caracteristicas.append(ultima_ventana["dia_semana"].mean() / 6)
        caracteristicas.append(ultima_ventana["mes"].mean() / 12)
        caracteristicas.append(ultima_ventana["dia_mes"].mean() / 31)

        X_pred = np.array([caracteristicas])

        probabilidades = []
        for num, modelo in self.modelos["gradient_boosting"]:
            prob = modelo.predict_proba(X_pred)[0][1]
            probabilidades.append((num, prob))

        # Añadir números no entrenados con probabilidad baja
        numeros_entrenados = [num for num, _ in probabilidades]
        for num in range(1, 50):
            if num not in numeros_entrenados:
                probabilidades.append((num, 0.01))

        probabilidades.sort(key=lambda x: x[1], reverse=True)
        prediccion = [num for num, _ in probabilidades[:top_n]]
        prediccion.sort()

        return prediccion

    def predecir_ensemble(self, top_n: int = 6) -> List[int]:
        """Predicción combinando múltiples modelos (ensemble)."""
        print("Generando predicción ensemble (combinando modelos)...")

        predicciones = {}

        if "logistico" in self.modelos:
            pred_log = self.predecir_logistico(top_n=15)
            for i, num in enumerate(pred_log):
                predicciones[num] = predicciones.get(num, 0) + (15 - i)

        if "random_forest" in self.modelos:
            pred_rf = self.predecir_random_forest(top_n=15)
            for i, num in enumerate(pred_rf):
                predicciones[num] = predicciones.get(num, 0) + (15 - i)

        if "gradient_boosting" in self.modelos:
            pred_gb = self.predecir_gradient_boosting(top_n=15)
            for i, num in enumerate(pred_gb):
                predicciones[num] = predicciones.get(num, 0) + (15 - i)

        # Ordenar por puntuación
        numeros_ordenados = sorted(
            predicciones.items(), key=lambda x: x[1], reverse=True
        )
        prediccion = [num for num, _ in numeros_ordenados[:top_n]]
        prediccion.sort()

        return prediccion

    def guardar_modelos(self, directorio: str = "models"):
        """Guarda los modelos entrenados."""
        os.makedirs(directorio, exist_ok=True)

        for nombre, modelo in self.modelos.items():
            if isinstance(modelo, list):
                for i, m in enumerate(modelo):
                    if isinstance(m, tuple):
                        num, mod = m
                        archivo = os.path.join(
                            directorio, f"{self.juego_nombre}_{nombre}_{num}.pkl"
                        )
                        with open(archivo, "wb") as f:
                            pickle.dump(mod, f)
                    else:
                        archivo = os.path.join(
                            directorio, f"{self.juego_nombre}_{nombre}_{i}.pkl"
                        )
                        with open(archivo, "wb") as f:
                            pickle.dump(m, f)
            else:
                archivo = os.path.join(directorio, f"{self.juego_nombre}_{nombre}.pkl")
                with open(archivo, "wb") as f:
                    pickle.dump(modelo, f)

        print("[OK] Modelos guardados en", directorio + "/")

    def cargar_modelos(self, directorio: str = "models"):
        """Carga modelos previamente entrenados."""
        self.modelos = {}

        # Buscar archivos de modelos
        for archivo in os.listdir(directorio):
            if archivo.startswith(self.juego_nombre) and archivo.endswith(".pkl"):
                partes = archivo.replace(".pkl", "").split("_")
                nombre_modelo = partes[1]

                with open(os.path.join(directorio, archivo), "rb") as f:
                    modelo = pickle.load(f)

                if nombre_modelo not in self.modelos:
                    self.modelos[nombre_modelo] = []

                if nombre_modelo in ["logistico", "random_forest"]:
                    self.modelos[nombre_modelo].append(modelo)
                elif nombre_modelo == "gradient_boosting":
                    num = int(partes[2])
                    self.modelos[nombre_modelo].append((num, modelo))

        print(f"[OK] Modelos cargados desde {directorio}/")


def entrenar_y_predecir(
    juego_nombre: str, tipo_modelo: str = "ensemble", top_n: int = 6
):
    """Función principal para entrenar y generar predicciones."""
    print(f"\n{'=' * 60}")
    print(f"MACHINE LEARNING - {juego_nombre.upper()}")
    print(f"{'=' * 60}")

    # Crear predictor
    predictor = MLPredictor(juego_nombre)

    if predictor.juego_id is None:
        print(f"Error: Juego '{juego_nombre}' no encontrado")
        return []

    print(f"Datos cargados: {len(predictor.datos)} sorteos")

    # Verificar si hay modelos guardados
    models_dir = "models"
    models_existentes = False
    if os.path.exists(models_dir):
        archivos = [f for f in os.listdir(models_dir) if f.startswith(juego_nombre)]
        models_existentes = len(archivos) > 0

    # Preguntar si entrenar o cargar
    if models_existentes:
        print("\nModelos encontrados:")
        print("  1. Cargar modelos existentes (rápido)")
        print("  2. Entrenar nuevos modelos (lento, ~2-5 minutos)")

        try:
            opcion = input("\nSelecciona opción (1-2): ").strip()
        except EOFError:
            opcion = "1"

        if opcion == "1":
            predictor.cargar_modelos(models_dir)
        else:
            # Entrenar modelos
            print("\nPreparando datos para entrenamiento...")
            X, y = predictor.preparar_datos_ml(ventana=10)
            print(
                f"Datos preparados: {X.shape[0]} muestras, {X.shape[1]} características"
            )

            if tipo_modelo in ["logistico", "ensemble"]:
                predictor.entrenar_modelo_logistico(X, y)

            if tipo_modelo in ["random_forest", "ensemble"]:
                predictor.entrenar_modelo_random_forest(X, y)

            if tipo_modelo in ["gradient_boosting", "ensemble"]:
                predictor.entrenar_modelo_gradient_boosting(X, y)

            predictor.guardar_modelos(models_dir)
    else:
        print("\nNo se encontraron modelos guardados.")
        print("Entrenando nuevos modelos (esto puede tomar 2-5 minutos)...")

        # Entrenar modelos
        X, y = predictor.preparar_datos_ml(ventana=10)
        print(f"Datos preparados: {X.shape[0]} muestras, {X.shape[1]} características")

        if tipo_modelo in ["logistico", "ensemble"]:
            predictor.entrenar_modelo_logistico(X, y)

        if tipo_modelo in ["random_forest", "ensemble"]:
            predictor.entrenar_modelo_random_forest(X, y)

        if tipo_modelo in ["gradient_boosting", "ensemble"]:
            predictor.entrenar_modelo_gradient_boosting(X, y)

        predictor.guardar_modelos(models_dir)

    # Generar predicción
    print(f"\n{'=' * 60}")
    print(f"PREDICCIÓN CON {tipo_modelo.upper()}")
    print(f"{'=' * 60}")

    if tipo_modelo == "logistico":
        prediccion = predictor.predecir_logistico(top_n)
    elif tipo_modelo == "random_forest":
        prediccion = predictor.predecir_random_forest(top_n)
    elif tipo_modelo == "gradient_boosting":
        prediccion = predictor.predecir_gradient_boosting(top_n)
    else:  # ensemble
        prediccion = predictor.predecir_ensemble(top_n)

    print(f"\nNúmeros predichos: {prediccion}")
    print(f"\nExplicación:")
    print(f"  - Modelo: {tipo_modelo}")
    print(f"  - Datos históricos: {len(predictor.datos)} sorteos")
    print(f"  - Características: frecuencias, retrasos, patrones temporales")
    print(
        f"  - NOTA: Las loterías son eventos aleatorios, esto es solo análisis estadístico"
    )

    return prediccion


def menu_ml():
    """Menú interactivo para Machine Learning."""
    print("\n" + "=" * 60)
    print("SISTEMA DE MACHINE LEARNING PARA LOTERÍAS")
    print("=" * 60)

    # Listar juegos disponibles
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    print("\nJuegos disponibles:")
    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    try:
        opcion_juego = input("\nSelecciona juego (número): ").strip()
        if (
            not opcion_juego.isdigit()
            or int(opcion_juego) < 1
            or int(opcion_juego) > len(juegos)
        ):
            print("Opción no válida")
            return

        juego_seleccionado = juegos[int(opcion_juego) - 1]

        print(f"\nModelos disponibles para {juego_seleccionado}:")
        print("  1. Regresión Logística (rápido, probabilístico)")
        print("  2. Random Forest (balanceado)")
        print("  3. Gradient Boosting (preciso, lento)")
        print("  4. Ensemble (combina todos - RECOMENDADO)")

        opcion_modelo = input("\nSelecciona modelo (1-4): ").strip()

        modelos = {
            "1": "logistico",
            "2": "random_forest",
            "3": "gradient_boosting",
            "4": "ensemble",
        }

        if opcion_modelo not in modelos:
            print("Opción no válida")
            return

        modelo_seleccionado = modelos[opcion_modelo]

        try:
            top_n = input("\n¿Cuántos números predecir? (default 6): ").strip()
            top_n = int(top_n) if top_n else 6
        except:
            top_n = 6

        # Ejecutar predicción
        prediccion = entrenar_y_predecir(juego_seleccionado, modelo_seleccionado, top_n)

        if prediccion:
            print(f"\n{'=' * 60}")
            print(f"RESULTADO FINAL")
            print(f"{'=' * 60}")
            print(f"Juego: {juego_seleccionado}")
            print(f"Modelo: {modelo_seleccionado}")
            print(f"Números predichos: {prediccion}")
            print(f"\n¡Buena suerte! 🍀")

    except EOFError:
        print("\nEntrada no disponible en modo no interactivo")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Machine Learning para predicciones de loterías"
    )
    parser.add_argument("--juego", type=str, help="Nombre del juego")
    parser.add_argument(
        "--modelo",
        type=str,
        default="ensemble",
        choices=["logistico", "random_forest", "gradient_boosting", "ensemble"],
        help="Tipo de modelo ML",
    )
    parser.add_argument(
        "--numeros", type=int, default=6, help="Cantidad de números a predecir"
    )
    parser.add_argument("--menu", action="store_true", help="Mostrar menú interactivo")

    args = parser.parse_args()

    if args.menu or (not args.juego):
        menu_ml()
    else:
        entrenar_y_predecir(args.juego, args.modelo, args.numeros)
