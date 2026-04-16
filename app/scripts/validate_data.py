import sqlite3
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Añadir el directorio raíz al path para importar app
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.database import get_connection


def validar_integridad_datos():
    """Valida la integridad de los datos en la base de datos."""
    print("=== Validación de Integridad de Datos ===")
    print()

    conn = get_connection()
    cursor = conn.cursor()

    # 1. Verificar juegos
    cursor.execute("SELECT COUNT(*) FROM juegos")
    total_juegos = cursor.fetchone()[0]
    print(f"1. Juegos en base de datos: {total_juegos}")

    cursor.execute("SELECT nombre FROM juegos ORDER BY id")
    juegos = [row[0] for row in cursor.fetchall()]
    print(f"   Juegos: {', '.join(juegos)}")
    print()

    # 2. Verificar sorteos por juego
    print("2. Sorteos por juego:")
    cursor.execute("""
        SELECT j.nombre, COUNT(s.id) as total, 
               MIN(s.fecha) as primer, MAX(s.fecha) as ultimo
        FROM juegos j
        LEFT JOIN sorteos s ON j.id = s.juego_id
        GROUP BY j.id, j.nombre
        ORDER BY j.nombre
    """)

    for row in cursor.fetchall():
        nombre, total, primer, ultimo = row
        print(f"   {nombre}: {total} sorteos ({primer} a {ultimo})")
    print()

    # 3. Verificar datos faltantes
    print("3. Verificación de datos faltantes:")

    # Para cada juego, verificar que todos los números están en el rango correcto
    cursor.execute("SELECT id, nombre, reglas_json FROM juegos")
    for juego_id, nombre, reglas_json in cursor.fetchall():
        if not reglas_json:
            continue

        reglas = json.loads(reglas_json)
        rango = reglas.get("rango_numeros", (1, 49))
        max_numeros = reglas.get("numeros_principales", 6)

        # Verificar sorteos con números fuera de rango
        cursor.execute(
            """
            SELECT COUNT(*) FROM sorteos 
            WHERE juego_id = ? AND (
                json_extract(numeros_json, '$[0]') < ? OR 
                json_extract(numeros_json, '$[0]') > ? OR
                json_extract(numeros_json, '$[1]') < ? OR 
                json_extract(numeros_json, '$[1]') > ? OR
                json_extract(numeros_json, '$[2]') < ? OR 
                json_extract(numeros_json, '$[2]') > ? OR
                json_extract(numeros_json, '$[3]') < ? OR 
                json_extract(numeros_json, '$[3]') > ? OR
                json_extract(numeros_json, '$[4]') < ? OR 
                json_extract(numeros_json, '$[4]') > ?
            )
        """,
            (
                juego_id,
                rango[0],
                rango[1],
                rango[0],
                rango[1],
                rango[0],
                rango[1],
                rango[0],
                rango[1],
                rango[0],
                rango[1],
            ),
        )

        fuera_rango = cursor.fetchone()[0]
        if fuera_rango > 0:
            print(
                f"   ADVERTENCIA: {nombre}: {fuera_rango} sorteos con números fuera de rango {rango}"
            )
        else:
            print(f"   OK: {nombre}: Todos los números en rango {rango}")
    print()

    # 4. Verificar estadísticas
    print("4. Estadísticas actualizadas:")
    cursor.execute("""
        SELECT j.nombre, 
               COUNT(DISTINCT e.numero) as numeros_con_estadistica,
               MAX(e.updated_at) as ultima_actualizacion
        FROM juegos j
        LEFT JOIN estadisticas e ON j.id = e.juego_id
        GROUP BY j.id, j.nombre
        ORDER BY j.nombre
    """)

    for row in cursor.fetchall():
        nombre, numeros, actualizacion = row
        if numeros:
            print(
                f"   {nombre}: {numeros} números con estadísticas (última actualización: {actualizacion})"
            )
        else:
            print(f"   ADVERTENCIA: {nombre}: Sin estadísticas calculadas")
    print()

    # 5. Verificar últimos sorteos
    print("5. Últimos sorteos por juego:")
    cursor.execute("""
        SELECT j.nombre, s.fecha, s.numeros_json, s.estrellas_json
        FROM sorteos s
        JOIN juegos j ON s.juego_id = j.id
        WHERE s.fecha = (
            SELECT MAX(fecha) FROM sorteos WHERE juego_id = s.juego_id
        )
        ORDER BY j.nombre
    """)

    for row in cursor.fetchall():
        nombre, fecha, numeros_json, estrellas_json = row
        numeros = json.loads(numeros_json)
        if estrellas_json:
            estrellas = json.loads(estrellas_json)
            print(f"   {nombre} ({fecha}): {numeros} + Estrellas: {estrellas}")
        else:
            print(f"   {nombre} ({fecha}): {numeros}")
    print()

    # 6. Verificar fechas duplicadas
    print("6. Verificación de fechas duplicadas:")
    cursor.execute("""
        SELECT juego_id, fecha, COUNT(*) as repeticiones
        FROM sorteos
        GROUP BY juego_id, fecha
        HAVING COUNT(*) > 1
    """)

    duplicados = cursor.fetchall()
    if duplicados:
        for juego_id, fecha, repeticiones in duplicados:
            cursor.execute("SELECT nombre FROM juegos WHERE id = ?", (juego_id,))
            nombre = cursor.fetchone()[0]
            print(f"   ADVERTENCIA: {nombre}: {repeticiones} sorteos en fecha {fecha}")
    else:
        print("   OK: No hay fechas duplicadas")
    print()

    # 7. Verificar integridad referencial
    print("7. Integridad referencial:")
    cursor.execute("""
        SELECT COUNT(*) FROM sorteos s
        LEFT JOIN juegos j ON s.juego_id = j.id
        WHERE j.id IS NULL
    """)

    huérfanos = cursor.fetchone()[0]
    if huérfanos > 0:
        print(f"   ADVERTENCIA: {huérfanos} sorteos huérfanos (sin juego asociado)")
    else:
        print("   OK: No hay sorteos huérfanos")

    conn.close()
    print()
    print("=== Validación completada ===")


if __name__ == "__main__":
    validar_integridad_datos()
