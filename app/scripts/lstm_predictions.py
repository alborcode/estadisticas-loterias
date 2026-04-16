#!/usr/bin/env python3
"""
Sistema de predicciones con LSTM (Long Short-Term Memory) usando PyTorch.
Red neuronal recurrente especializada en secuencias temporales.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
import json
from datetime import datetime
from typing import List, Tuple, Dict, Any
import sys
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


class LotteryDataset(Dataset):
    """Dataset para datos de lotería."""

    def __init__(self, datos, secuencia_length=20):
        self.datos = datos
        self.secuencia_length = secuencia_length

    def __len__(self):
        return len(self.datos) - self.secuencia_length

    def __getitem__(self, idx):
        # Secuencia de entrada (últimos 'secuencia_length' sorteos)
        secuencia = self.datos[idx : idx + self.secuencia_length]

        # Sorteo objetivo (siguiente)
        objetivo = self.datos[idx + self.secuencia_length]

        return torch.FloatTensor(secuencia), torch.FloatTensor(objetivo)


class LSTMLottery(nn.Module):
    """Modelo LSTM para predicción de loterías."""

    def __init__(self, input_size=49, hidden_size=128, num_layers=2, output_size=49):
        super(LSTMLottery, self).__init__()

        self.hidden_size = hidden_size
        self.num_layers = num_layers

        # Capa LSTM
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2,
        )

        # Capas fully connected
        self.fc1 = nn.Linear(hidden_size, 64)
        self.fc2 = nn.Linear(64, output_size)
        self.dropout = nn.Dropout(0.2)
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # Inicializar estado oculto
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_size).to(x.device)

        # LSTM
        out, _ = self.lstm(x, (h0, c0))

        # Tomar la última salida
        out = out[:, -1, :]

        # Capas fully connected
        out = self.fc1(out)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        out = self.sigmoid(out)

        return out


class LSTMPredictor:
    """Clase principal para predicciones con LSTM."""

    def __init__(self, juego_nombre: str):
        self.juego_nombre = juego_nombre
        self.juego_id = self._get_juego_id()
        self.datos = self._cargar_datos()
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def _get_juego_id(self) -> int:
        """Obtiene el ID del juego."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (self.juego_nombre,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    def _cargar_datos(self) -> np.ndarray:
        """Carga datos históricos y los convierte a formato one-hot."""
        conn = get_connection()
        query = """
            SELECT numeros_json
            FROM sorteos 
            WHERE juego_id = ? 
            ORDER BY fecha ASC
        """
        df = pd.read_sql_query(query, conn, params=(self.juego_id,))
        conn.close()

        # Determinar rango de números
        if "Euromillones" in self.juego_nombre:
            max_num = 50
        elif "Bonoloto" in self.juego_nombre:
            max_num = 49
        else:
            max_num = 49

        # Convertir a one-hot encoding
        datos_one_hot = []
        for numeros_json in df["numeros_json"]:
            numeros = json.loads(numeros_json)
            vector = np.zeros(max_num)
            for num in numeros:
                if 1 <= num <= max_num:
                    vector[num - 1] = 1
            datos_one_hot.append(vector)

        return np.array(datos_one_hot)

    def preparar_datos(self, secuencia_length=20, train_ratio=0.8):
        """Prepara datos para entrenamiento."""
        print(f"Preparando datos con secuencia de {secuencia_length} sorteos...")

        # Crear dataset
        dataset = LotteryDataset(self.datos, secuencia_length)

        # Dividir en train/test
        train_size = int(len(dataset) * train_ratio)
        test_size = len(dataset) - train_size

        train_dataset, test_dataset = torch.utils.data.random_split(
            dataset, [train_size, test_size]
        )

        # Crear data loaders
        train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
        test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)

        print(f"Datos preparados: {len(train_dataset)} train, {len(test_dataset)} test")

        return train_loader, test_loader

    def entrenar(self, secuencia_length=20, epochs=50, lr=0.001):
        """Entrena el modelo LSTM."""
        print(f"\nEntrenando modelo LSTM para {self.juego_nombre}...")
        print(f"Dispositivo: {self.device}")

        # Determinar tamaño de entrada
        input_size = self.datos.shape[1]

        # Crear modelo
        self.model = LSTMLottery(
            input_size=input_size, hidden_size=128, num_layers=2, output_size=input_size
        ).to(self.device)

        # Preparar datos
        train_loader, test_loader = self.preparar_datos(secuencia_length)

        # Función de pérdida y optimizador
        criterion = nn.BCELoss()  # Binary Cross Entropy para clasificación multi-label
        optimizer = optim.Adam(self.model.parameters(), lr=lr)

        # Historial de entrenamiento
        history = {"train_loss": [], "test_loss": [], "test_accuracy": []}

        # Entrenamiento
        for epoch in range(epochs):
            # Fase de entrenamiento
            self.model.train()
            train_loss = 0.0

            for batch_x, batch_y in train_loader:
                batch_x = batch_x.to(self.device)
                batch_y = batch_y.to(self.device)

                optimizer.zero_grad()
                outputs = self.model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()

                train_loss += loss.item()

            # Fase de evaluación
            self.model.eval()
            test_loss = 0.0
            correct = 0
            total = 0

            with torch.no_grad():
                for batch_x, batch_y in test_loader:
                    batch_x = batch_x.to(self.device)
                    batch_y = batch_y.to(self.device)

                    outputs = self.model(batch_x)
                    loss = criterion(outputs, batch_y)
                    test_loss += loss.item()

                    # Calcular precisión
                    predicted = (outputs > 0.5).float()
                    correct += (predicted == batch_y).sum().item()
                    total += batch_y.numel()

            # Guardar historial
            avg_train_loss = train_loss / len(train_loader)
            avg_test_loss = test_loss / len(test_loader)
            accuracy = correct / total

            history["train_loss"].append(avg_train_loss)
            history["test_loss"].append(avg_test_loss)
            history["test_accuracy"].append(accuracy)

            if (epoch + 1) % 10 == 0:
                print(
                    f"Epoch [{epoch + 1}/{epochs}], "
                    f"Train Loss: {avg_train_loss:.4f}, "
                    f"Test Loss: {avg_test_loss:.4f}, "
                    f"Accuracy: {accuracy:.4f}"
                )

        print(f"\nEntrenamiento completado!")
        print(f"Precisión final en test: {history['test_accuracy'][-1]:.4f}")

        return history

    def predecir(self, secuencia_length=20, top_n=6):
        """Genera predicciones usando el modelo entrenado."""
        if self.model is None:
            print("Error: Modelo no entrenado")
            return []

        print(f"\nGenerando predicción LSTM para {self.juego_nombre}...")

        self.model.eval()

        # Tomar los últimos 'secuencia_length' sorteos
        ultima_secuencia = self.datos[-secuencia_length:]
        secuencia_tensor = (
            torch.FloatTensor(ultima_secuencia).unsqueeze(0).to(self.device)
        )

        # Predecir
        with torch.no_grad():
            prediccion = self.model(secuencia_tensor)
            prediccion = prediccion.cpu().numpy()[0]

        # Obtener los 'top_n' números con mayor probabilidad
        indices = np.argsort(prediccion)[::-1][:top_n]
        numeros_predichos = [int(idx + 1) for idx in indices]
        numeros_predichos.sort()

        # Mostrar probabilidades
        print(f"\nProbabilidades por número:")
        for idx in np.argsort(prediccion)[::-1][:15]:
            num = idx + 1
            prob = prediccion[idx]
            print(f"  Número {num:2d}: {prob:.3f}")

        return numeros_predichos

    def guardar_modelo(self, directorio="models"):
        """Guarda el modelo entrenado."""
        if self.model is None:
            print("Error: No hay modelo para guardar")
            return

        import os

        os.makedirs(directorio, exist_ok=True)

        archivo = os.path.join(directorio, f"{self.juego_nombre}_lstm.pth")
        torch.save(
            {
                "model_state_dict": self.model.state_dict(),
                "input_size": self.datos.shape[1],
                "juego_nombre": self.juego_nombre,
            },
            archivo,
        )

        print(f"Modelo guardado en {archivo}")

    def cargar_modelo(self, directorio="models"):
        """Carga un modelo previamente entrenado."""
        import os

        archivo = os.path.join(directorio, f"{self.juego_nombre}_lstm.pth")

        if not os.path.exists(archivo):
            print(f"Error: No se encontró modelo en {archivo}")
            return False

        # Determinar tamaño de entrada
        input_size = self.datos.shape[1]

        # Crear modelo
        self.model = LSTMLottery(
            input_size=input_size, hidden_size=128, num_layers=2, output_size=input_size
        ).to(self.device)

        # Cargar pesos
        checkpoint = torch.load(archivo, map_location=self.device)
        self.model.load_state_dict(checkpoint["model_state_dict"])

        print(f"Modelo cargado desde {archivo}")
        return True


