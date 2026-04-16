import requests
import csv
import io
from datetime import datetime
from typing import List, Dict, Any
import logging
from pathlib import Path

from app.database import get_connection, insert_juego, insert_sorteo, get_juego_id

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# URLs de los CSVs históricos de lawebdelaprimitiva.com
CSV_URLS = {
    "primitiva": "https://lawebdelaprimitiva.com/?tipo_loteria=PRI&action=descarga_historico&tipo_archivo=text/csv",
    "bonoloto": "https://lawebdelaprimitiva.com/?tipo_loteria=BNL&action=descarga_historico&tipo_archivo=text/csv",
    "el_gordo": "https://lawebdelaprimitiva.com/?tipo_loteria=GOR&action=descarga_historico&tipo_archivo=text/csv",
    "euromillones": "https://lawebdelaprimitiva.com/?tipo_loteria=EUR&action=descarga_historico&tipo_archivo=text/csv",
}

# Definiciones de juegos con reglas
JUEGOS_DEF = {
    "primitiva": {
        "nombre": "La Primitiva",
        "descripcion": "Lotería nacional española - 6 números del 1-49 + complementario + reintegro",
        "reglas": {
            "numeros_principales": 6,
            "rango_numeros": (1, 49),
            "complementario": True,
            "reintegro": True,
            "joker": True,
            "cambio_normativo": "1985-02-17",  # Reinicio del juego
        },
    },
    "bonoloto": {
        "nombre": "Bonoloto",
        "descripcion": "Lotería diaria - 6 números del 1-49 + complementario + reintegro",
        "reglas": {
            "numeros_principales": 6,
            "rango_numeros": (1, 49),
            "complementario": True,
            "reintegro": True,
            "joker": False,
            "cambio_normativo": "1988-01-01",  # Inicio de Bonoloto
        },
    },
    "el_gordo": {
        "nombre": "El Gordo de la Primitiva",
        "descripcion": "Lotería semanal - 5 números del 1-54 + clave",
        "reglas": {
            "numeros_principales": 5,
            "rango_numeros": (1, 54),
            "complementario": False,
            "reintegro": False,
            "joker": False,
            "clave": True,
            "cambio_normativo": "1993-03-01",  # Inicio del Gordo
        },
    },
    "euromillones": {
        "nombre": "Euromillones",
        "descripcion": "Lotería europea - 5 números del 1-50 + 2 estrellas del 1-12",
        "reglas": {
            "numeros_principales": 5,
            "rango_numeros": (1, 50),
            "estrellas": 2,
            "rango_estrellas": (1, 12),
            "complementario": False,
            "reintegro": False,
            "joker": False,
            "cambio_normativo": "2004-02-13",  # Inicio de Euromillones
        },
    },
}


