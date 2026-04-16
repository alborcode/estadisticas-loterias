import sqlite3
from pathlib import Path
from typing import Optional
import json
from datetime import datetime

DATA_DIR = Path(__file__).parent.parent / "data"
DB_PATH = DATA_DIR / "loterias.db"


def get_connection(db_path: Optional[Path] = None) -> sqlite3.Connection:
    """Obtiene conexión a la base de datos SQLite."""
    if db_path is None:
        db_path = DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Inicializa la base de datos con el esquema necesario."""
    conn = get_connection()
    cursor = conn.cursor()

    # Tabla de juegos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS juegos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL,
            descripcion TEXT,
            reglas_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabla de sorteos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sorteos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            juego_id INTEGER NOT NULL,
            fecha DATE NOT NULL,
            numeros_json TEXT NOT NULL,  -- JSON array de números principales
            complementario INTEGER,  -- Número complementario (si aplica)
            reintegro INTEGER,  -- Reintegro (si aplica)
            joker TEXT,  -- Joker (si aplica)
            estrellas_json TEXT,  -- JSON array de estrellas (para Euromillones)
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (juego_id) REFERENCES juegos (id),
            UNIQUE(juego_id, fecha)
        )
    """)

    # Tabla de estadísticas por número
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estadisticas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            juego_id INTEGER NOT NULL,
            numero INTEGER NOT NULL,
            frecuencia_total INTEGER DEFAULT 0,
            frecuencia_ultimo_ano INTEGER DEFAULT 0,
            ultimo_sorteo_fecha DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (juego_id) REFERENCES juegos (id),
            UNIQUE(juego_id, numero)
        )
    """)

    # Tabla de estadísticas generales por juego
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estadisticas_juego (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            juego_id INTEGER NOT NULL,
            total_sorteos INTEGER DEFAULT 0,
            primer_sorteo_fecha DATE,
            ultimo_sorteo_fecha DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (juego_id) REFERENCES juegos (id),
            UNIQUE(juego_id)
        )
    """)

    # Índices para búsquedas frecuentes
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_sorteos_juego_fecha ON sorteos(juego_id, fecha)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_estadisticas_juego_numero ON estadisticas(juego_id, numero)"
    )

    conn.commit()
    conn.close()


def insert_juego(nombre: str, descripcion: str = "", reglas: dict = None) -> int:
    """Inserta un nuevo juego y retorna su ID."""
    conn = get_connection()
    cursor = conn.cursor()
    reglas_json = json.dumps(reglas) if reglas else None
    cursor.execute(
        "INSERT OR IGNORE INTO juegos (nombre, descripcion, reglas_json) VALUES (?, ?, ?)",
        (nombre, descripcion, reglas_json),
    )
    conn.commit()
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (nombre,))
    juego_id = cursor.fetchone()[0]
    conn.close()
    return juego_id


def insert_sorteo(
    juego_id: int,
    fecha: str,
    numeros: list,
    complementario: Optional[int] = None,
    reintegro: Optional[int] = None,
    joker: Optional[str] = None,
    estrellas: Optional[list] = None,
) -> int:
    """Inserta un nuevo sorteo y retorna su ID."""
    conn = get_connection()
    cursor = conn.cursor()
    numeros_json = json.dumps(numeros)
    estrellas_json = json.dumps(estrellas) if estrellas else None
    cursor.execute(
        """INSERT OR IGNORE INTO sorteos 
           (juego_id, fecha, numeros_json, complementario, reintegro, joker, estrellas_json) 
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            juego_id,
            fecha,
            numeros_json,
            complementario,
            reintegro,
            joker,
            estrellas_json,
        ),
    )
    conn.commit()
    cursor.execute(
        "SELECT id FROM sorteos WHERE juego_id = ? AND fecha = ?", (juego_id, fecha)
    )
    sorteo_id = cursor.fetchone()[0]
    conn.close()
    return sorteo_id


def get_juego_id(nombre: str) -> Optional[int]:
    """Obtiene el ID de un juego por nombre."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM juegos WHERE nombre = ?", (nombre,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


def get_sorteos(juego_id: int, limit: Optional[int] = None) -> list:
    """Obtiene sorteos de un juego."""
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM sorteos WHERE juego_id = ? ORDER BY fecha DESC"
    if limit:
        query += f" LIMIT {limit}"
    cursor.execute(query, (juego_id,))
    sorteos = cursor.fetchall()
    conn.close()
    return [dict(s) for s in sorteos]


def update_estadisticas(juego_id: int):
    """Actualiza las estadísticas de frecuencia para un juego."""
    conn = get_connection()
    cursor = conn.cursor()

    # Obtener todos los sorteos del juego
    cursor.execute(
        "SELECT * FROM sorteos WHERE juego_id = ? ORDER BY fecha DESC", (juego_id,)
    )
    sorteos = cursor.fetchall()

    if not sorteos:
        conn.close()
        return

    # Calcular estadísticas por número
    frecuencias = {}
    ultimo_sorteo_numero = {}
    for sorteo in sorteos:
        numeros = json.loads(sorteo["numeros_json"])
        fecha_sorteo = sorteo["fecha"]
        for num in numeros:
            frecuencias[num] = frecuencias.get(num, 0) + 1
            # Guardar la fecha más reciente para cada número
            if num not in ultimo_sorteo_numero:
                ultimo_sorteo_numero[num] = fecha_sorteo

    # Actualizar tabla de estadísticas
    for numero, frecuencia in frecuencias.items():
        cursor.execute(
            """INSERT OR REPLACE INTO estadisticas 
               (juego_id, numero, frecuencia_total, ultimo_sorteo_fecha, updated_at) 
               VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)""",
            (juego_id, numero, frecuencia, ultimo_sorteo_numero.get(numero)),
        )

    # Actualizar estadísticas generales del juego
    primer_sorteo = sorteos[-1]["fecha"]
    ultimo_sorteo = sorteos[0]["fecha"]
    total_sorteos = len(sorteos)

    cursor.execute(
        """INSERT OR REPLACE INTO estadisticas_juego 
           (juego_id, total_sorteos, primer_sorteo_fecha, ultimo_sorteo_fecha, updated_at) 
           VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)""",
        (juego_id, total_sorteos, primer_sorteo, ultimo_sorteo),
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Base de datos inicializada en: {DB_PATH}")
