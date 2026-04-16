import sqlite3
import json
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


def analizar_retrasos(juego_nombre: str, top_n: int = 20):
    """
    Analiza números con mayor retraso (última aparición hace más sorteos).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID del juego
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (juego_nombre,))
    result = cursor.fetchone()
    if not result:
        print(f"Juego '{juego_nombre}' no encontrado")
        return

    juego_id = result[0]

    # Obtener todos los sorteos ordenados por fecha
    cursor.execute(
        """
        SELECT fecha, numeros_json 
        FROM sorteos 
        WHERE juego_id = ? 
        ORDER BY fecha DESC
    """,
        (juego_id,),
    )

    sorteos = cursor.fetchall()
    if not sorteos:
        print(f"No hay sorteos para {juego_nombre}")
        return

    # Calcular retrasos
    retrasos = {}
    total_sorteos = len(sorteos)

    for i, (fecha, numeros_json) in enumerate(sorteos):
        numeros = json.loads(numeros_json)
        for num in numeros:
            if num not in retrasos:
                retrasos[num] = {
                    "ultimo_sorteo": fecha,
                    "sorteos_atras": i,
                    "veces_total": 0,
                }

    # Contar frecuencias totales
    cursor.execute(
        """
        SELECT numeros_json 
        FROM sorteos 
        WHERE juego_id = ?
    """,
        (juego_id,),
    )

    for (numeros_json,) in cursor.fetchall():
        numeros = json.loads(numeros_json)
        for num in numeros:
            if num in retrasos:
                retrasos[num]["veces_total"] += 1

    # Ordenar por retraso (mayor a menor)
    numeros_ordenados = sorted(
        retrasos.items(), key=lambda x: x[1]["sorteos_atras"], reverse=True
    )[:top_n]

    print(f"\n=== Análisis de Retrasos - {juego_nombre} ===")
    print(f"Total sorteos: {total_sorteos}")
    print(f"\nTop {top_n} números con mayor retraso:")
    print(
        f"{'Número':<8} {'Último sorteo':<15} {'Sorteos atrás':<15} {'Frecuencia total':<15}"
    )
    print("-" * 60)

    for num, info in numeros_ordenados:
        print(
            f"{num:<8} {info['ultimo_sorteo']:<15} {info['sorteos_atras']:<15} {info['veces_total']:<15}"
        )

    conn.close()
    return numeros_ordenados


def analizar_tendencias(juego_nombre: str, ventana: int = 50, top_n: int = 10):
    """
    Analiza tendencias recientes (últimos N sorteos).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID del juego
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (juego_nombre,))
    result = cursor.fetchone()
    if not result:
        print(f"Juego '{juego_nombre}' no encontrado")
        return

    juego_id = result[0]

    # Obtener últimos N sorteos
    cursor.execute(
        """
        SELECT fecha, numeros_json 
        FROM sorteos 
        WHERE juego_id = ? 
        ORDER BY fecha DESC 
        LIMIT ?
    """,
        (juego_id, ventana),
    )

    sorteos = cursor.fetchall()
    if not sorteos:
        print(f"No hay sorteos para {juego_nombre}")
        return

    # Contar frecuencias en ventana reciente
    frecuencias_recientes = Counter()
    for fecha, numeros_json in sorteos:
        numeros = json.loads(numeros_json)
        frecuencias_recientes.update(numeros)

    # Obtener frecuencias totales para comparación
    cursor.execute(
        """
        SELECT numeros_json 
        FROM sorteos 
        WHERE juego_id = ?
    """,
        (juego_id,),
    )

    frecuencias_totales = Counter()
    total_sorteos = 0
    for (numeros_json,) in cursor.fetchall():
        numeros = json.loads(numeros_json)
        frecuencias_totales.update(numeros)
        total_sorteos += 1

    # Calcular ratio tendencia
    tendencias = {}
    for num in range(1, 50):  # Asumiendo rango 1-49
        freq_reciente = frecuencias_recientes.get(num, 0)
        freq_total = frecuencias_totales.get(num, 0)

        # Frecuencia esperada en ventana
        freq_esperada = (
            (freq_total / total_sorteos) * ventana if total_sorteos > 0 else 0
        )

        if freq_esperada > 0:
            ratio = freq_reciente / freq_esperada
            tendencias[num] = {
                "freq_reciente": freq_reciente,
                "freq_esperada": freq_esperada,
                "ratio": ratio,
                "tendencia": "ALZA"
                if ratio > 1.2
                else ("BAJA" if ratio < 0.8 else "ESTABLE"),
            }

    # Ordenar por ratio (mayor tendencia de alza)
    numeros_ordenados = sorted(
        tendencias.items(), key=lambda x: x[1]["ratio"], reverse=True
    )

    print(
        f"\n=== Análisis de Tendencias - {juego_nombre} (últimos {ventana} sorteos) ==="
    )
    print(f"\nTop {top_n} números en ALZA:")
    print(
        f"{'Número':<8} {'Frec. reciente':<15} {'Frec. esperada':<15} {'Ratio':<10} {'Tendencia':<10}"
    )
    print("-" * 70)

    alza = [n for n in numeros_ordenados if n[1]["tendencia"] == "ALZA"][:top_n]
    for num, info in alza:
        print(
            f"{num:<8} {info['freq_reciente']:<15} {info['freq_esperada']:<15.1f} {info['ratio']:<10.2f} {info['tendencia']:<10}"
        )

    print(f"\nTop {top_n} números en BAJA:")
    print(
        f"{'Número':<8} {'Frec. reciente':<15} {'Frec. esperada':<15} {'Ratio':<10} {'Tendencia':<10}"
    )
    print("-" * 70)

    baja = [n for n in numeros_ordenados if n[1]["tendencia"] == "BAJA"][-top_n:]
    for num, info in reversed(baja):
        print(
            f"{num:<8} {info['freq_reciente']:<15} {info['freq_esperada']:<15.1f} {info['ratio']:<10.2f} {info['tendencia']:<10}"
        )

    conn.close()
    return tendencias


