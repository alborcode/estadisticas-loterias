#!/usr/bin/env python3
"""
Script para actualizar datos de loterías.
Ejecuta el scraping y actualiza la base de datos local.
"""

import sys
from pathlib import Path

# Añadir el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from app.scraper import scrape_todos, scrape_juego
from app.database import init_db


def mostrar_juegos():
    """Muestra juegos disponibles."""
    from app.database import get_connection

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nombre FROM juegos ORDER BY nombre")
    juegos = [row[0] for row in cursor.fetchall()]
    conn.close()

    print("\nJUEGOS DISPONIBLES:")
    for i, juego in enumerate(juegos, 1):
        print(f"  {i}. {juego}")

    return juegos


def main():
    """Función principal."""
    print("=" * 60)
    print("ACTUALIZADOR DE DATOS DE LOTERÍAS")
    print("=" * 60)

    # Inicializar base de datos
    init_db()

    print("\nOPCIONES:")
    print("  1. Actualizar TODOS los juegos")
    print("  2. Actualizar un juego específico")
    print("  0. Salir")

    try:
        opcion = input("\nSelecciona opción (0-2): ").strip()
    except EOFError:
        print("\nSaliendo...")
        return

    if opcion == "0":
        print("Saliendo...")
        return

    elif opcion == "1":
        print("\nActualizando TODOS los juegos...")
        print("Esto puede tardar varios minutos dependiendo de la conexión.")
        scrape_todos()
        print("\n¡Actualización completada!")

    elif opcion == "2":
        # Mostrar juegos disponibles
        juegos = mostrar_juegos()

        try:
            sel = input("\nSelecciona juego (número): ").strip()
            if not sel.isdigit() or int(sel) < 1 or int(sel) > len(juegos):
                print("Opción no válida")
                return

            juego = juegos[int(sel) - 1]

            print(f"\nActualizando {juego}...")
            print("Esto puede tardar unos minutos.")

            # Mapear nombre a clave
            juego_clave = (
                juego.lower()
                .replace(" ", "_")
                .replace("á", "a")
                .replace("é", "e")
                .replace("í", "i")
                .replace("ó", "o")
                .replace("ú", "u")
            )
            if "primitiva" in juego_clave and "gordo" not in juego_clave:
                juego_clave = "primitiva"
            elif "bonoloto" in juego_clave:
                juego_clave = "bonoloto"
            elif "gordo" in juego_clave:
                juego_clave = "el_gordo"
            elif "euromillones" in juego_clave:
                juego_clave = "euromillones"

            scrape_juego(juego_clave)
            print(f"\n¡{juego} actualizado!")

        except Exception as e:
            print(f"Error: {e}")

    else:
        print("Opción no válida")


if __name__ == "__main__":
    main()