def download_csv(url: str) -> str:
    """Descarga un CSV desde una URL."""
    try:
        logger.info(f"Descargando CSV desde: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        response.encoding = "utf-8"
        return response.text
    except requests.RequestException as e:
        logger.error(f"Error descargando CSV: {e}")
        raise


def parse_primitiva_csv(csv_content: str) -> List[Dict[str, Any]]:
    """Parsea el CSV de La Primitiva."""
    sorteos = []
    lines = csv_content.strip().split("\n")

    # Buscar la línea de encabezado
    header_index = -1
    for i, line in enumerate(lines):
        if "FECHA" in line and "N1" in line:
            header_index = i
            break

    if header_index == -1:
        logger.error("No se encontró encabezado en el CSV")
        return []

    # Procesar desde la línea siguiente al encabezado
    for line in lines[header_index + 1 :]:
        line = line.strip()
        if not line:
            continue

        # Dividir por punto y coma
        parts = [p.strip() for p in line.split(";")]
        if len(parts) < 9:  # Mínimo: FECHA + 6 números + C + R
            logger.warning(f"Fila incompleta: {line}")
            continue

        try:
            # Formato esperado: FECHA; N1;N2;N3;N4;N5;N6;C;R;Joker;...
            fecha_str = parts[0]
            numeros = [int(parts[i]) for i in range(1, 7)]
            complementario = int(parts[7]) if parts[7] else None
            reintegro = int(parts[8]) if parts[8] else None
            joker = parts[9] if len(parts) > 9 and parts[9] else None

            # Convertir fecha: formato "Jue-17-10-1985" o "17-10-1985"
            if "-" in fecha_str:
                # Quitar día de la semana si existe
                if fecha_str[0].isalpha():
                    fecha_str = fecha_str.split("-", 1)[1]
                fecha = datetime.strptime(fecha_str, "%d-%m-%Y").strftime("%Y-%m-%d")
            else:
                # Formato dd/mm/yyyy
                fecha = datetime.strptime(fecha_str, "%d/%m/%Y").strftime("%Y-%m-%d")

            sorteos.append(
                {
                    "fecha": fecha,
                    "numeros": numeros,
                    "complementario": complementario,
                    "reintegro": reintegro,
                    "joker": joker,
                }
            )
        except (ValueError, IndexError) as e:
            logger.warning(f"Error parseando fila {line}: {e}")
            continue

    return sorteos


def parse_bonoloto_csv(csv_content: str) -> List[Dict[str, Any]]:
    """Parsea el CSV de Bonoloto (similar a Primitiva)."""
    return parse_primitiva_csv(csv_content)  # Mismo formato


def parse_el_gordo_csv(csv_content: str) -> List[Dict[str, Any]]:
    """Parsea el CSV de El Gordo."""
    sorteos = []
    lines = csv_content.strip().split("\n")

    # Buscar la línea de encabezado
    header_index = -1
    for i, line in enumerate(lines):
        if "FECHA" in line and "N1" in line:
            header_index = i
            break

    if header_index == -1:
        logger.error("No se encontró encabezado en el CSV")
        return []

    # Procesar desde la línea siguiente al encabezado
    for line in lines[header_index + 1 :]:
        line = line.strip()
        if not line:
            continue

        # Dividir por punto y coma
        parts = [p.strip() for p in line.split(";")]
        if len(parts) < 7:  # FECHA + 5 números + Clave
            logger.warning(f"Fila incompleta: {line}")
            continue

        try:
            # Formato esperado: FECHA; N1;N2;N3;N4;N5;R;...
            fecha_str = parts[0]
            numeros = [int(parts[i]) for i in range(1, 6)]
            clave = int(parts[6]) if parts[6] else None

            # Convertir fecha: formato "Dom-13-02-2005" o "13-02-2005"
            if "-" in fecha_str:
                # Quitar día de la semana si existe
                if fecha_str[0].isalpha():
                    fecha_str = fecha_str.split("-", 1)[1]
                fecha = datetime.strptime(fecha_str, "%d-%m-%Y").strftime("%Y-%m-%d")
            else:
                # Formato dd/mm/yyyy
                fecha = datetime.strptime(fecha_str, "%d/%m/%Y").strftime("%Y-%m-%d")

            sorteos.append(
                {
                    "fecha": fecha,
                    "numeros": numeros,
                    "complementario": clave,  # Usamos complementario para la clave
                    "reintegro": None,
                    "joker": None,
                }
            )
        except (ValueError, IndexError) as e:
            logger.warning(f"Error parseando fila {line}: {e}")
            continue

    return sorteos


def parse_euromillones_csv(csv_content: str) -> List[Dict[str, Any]]:
    """Parsea el CSV de Euromillones."""
    sorteos = []
    lines = csv_content.strip().split("\n")

    # Buscar la línea de encabezado
    header_index = -1
    for i, line in enumerate(lines):
        if "FECHA" in line and "N1" in line:
            header_index = i
            break

    if header_index == -1:
        logger.error("No se encontró encabezado en el CSV")
        return []

    # Procesar desde la línea siguiente al encabezado
    for line in lines[header_index + 1 :]:
        line = line.strip()
        if not line:
            continue

        # Dividir por punto y coma
        parts = [p.strip() for p in line.split(";")]
        if len(parts) < 8:  # FECHA + 5 números + 2 estrellas
            logger.warning(f"Fila incompleta: {line}")
            continue

        try:
            # Formato esperado: FECHA; N1;N2;N3;N4;N5;Estrella1;Estrella2;...
            fecha_str = parts[0]
            numeros = [int(parts[i]) for i in range(1, 6)]
            estrellas = [int(parts[5]), int(parts[6])]  # Estrellas en posiciones 6 y 7

            # Convertir fecha: formato "Vie-13-02-2004" o "13-02-2004"
            if "-" in fecha_str:
                # Quitar día de la semana si existe
                if fecha_str[0].isalpha():
                    fecha_str = fecha_str.split("-", 1)[1]
                fecha = datetime.strptime(fecha_str, "%d-%m-%Y").strftime("%Y-%m-%d")
            else:
                # Formato dd/mm/yyyy
                fecha = datetime.strptime(fecha_str, "%d/%m/%Y").strftime("%Y-%m-%d")

            sorteos.append(
                {
                    "fecha": fecha,
                    "numeros": numeros,
                    "complementario": None,
                    "reintegro": None,
                    "joker": None,
                    "estrellas": estrellas,  # Campo adicional para Euromillones
                }
            )
        except (ValueError, IndexError) as e:
            logger.warning(f"Error parseando fila {line}: {e}")
            continue

    return sorteos


def scrape_juego(juego_key: str):
    """Descarga y procesa los datos de un juego específico."""
    if juego_key not in CSV_URLS:
        logger.error(f"Juego no soportado: {juego_key}")
        return

    # Obtener definición del juego
    juego_def = JUEGOS_DEF[juego_key]
    nombre = juego_def["nombre"]

    # Crear juego en la base de datos
    juego_id = insert_juego(
        nombre=nombre, descripcion=juego_def["descripcion"], reglas=juego_def["reglas"]
    )
    logger.info(f"Juego '{nombre}' con ID: {juego_id}")

    # Descargar CSV
    try:
        csv_content = download_csv(CSV_URLS[juego_key])
    except Exception as e:
        logger.error(f"No se pudo descargar CSV para {nombre}: {e}")
        return

    # Parsear según el tipo de juego
    if juego_key == "primitiva":
        sorteos = parse_primitiva_csv(csv_content)
    elif juego_key == "bonoloto":
        sorteos = parse_bonoloto_csv(csv_content)
    elif juego_key == "el_gordo":
        sorteos = parse_el_gordo_csv(csv_content)
    elif juego_key == "euromillones":
        sorteos = parse_euromillones_csv(csv_content)
    else:
        logger.error(f"Parser no implementado para {juego_key}")
        return

    logger.info(f"Parseados {len(sorteos)} sorteos para {nombre}")

    # Insertar sorteos en la base de datos
    count = 0
    for sorteo in sorteos:
        try:
            insert_sorteo(
                juego_id=juego_id,
                fecha=sorteo["fecha"],
                numeros=sorteo["numeros"],
                complementario=sorteo.get("complementario"),
                reintegro=sorteo.get("reintegro"),
                joker=sorteo.get("joker"),
                estrellas=sorteo.get("estrellas"),
            )
            count += 1
        except Exception as e:
            logger.warning(f"Error insertando sorteo {sorteo['fecha']}: {e}")

    logger.info(f"Insertados {count} sorteos en la base de datos")

    # Actualizar estadísticas
    from app.database import update_estadisticas

    update_estadisticas(juego_id)
    logger.info(f"Estadísticas actualizadas para {nombre}")


def scrape_todos():
    """Descarga y procesa todos los juegos disponibles."""
    for juego_key in CSV_URLS.keys():
        logger.info(f"Procesando juego: {juego_key}")
        try:
            scrape_juego(juego_key)
        except Exception as e:
            logger.error(f"Error procesando {juego_key}: {e}")


if __name__ == "__main__":
    import sys
    from app.database import init_db

    # Inicializar base de datos
    init_db()

    if len(sys.argv) > 1:
        juego = sys.argv[1]
        scrape_juego(juego)
    else:
        scrape_todos()
