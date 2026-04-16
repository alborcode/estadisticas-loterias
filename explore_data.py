import sqlite3
import json
from collections import Counter

conn = sqlite3.connect("data/loterias.db")
cursor = conn.cursor()

# Ver sorteos por juego
cursor.execute(
    "SELECT j.nombre, COUNT(*) as total FROM sorteos s JOIN juegos j ON s.juego_id = j.id GROUP BY j.nombre"
)
print("Sorteos por juego:")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} sorteos")

# Ver últimos sorteos de La Primitiva
cursor.execute(
    'SELECT fecha, numeros_json FROM sorteos WHERE juego_id = (SELECT id FROM juegos WHERE nombre = "La Primitiva") ORDER BY fecha DESC LIMIT 5'
)
print("\nÚltimos sorteos La Primitiva:")
for row in cursor.fetchall():
    numeros = json.loads(row[1])
    print(f"  {row[0]}: {numeros}")

# Ver estructura de datos
cursor.execute("PRAGMA table_info(sorteos)")
print("\nColumnas de tabla sorteos:")
for col in cursor.fetchall():
    print(f"  {col[1]}: {col[2]}")

# Ver rango de fechas
cursor.execute(
    'SELECT MIN(fecha), MAX(fecha) FROM sorteos WHERE juego_id = (SELECT id FROM juegos WHERE nombre = "La Primitiva")'
)
row = cursor.fetchone()
print(f"\nRango fechas La Primitiva: {row[0]} a {row[1]}")

conn.close()