def analizar_patrones(juego_nombre: str, ventana: int = 100, top_n: int = 10):
    """
    Analiza patrones de pares/trios frecuentes.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID del juego
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (juego_nombre,))
    result = cursor.fetchone()
    if not result:
        print(f"Juego '{juego_nombre}' no encontrado")
        return

    juego_id = result[0]

    # Obtener últimos N sorteos
    cursor.execute(
        """
        SELECT fecha, numeros_json 
        FROM sorteos 
        WHERE juego_id = ? 
        ORDER BY fecha DESC 
        LIMIT ?
    """,
        (juego_id, ventana),
    )

    sorteos = cursor.fetchall()
    if not sorteos:
        print(f"No hay sorteos para {juego_nombre}")
        return

    # Contar pares y trios
    pares_counter = Counter()
    trios_counter = Counter()

    for fecha, numeros_json in sorteos:
        numeros = sorted(json.loads(numeros_json))

        # Generar pares
        for i in range(len(numeros)):
            for j in range(i + 1, len(numeros)):
                par = tuple([numeros[i], numeros[j]])
                pares_counter[par] += 1

        # Generar trios (si hay al menos 3 números)
        if len(numeros) >= 3:
            for i in range(len(numeros)):
                for j in range(i + 1, len(numeros)):
                    for k in range(j + 1, len(numeros)):
                        trio = tuple([numeros[i], numeros[j], numeros[k]])
                        trios_counter[trio] += 1

    print(
        f"\n=== Análisis de Patrones - {juego_nombre} (últimos {ventana} sorteos) ==="
    )

    print(f"\nTop {top_n} pares más frecuentes:")
    print(f"{'Par':<15} {'Frecuencia':<15} {'%':<10}")
    print("-" * 40)

    for par, freq in pares_counter.most_common(top_n):
        porcentaje = (freq / ventana) * 100
        print(f"{str(par):<15} {freq:<15} {porcentaje:<10.1f}")

    print(f"\nTop {top_n} trios más frecuentes:")
    print(f"{'Trio':<20} {'Frecuencia':<15} {'%':<10}")
    print("-" * 45)

    for trio, freq in trios_counter.most_common(top_n):
        porcentaje = (freq / ventana) * 100
        print(f"{str(trio):<20} {freq:<15} {porcentaje:<10.1f}")

    conn.close()
    return pares_counter, trios_counter


def analizar_intervalos(juego_nombre: str, numero: int):
    """
    Analiza intervalos entre apariciones de un número específico.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener ID del juego
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (juego_nombre,))
    result = cursor.fetchone()
    if not result:
        print(f"Juego '{juego_nombre}' no encontrado")
        return

    juego_id = result[0]

    # Obtener todas las fechas donde apareció el número
    cursor.execute(
        """
        SELECT fecha, numeros_json 
        FROM sorteos 
        WHERE juego_id = ? 
        ORDER BY fecha ASC
    """,
        (juego_id,),
    )

    sorteos = cursor.fetchall()
    if not sorteos:
        print(f"No hay sorteos para {juego_nombre}")
        return

    # Encontrar apariciones
    apariciones = []
    for i, (fecha, numeros_json) in enumerate(sorteos):
        numeros = json.loads(numeros_json)
        if numero in numeros:
            apariciones.append((fecha, i))

    if len(apariciones) < 2:
        print(f"El número {numero} aparece menos de 2 veces en {juego_nombre}")
        return

    # Calcular intervalos
    intervalos = []
    for i in range(1, len(apariciones)):
        fecha1, idx1 = apariciones[i - 1]
        fecha2, idx2 = apariciones[i]

        # Intervalo en sorteos
        intervalo_sorteos = idx2 - idx1

        # Intervalo en días
        fecha1_dt = datetime.strptime(fecha1, "%Y-%m-%d")
        fecha2_dt = datetime.strptime(fecha2, "%Y-%m-%d")
        intervalo_dias = (fecha2_dt - fecha1_dt).days

        intervalos.append(
            {
                "desde": fecha1,
                "hasta": fecha2,
                "sorteos": intervalo_sorteos,
                "dias": intervalo_dias,
            }
        )

    # Estadísticas
    intervalos_sorteos = [i["sorteos"] for i in intervalos]
    intervalos_dias = [i["dias"] for i in intervalos]

    print(f"\n=== Análisis de Intervalos - {juego_nombre} - Número {numero} ===")
    print(f"Total apariciones: {len(apariciones)}")
    print(f"Primera aparición: {apariciones[0][0]}")
    print(f"Última aparición: {apariciones[-1][0]}")

    print(f"\nEstadísticas de intervalos:")
    print(
        f"  Promedio sorteos: {sum(intervalos_sorteos) / len(intervalos_sorteos):.1f}"
    )
    print(f"  Mínimo sorteos: {min(intervalos_sorteos)}")
    print(f"  Máximo sorteos: {max(intervalos_sorteos)}")
    print(f"  Promedio días: {sum(intervalos_dias) / len(intervalos_dias):.1f}")
    print(f"  Mínimo días: {min(intervalos_dias)}")
    print(f"  Máximo días: {max(intervalos_dias)}")

    # Últimos intervalos
    print(f"\nÚltimos 10 intervalos:")
    print(f"{'Desde':<15} {'Hasta':<15} {'Sorteos':<10} {'Días':<10}")
    print("-" * 50)

    for intervalo in intervalos[-10:]:
        print(
            f"{intervalo['desde']:<15} {intervalo['hasta']:<15} {intervalo['sorteos']:<10} {intervalo['dias']:<10}"
        )

    # Intervalo actual
    if apariciones:
        ultima_aparicion = apariciones[-1]
        ultimo_idx = ultima_aparicion[1]
        sorteos_desde = len(sorteos) - 1 - ultimo_idx

        print(f"\nIntervalo actual:")
        print(f"  Última aparición: {ultima_aparicion[0]}")
        print(f"  Sorteos desde entonces: {sorteos_desde}")

        # Predecir próxima aparición
        promedio = sum(intervalos_sorteos) / len(intervalos_sorteos)
        if sorteos_desde > promedio * 1.5:
            print(
                f"  ⚠️  El número lleva {sorteos_desde} sorteos sin salir (promedio: {promedio:.1f})"
            )
            print(f"  📈 Podría estar 'caliente' para salir pronto")
        elif sorteos_desde < promedio * 0.5:
            print(f"  ℹ️  El número salió recientemente (hace {sorteos_desde} sorteos)")
        else:
            print(f"  ℹ️  El número está dentro del intervalo normal")

    conn.close()
    return intervalos


