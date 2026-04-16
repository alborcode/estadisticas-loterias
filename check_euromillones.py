import sqlite3

conn = sqlite3.connect("data/loterias.db")
cursor = conn.cursor()
cursor.execute(
    'SELECT COUNT(*) FROM sorteos WHERE juego_id = (SELECT id FROM juegos WHERE nombre = "Euromillones")'
)
print("Euromillones sorteos:", cursor.fetchone()[0])
cursor.execute(
    'SELECT fecha, numeros_json, estrellas_json FROM sorteos WHERE juego_id = (SELECT id FROM juegos WHERE nombre = "Euromillones") ORDER BY fecha DESC LIMIT 3'
)
for row in cursor.fetchall():
    print(row)
conn.close()