def entrenar_y_predecir_lstm(
    juego_nombre: str, secuencia_length=20, epochs=50, top_n=6
):
    """Función principal para entrenar y predecir con LSTM."""
    print(f"\n{'=' * 60}")
    print(f"LSTM PREDICTIONS - {juego_nombre.upper()}")
    print(f"{'=' * 60}")

    # Crear predictor
    predictor = LSTMPredictor(juego_nombre)

    if predictor.juego_id is None:
        print(f"Error: Juego '{juego_nombre}' no encontrado")
        return []

    print(f"Datos cargados: {len(predictor.datos)} sorteos")
    print(f"Rango de números: 1-{predictor.datos.shape[1]}")

    # Verificar si hay modelo guardado
    import os

    models_dir = "models"
    modelo_path = os.path.join(models_dir, f"{juego_nombre}_lstm.pth")

    if os.path.exists(modelo_path):
        print("\nModelo LSTM encontrado:")
        print("  1. Cargar modelo existente (rápido)")
        print("  2. Entrenar nuevo modelo (lento, ~5-10 minutos)")

        try:
            opcion = input("\nSelecciona opción (1-2): ").strip()
        except EOFError:
            opcion = "1"

        if opcion == "1":
            predictor.cargar_modelo(models_dir)
        else:
            predictor.entrenar(secuencia_length, epochs)
            predictor.guardar_modelo(models_dir)
    else:
        print("\nNo se encontró modelo LSTM guardado.")
        print("Entrenando nuevo modelo (esto puede tomar 5-10 minutos)...")

        predictor.entrenar(secuencia_length, epochs)
        predictor.guardar_modelo(models_dir)

    # Generar predicción
    prediccion = predictor.predecir(secuencia_length, top_n)

    if prediccion:
        print(f"\n{'=' * 60}")
        print(f"RESULTADO LSTM")
        print(f"{'=' * 60}")
        print(f"Juego: {juego_nombre}")
        print(f"Números predichos: {prediccion}")
        print(f"\nExplicación:")
        print(f"  - Modelo: LSTM (Long Short-Term Memory)")
        print(f"  - Secuencia: {secuencia_length} sorteos anteriores")
        print(f"  - Datos: {len(predictor.datos)} sorteos históricos")
        print(f"  - NOTA: Las loterías son eventos aleatorios")

    return prediccion


