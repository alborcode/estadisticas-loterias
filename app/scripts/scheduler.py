import schedule
import time
import logging
from datetime import datetime
from pathlib import Path
import sys

# Añadir el directorio raíz al path para importar app
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.scraper import scrape_todos
from app.database import init_db

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("data/scheduler.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


def actualizar_loterias():
    """Función que se ejecuta diariamente para actualizar datos de loterías."""
    logger.info("=== Iniciando actualización diaria de loterías ===")

    try:
        # Asegurar que la base de datos existe
        init_db()

        # Ejecutar scraper para todos los juegos
        scrape_todos()

        logger.info("=== Actualización diaria completada exitosamente ===")

    except Exception as e:
        logger.error(f"Error en actualización diaria: {e}", exc_info=True)


def programar_actualizaciones():
    """Programa las actualizaciones diarias."""
    # Actualizar todos los días a las 2:00 AM
    schedule.every().day.at("02:00").do(actualizar_loterias)

    # También actualizar a las 10:00 AM por si falló el primer intento
    schedule.every().day.at("10:00").do(actualizar_loterias)

    logger.info("Actualizaciones programadas:")
    logger.info("  - Todos los días a las 02:00 AM")
    logger.info("  - Todos los días a las 10:00 AM (respaldo)")


def ejecutar_inmediatamente():
    """Ejecuta la actualización inmediatamente (para pruebas)."""
    logger.info("Ejecutando actualización inmediata...")
    actualizar_loterias()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Scheduler para actualización diaria de loterías"
    )
    parser.add_argument(
        "--run", action="store_true", help="Ejecutar actualización inmediatamente"
    )
    parser.add_argument(
        "--daemon",
        action="store_true",
        help="Ejecutar como daemon (programar actualizaciones)",
    )

    args = parser.parse_args()

    if args.run:
        ejecutar_inmediatamente()
    elif args.daemon:
        logger.info("Iniciando scheduler como daemon...")
        programar_actualizaciones()

        # Mantener el script en ejecución
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Verificar cada minuto
        except KeyboardInterrupt:
            logger.info("Scheduler detenido por el usuario")
    else:
        print("Uso:")
        print(
            "  python -m app.scripts.scheduler --run      # Ejecutar actualización inmediata"
        )
        print("  python -m app.scripts.scheduler --daemon   # Ejecutar como daemon")
        print("\nPara programar en Windows Task Scheduler:")
        print("  1. Abrir Programador de Tareas")
        print("  2. Crear tarea básica")
        print("  3. Acción: Iniciar programa")
        print("  4. Programa: python")
        print("  5. Argumentos: -m app.scripts.scheduler --run")
        print("  6. Directorio: D:\\git\\python\\estadisticas-loterias")
