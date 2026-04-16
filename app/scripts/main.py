#!/usr/bin/env python3
"""
Sistema de Estadísticas de Loterías Españolas
==============================================

Punto de entrada principal para todas las funcionalidades.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


def mostrar_menu():
    """Muestra el menú principal."""
    print("\n" + "=" * 60)
    print("SISTEMA DE ESTADISTICAS DE LOTERIAS ESPAÑOLAS")
    print("=" * 60)
    print("\nOpciones disponibles:")
    print("\n1. [ESTADISTICAS]")
    print("   - Mostrar estadisticas basicas")
    print("   - Ver frecuencias por numero")
    print("   - Ultimos sorteos")

    print("\n2. [ANALISIS]")
    print("   - Analisis de retrasos")
    print("   - Analisis de tendencias")
    print("   - Analisis de patrones")
    print("   - Analisis de intervalos")

    print("\n3. [PREDICCIONES]")
    print("   - Predicciones basadas en retrasos")
    print("   - Predicciones basadas en tendencias")
    print("   - Predicciones balanceadas")
    print("   - Predicciones para Euromillones")

    print("\n4. [ACTUALIZACION]")
    print("   - Actualizar datos ahora")
    print("   - Ver estado del scheduler")
    print("   - Configurar actualizacion automatica")

    print("\n5. [VALIDACION]")
    print("   - Verificar integridad de datos")
    print("   - Ver estadisticas de la base de datos")

    print("\n6. [REPORTES]")
    print("   - Reporte completo de un juego")
    print("   - Comparativa entre juegos")
    print("   - Historial de predicciones")

    print("\n7. [MACHINE LEARNING]")
    print("   - Predicciones con ML (Regresión Logística)")
    print("   - Predicciones con ML (Random Forest)")
    print("   - Predicciones con ML (Gradient Boosting)")
    print("   - Predicciones con ML (Ensemble - Recomendado)")
    print("   - Predicciones con LSTM (Redes Neuronales)")

    print("\n8. [BACKTESTING]")
    print("   - Validación histórica de modelos")
    print("   - Comparación de algoritmos")
    print("   - Análisis de errores")

    print("\n0. [SALIR]")
    print("\n" + "-" * 60)


def ejecutar_estadisticas():
    """Ejecuta el script de estadísticas."""
    from app.scripts.show_stats import main

    main()


def ejecutar_analisis():
    """Ejecuta el script de análisis."""
    print("\nTipos de análisis disponibles:")
    print("1. Retrasos - Números que llevan mucho sin salir")
    print("2. Tendencias - Números en alza/baja recientemente")
    print("3. Patrones - Pares/trios frecuentes")
    print("4. Intervalos - Análisis de un número específico")
    print("5. Completo - Todos los análisis")

    opcion = input("\nSelecciona tipo de análisis (1-5): ")

    juego = input(
        "Nombre del juego (La Primitiva, Bonoloto, Euromillones, El Gordo de la Primitiva): "
    )

    if opcion == "1":
        from app.scripts.analysis import analizar_retrasos

        analizar_retrasos(juego)
    elif opcion == "2":
        from app.scripts.analysis import analizar_tendencias

        analizar_tendencias(juego)
    elif opcion == "3":
        from app.scripts.analysis import analizar_patrones

        analizar_patrones(juego)
    elif opcion == "4":
        numero = int(input("Número a analizar: "))
        from app.scripts.analysis import analizar_intervalos

        analizar_intervalos(juego, numero)
    elif opcion == "5":
        from app.scripts.analysis import analizar_completo

        analizar_completo(juego)
    else:
        print("Opción no válida")


def ejecutar_predicciones():
    """Ejecuta el script de predicciones."""
    print("\nTipos de predicciones:")
    print("1. Basadas en retrasos")
    print("2. Basadas en tendencias")
    print("3. Balanceadas (retraso + tendencia)")
    print("4. Aleatorias inteligentes")
    print("5. Euromillones específicas")
    print("6. Todas las anteriores")

    opcion = input("\nSelecciona tipo de predicción (1-6): ")

    if opcion == "6":
        from app.scripts.predictions import mostrar_todas_predicciones

        mostrar_todas_predicciones()
    else:
        juego = input("Nombre del juego: ")

        if opcion == "1":
            from app.scripts.predictions import generar_predicciones_retraso

            generar_predicciones_retraso(juego)
        elif opcion == "2":
            from app.scripts.predictions import generar_predicciones_tendencia

            generar_predicciones_tendencia(juego)
        elif opcion == "3":
            from app.scripts.predictions import generar_predicciones_balanceadas

            generar_predicciones_balanceadas(juego)
        elif opcion == "4":
            from app.scripts.predictions import (
                generar_predicciones_aleatorias_inteligentes,
            )

            generar_predicciones_aleatorias_inteligentes(juego)
        elif opcion == "5":
            from app.scripts.predictions import generar_predicciones_euromillones

            generar_predicciones_euromillones()
        else:
            print("Opción no válida")


def ejecutar_actualizacion():
    """Ejecuta actualización de datos."""
    print("\nOpciones de actualización:")
    print("1. Actualizar todos los juegos ahora")
    print("2. Actualizar un juego específico")
    print("3. Ver estado del scheduler")

    opcion = input("\nSelecciona opción (1-3): ")

    if opcion == "1":
        print("Actualizando todos los juegos...")
        from app.scraper import scrape_todos

        scrape_todos()
        print("Actualización completada")
    elif opcion == "2":
        juego = input("Nombre del juego: ")
        print(f"Actualizando {juego}...")
        from app.scraper import scrape_juego

        scrape_juego(juego.lower().replace(" ", "_"))
        print("Actualización completada")
    elif opcion == "3":
        print("Estado del scheduler:")
        print("  - Programado para ejecutar a las 02:00 AM y 10:00 AM")
        print("  - Configurado en: setup_scheduler.bat")
        print("  - Logs en: data/scheduler.log")
    else:
        print("Opción no válida")


def ejecutar_validacion():
    """Ejecuta validación de datos."""
    print("Ejecutando validación de integridad...")
    from app.scripts.validate_data import main

    main()


def ejecutar_machine_learning():
    """Ejecuta predicciones con Machine Learning."""
    print("\n=== MACHINE LEARNING PARA LOTERÍAS ===")
    print("\nModelos disponibles:")
    print("1. Regresión Logística (rápido, probabilístico)")
    print("2. Random Forest (balanceado)")
    print("3. Gradient Boosting (preciso, lento)")
    print("4. Ensemble (combina todos - RECOMENDADO)")
    print("5. LSTM (Redes Neuronales - Avanzado)")
    print("6. Entrenar todos los modelos")
    print("7. Entrenar LSTM para Euromillones y Bonoloto")

    opcion = input("\nSelecciona modelo (1-7): ")

    modelos = {
        "1": "logistico",
        "2": "random_forest",
        "3": "gradient_boosting",
        "4": "ensemble",
    }

    if opcion == "5":
        # LSTM
        print("\n=== PREDICCIONES CON LSTM ===")
        print("\nOpciones:")
        print("1. Predecir con LSTM existente")
        print("2. Entrenar nuevo LSTM")
        print("3. Entrenar y predecir")

        lstm_opcion = input("\nSelecciona opción (1-3): ").strip()

        # Seleccionar juego
        print("\nJuegos disponibles:")
        from app.database import get_connection

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
        juegos = [row[0] for row in cursor.fetchall()]
        conn.close()

        for i, juego in enumerate(juegos, 1):
            print(f"  {i}. {juego}")

        try:
            sel = input("\nSelecciona juego (número): ").strip()
            if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
                print("Opción no válida")
                return

            juego = juegos[int(sel) - 1]

            try:
                top_n = input("¿Cuántos números predecir? (default 6): ").strip()
                top_n = int(top_n) if top_n else 6
            except:
                top_n = 6

            if lstm_opcion == "1":
                from app.scripts.lstm_predictions import LSTMPredictor

                predictor = LSTMPredictor(juego)
                if predictor.cargar_modelo():
                    prediccion = predictor.predecir(top_n=top_n)
                    if prediccion:
                        print(f"\nPredicción LSTM: {prediccion}")

            elif lstm_opcion == "2":
                try:
                    epochs = input("Épocas de entrenamiento (default 50): ").strip()
                    epochs = int(epochs) if epochs else 50
                except:
                    epochs = 50

                from app.scripts.lstm_predictions import LSTMPredictor

                predictor = LSTMPredictor(juego)
                predictor.entrenar(epochs=epochs)
                predictor.guardar_modelo()

            elif lstm_opcion == "3":
                try:
                    epochs = input("Épocas de entrenamiento (default 50): ").strip()
                    epochs = int(epochs) if epochs else 50
                except:
                    epochs = 50

                from app.scripts.lstm_predictions import entrenar_y_predecir_lstm

                prediccion = entrenar_y_predecir_lstm(juego, epochs=epochs, top_n=top_n)

            else:
                print("Opción no válida")

        except Exception as e:
            print(f"Error: {e}")

        return

    elif opcion == "6":
        # Entrenar todos los modelos
        print("\nEntrenando modelos para todos los juegos...")
        from app.database import get_connection

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
        juegos = [row[0] for row in cursor.fetchall()]
        conn.close()

        for juego in juegos:
            print(f"\n--- Entrenando {juego} ---")
            try:
                from app.scripts.ml_predictions import entrenar_y_predecir

                entrenar_y_predecir(juego, "ensemble", 6)
            except Exception as e:
                print(f"Error entrenando {juego}: {e}")

        return

    elif opcion == "7":
        # Entrenar LSTM para Euromillones y Bonoloto
        print("\nEntrenando LSTM para Euromillones y Bonoloto...")

        try:
            epochs = input("Épocas de entrenamiento (default 50): ").strip()
            epochs = int(epochs) if epochs else 50
        except:
            epochs = 50

        # Euromillones
        print("\n" + "=" * 60)
        print("ENTRENANDO EUROMILLONES")
        print("=" * 60)
        try:
            from app.scripts.lstm_predictions import entrenar_y_predecir_lstm

            entrenar_y_predecir_lstm("Euromillones", epochs=epochs)
        except Exception as e:
            print(f"Error entrenando Euromillones: {e}")

        # Bonoloto
        print("\n" + "=" * 60)
        print("ENTRENANDO BONOLOTO")
        print("=" * 60)
        try:
            entrenar_y_predecir_lstm("Bonoloto", epochs=epochs)
        except Exception as e:
            print(f"Error entrenando Bonoloto: {e}")

        return

    if opcion not in modelos:
        print("Opción no válida")
        return

    modelo = modelos[opcion]

    # Seleccionar juego
    print("\nJuegos disponibles:")
    from app.database import get_connection

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    try:
        sel = input("\nSelecciona juego (número): ")
        if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
            print("Opción no válida")
            return

        juego = juegos[int(sel) - 1]

        try:
            top_n = input("¿Cuántos números predecir? (default 6): ").strip()
            top_n = int(top_n) if top_n else 6
        except:
            top_n = 6

        # Ejecutar predicción
        from app.scripts.ml_predictions import entrenar_y_predecir

        prediccion = entrenar_y_predecir(juego, modelo, top_n)

        if prediccion:
            print(f"\n{'=' * 60}")
            print(f"RESULTADO ML")
            print(f"{'=' * 60}")
            print(f"Juego: {juego}")
            print(f"Modelo: {modelo}")
            print(f"Números predichos: {prediccion}")
            print(f"\nNota: Las loterías son eventos aleatorios.")

    except Exception as e:
        print(f"Error: {e}")


def ejecutar_reportes():
    """Ejecuta reportes."""
    print("\nTipos de reportes:")
    print("1. Reporte completo de un juego")
    print("2. Comparativa entre juegos")

    opcion = input("\nSelecciona tipo de reporte (1-2): ")

    if opcion == "1":
        juego = input("Nombre del juego: ")

        # Ejecutar todos los análisis
        from app.scripts.analysis import analizar_completo

        analizar_completo(juego)

        # Generar predicciones
        from app.scripts.predictions import generar_predicciones_balanceadas

        generar_predicciones_balanceadas(juego)

    elif opcion == "2":
        print("\nGenerando comparativa entre juegos...")
        from app.scripts.show_stats import mostrar_estadisticas

        mostrar_estadisticas()
    else:
        print("Opción no válida")


def ejecutar_backtesting():
    """Ejecuta backtesting de modelos."""
    print("\n=== BACKTESTING DE MODELOS ===")
    print("\nOpciones:")
    print("1. Backtesting básico (frecuencias)")
    print("2. Backtesting de retrasos")
    print("3. Backtesting avanzado (validación cruzada)")
    print("4. Comparar modelos")

    opcion = input("\nSelecciona opción (1-4): ")

    # Seleccionar juego
    print("\nJuegos disponibles:")
    from app.database import get_connection

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    try:
        sel = input("\nSelecciona juego (número): ").strip()
        if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
            print("Opción no válida")
            return

        juego = juegos[int(sel) - 1]

        if opcion == "1":
            from app.scripts.backtesting import ejecutar_backtesting

            ejecutar_backtesting(juego, "basico")

        elif opcion == "2":
            from app.scripts.backtesting import ejecutar_backtesting

            ejecutar_backtesting(juego, "retrasos")

        elif opcion == "3":
            from app.scripts.backtesting_avanzado import BacktestingAvanzado

            engine = BacktestingAvanzado(juego)
            engine.validacion_cruzada_temporal(None, n_splits=5)

        elif opcion == "4":
            from app.scripts.backtesting_avanzado import BacktestingAvanzado

            engine = BacktestingAvanzado(juego)

            # Definir modelos simples
            def modelo_frecuencias(datos, ventana=20, top_n=6):
                return [1, 2, 3, 4, 5, 6]

            def modelo_retrasos(datos, ventana=20, top_n=6):
                return [10, 11, 12, 13, 14, 15]

            modelos = {"Frecuencias": modelo_frecuencias, "Retrasos": modelo_retrasos}

            engine.comparar_modelos(modelos)

        else:
            print("Opción no válida")

    except Exception as e:
        print(f"Error: {e}")


def main():
    """Función principal."""
    while True:
        mostrar_menu()

        opcion = input("\nSelecciona una opción (0-6): ")

        if opcion == "0":
            print("\n¡Hasta luego!")
            break
        elif opcion == "1":
            ejecutar_estadisticas()
        elif opcion == "2":
            ejecutar_analisis()
        elif opcion == "3":
            ejecutar_predicciones()
        elif opcion == "4":
            ejecutar_actualizacion()
        elif opcion == "5":
            ejecutar_validacion()
        elif opcion == "6":
            ejecutar_reportes()
        elif opcion == "7":
            ejecutar_machine_learning()
        elif opcion == "8":
            ejecutar_backtesting()
        else:
            print("\nOpción no válida. Por favor, selecciona un número del 0 al 8.")

        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    main()