def analizar_completo(juego_nombre: str):
    """
    Ejecuta todos los análisis para un juego.
    """
    print(f"\n{'=' * 60}")
    print(f"ANÁLISIS COMPLETO - {juego_nombre.upper()}")
    print(f"{'=' * 60}")

    # Análisis de retrasos
    analizar_retrasos(juego_nombre, top_n=10)

    # Análisis de tendencias
    analizar_tendencias(juego_nombre, ventana=50, top_n=5)

    # Análisis de patrones
    analizar_patrones(juego_nombre, ventana=100, top_n=5)

    print(f"\n{'=' * 60}")
    print(f"FIN ANÁLISIS COMPLETO - {juego_nombre.upper()}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Análisis de estadísticas de loterías")
    parser.add_argument("--juego", type=str, help="Nombre del juego a analizar")
    parser.add_argument("--retrasos", action="store_true", help="Analizar retrasos")
    parser.add_argument("--tendencias", action="store_true", help="Analizar tendencias")
    parser.add_argument("--patrones", action="store_true", help="Analizar patrones")
    parser.add_argument(
        "--intervalos", type=int, help="Analizar intervalos de un número específico"
    )
    parser.add_argument(
        "--completo", action="store_true", help="Ejecutar análisis completo"
    )
    parser.add_argument(
        "--ventana", type=int, default=50, help="Ventana para tendencias/patrones"
    )
    parser.add_argument("--top", type=int, default=10, help="Top N resultados")

    args = parser.parse_args()

    if not args.juego:
        print(
            "Juegos disponibles: La Primitiva, Bonoloto, Euromillones, El Gordo de la Primitiva"
        )
        args.juego = input("Introduce el nombre del juego: ")

    if args.retrasos:
        analizar_retrasos(args.juego, args.top)
    elif args.tendencias:
        analizar_tendencias(args.juego, args.ventana, args.top)
    elif args.patrones:
        analizar_patrones(args.juego, args.ventana, args.top)
    elif args.intervalos:
        analizar_intervalos(args.juego, args.intervalos)
    elif args.completo:
        analizar_completo(args.juego)
    else:
        print(
            "Especifica un tipo de análisis: --retrasos, --tendencias, --patrones, --intervalos, --completo"
        )
