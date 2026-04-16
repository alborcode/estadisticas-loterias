import sqlite3
import json
from datetime import datetime
from pathlib import Path
import sys

# Añadir el directorio raíz al path para importar app
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


def mostrar_estadisticas():
    """Muestra estadísticas básicas de los datos de loterías."""
    print("=== Estadísticas de Loterías Españolas ===")
    print()

    conn = get_connection()
    cursor = conn.cursor()

    # 1. Resumen general
    cursor.execute("SELECT COUNT(*) FROM juegos")
    total_juegos = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM sorteos")
    total_sorteos = cursor.fetchone()[0]

    print(f"Resumen General:")
    print(f"  - Juegos: {total_juegos}")
    print(f"  - Sorteos totales: {total_sorteos:,}")
    print()

    # 2. Estadísticas por juego
    print("Estadísticas por Juego:")
    cursor.execute("""
        SELECT j.nombre, 
               COUNT(DISTINCT s.id) as total_sorteos,
               MIN(s.fecha) as primer_sorteo,
               MAX(s.fecha) as ultimo_sorteo,
               COUNT(DISTINCT e.numero) as numeros_con_stats
        FROM juegos j
        LEFT JOIN sorteos s ON j.id = s.juego_id
        LEFT JOIN estadisticas e ON j.id = e.juego_id
        GROUP BY j.id, j.nombre
        ORDER BY total_sorteos DESC
    """)

    for row in cursor.fetchall():
        nombre, total, primer, ultimo, numeros = row
        if primer and ultimo:
            primer_dt = datetime.strptime(primer, "%Y-%m-%d")
            ultimo_dt = datetime.strptime(ultimo, "%Y-%m-%d")
            dias = (ultimo_dt - primer_dt).days
            años = dias / 365.25
            print(f"\n  {nombre}:")
            print(f"    Sorteos: {total:,}")
            print(f"    Período: {primer} a {ultimo} ({años:.1f} años)")
            print(f"    Números con estadísticas: {numeros}")
        else:
            print(f"\n  {nombre}: Sin datos")
    print()

    # 3. Top 10 números más frecuentes (La Primitiva)
    print("Top 10 números más frecuentes (La Primitiva):")
    cursor.execute("""
        SELECT e.numero, e.frecuencia_total, e.ultimo_sorteo_fecha
        FROM estadisticas e
        JOIN juegos j ON e.juego_id = j.id
        WHERE j.nombre = 'La Primitiva'
        ORDER BY e.frecuencia_total DESC
        LIMIT 10
    """)

    for i, row in enumerate(cursor.fetchall(), 1):
        numero, frecuencia, ultimo = row
        print(f"  {i:2d}. Número {numero:2d}: {frecuencia:,} veces (último: {ultimo})")
    print()

    # 4. Top 10 números menos frecuentes (La Primitiva)
    print("Top 10 números menos frecuentes (La Primitiva):")
    cursor.execute("""
        SELECT e.numero, e.frecuencia_total, e.ultimo_sorteo_fecha
        FROM estadisticas e
        JOIN juegos j ON e.juego_id = j.id
        WHERE j.nombre = 'La Primitiva'
        ORDER BY e.frecuencia_total ASC
        LIMIT 10
    """)

    for i, row in enumerate(cursor.fetchall(), 1):
        numero, frecuencia, ultimo = row
        print(f"  {i:2d}. Número {numero:2d}: {frecuencia:,} veces (último: {ultimo})")
    print()

    # 5. Estadísticas de Euromillones (números y estrellas)
    print("Estadísticas Euromillones:")

    # Números más frecuentes
    print("  Números más frecuentes:")
    cursor.execute("""
        SELECT e.numero, e.frecuencia_total
        FROM estadisticas e
        JOIN juegos j ON e.juego_id = j.id
        WHERE j.nombre = 'Euromillones'
        ORDER BY e.frecuencia_total DESC
        LIMIT 5
    """)

    for i, row in enumerate(cursor.fetchall(), 1):
        numero, frecuencia = row
        print(f"    {i}. Número {numero:2d}: {frecuencia:,} veces")

    # Estrellas más frecuentes (necesitamos calcular)
    print("  Estrellas más frecuentes:")
    cursor.execute("""
        SELECT s.estrellas_json
        FROM sorteos s
        JOIN juegos j ON s.juego_id = j.id
        WHERE j.nombre = 'Euromillones' AND s.estrellas_json IS NOT NULL
    """)

    estrellas_count = {}
    for row in cursor.fetchall():
        estrellas = json.loads(row[0])
        for estrella in estrellas:
            estrellas_count[estrella] = estrellas_count.get(estrella, 0) + 1

    # Ordenar y mostrar top 5
    estrellas_ordenadas = sorted(
        estrellas_count.items(), key=lambda x: x[1], reverse=True
    )[:5]
    for i, (estrella, count) in enumerate(estrellas_ordenadas, 1):
        print(f"    {i}. Estrella {estrella:2d}: {count:,} veces")
    print()

    # 6. Últimos sorteos
    print("Últimos sorteos:")
    cursor.execute("""
        SELECT j.nombre, s.fecha, s.numeros_json, s.estrellas_json
        FROM sorteos s
        JOIN juegos j ON s.juego_id = j.id
        WHERE s.fecha = (
            SELECT MAX(fecha) FROM sorteos WHERE juego_id = s.juego_id
        )
        ORDER BY s.fecha DESC
    """)

    for row in cursor.fetchall():
        nombre, fecha, numeros_json, estrellas_json = row
        numeros = json.loads(numeros_json)
        if estrellas_json:
            estrellas = json.loads(estrellas_json)
            print(f"  {nombre} ({fecha}): {numeros} + Estrellas: {estrellas}")
        else:
            print(f"  {nombre} ({fecha}): {numeros}")

    conn.close()
    print()
    print("=== Fin de Estadísticas ===")


if __name__ == "__main__":
    mostrar_estadisticas()