def menu_lstm():
    """Menú interactivo para predicciones LSTM."""
    print("\n" + "=" * 60)
    print("PREDICCIONES CON LSTM (REDES NEURONALES)")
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
        print("  1. Entrenar modelo LSTM")
        print("  2. Predecir con modelo existente")
        print("  3. Entrenar y predecir")

        opcion = input("\nSelecciona opción (1-3): ").strip()

        if opcion == "1":
            try:
                epochs = input("Épocas de entrenamiento (default 50): ").strip()
                epochs = int(epochs) if epochs else 50
            except:
                epochs = 50

            predictor = LSTMPredictor(juego)
            predictor.entrenar(epochs=epochs)
            predictor.guardar_modelo()

        elif opcion == "2":
            try:
                top_n = input("¿Cuántos números predecir? (default 6): ").strip()
                top_n = int(top_n) if top_n else 6
            except:
                top_n = 6

            predictor = LSTMPredictor(juego)
            if predictor.cargar_modelo():
                prediccion = predictor.predecir(top_n=top_n)
                if prediccion:
                    print(f"\nPredicción LSTM: {prediccion}")

        elif opcion == "3":
            try:
                epochs = input("Épocas de entrenamiento (default 50): ").strip()
                epochs = int(epochs) if epochs else 50
            except:
                epochs = 50

            try:
                top_n = input("¿Cuántos números predecir? (default 6): ").strip()
                top_n = int(top_n) if top_n else 6
            except:
                top_n = 6

            prediccion = entrenar_y_predecir_lstm(juego, epochs=epochs, top_n=top_n)

        else:
            print("Opción no válida")

    except EOFError:
        print("\nSaliendo...")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Predicciones con LSTM para loterías")
    parser.add_argument("--juego", type=str, help="Nombre del juego")
    parser.add_argument("--entrenar", action="store_true", help="Entrenar modelo")
    parser.add_argument(
        "--predecir", action="store_true", help="Predecir con modelo existente"
    )
    parser.add_argument(
        "--epochs", type=int, default=50, help="Épocas de entrenamiento"
    )
    parser.add_argument("--top_n", type=int, default=6, help="Números a predecir")
    parser.add_argument("--menu", action="store_true", help="Mostrar menú interactivo")

    args = parser.parse_args()

    if args.menu or (not args.juego):
        menu_lstm()
    elif args.entrenar:
        predictor = LSTMPredictor(args.juego)
        predictor.entrenar(epochs=args.epochs)
        predictor.guardar_modelo()
    elif args.predecir:
        predictor = LSTMPredictor(args.juego)
        if predictor.cargar_modelo():
            prediccion = predictor.predecir(top_n=args.top_n)
            if prediccion:
                print(f"Predicción: {prediccion}")
    else:
        entrenar_y_predecir_lstm(args.juego, epochs=args.epochs, top_n=args.top_n)
