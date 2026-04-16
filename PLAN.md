# Plan - Investigación y Diseño del Sistema de Estadísticas de Lotería

## Objetivo
Investigar fuentes de datos para estadísticas de loterías españolas, diseñar base de datos SQLite y crear sistema de probabilidad.

## Tareas

### 1. Investigación de fuentes de datos
- [x] Identificar sitios web oficiales (Loterías y Apuestas del Estado)
- [x] Buscar APIs públicas o datos descargables
- [x] Evaluar posibilidad de scraping (considerar legalidad y robots.txt)
- [x] Definir estructura de datos por juego (Primitiva, Bonoloto, Euromillones, etc.)
- [x] Determinar fecha de último cambio normativo para cada juego

**Fuentes encontradas:**
- Portal de estadísticas oficial: `https://www.loteriasyapuestas.es/es/{juego}/estadisticas`
- Proporciona frecuencias por número (total, año anterior, año en curso)
- No hay API pública ni histórico descargable
- Scraping del portal de estadísticas es viable (datos en HTML)
- **Fuente principal encontrada: lawebdelaprimitiva.com**
  - Ofrece históricos completos en formato CSV para cada juego
  - CSV de Primitiva: todos los sorteos desde 1985
  - Formato: FECHA; N1;N2;N3;N4;N5;N6;C;R;Joker;...
  - Incluye estadísticas adicionales
- Wikipedia proporciona fechas de cambios normativos:
  - La Primitiva: reiniciada en 1985, reintegro añadido 1991, Joker 2012, cambio premios 2012, tercer día 2022
  - Euromillones: sin cambios significativos (5+2 desde inicio)
  - Bonoloto: similar a Primitiva
  - El Gordo: 5 números del 1-54 más clave

### 2. Diseño de base de datos SQLite
- [x] Diseñar esquema para almacenar sorteos históricos
- [x] Crear tablas: juegos, sorteos, numeros, estadisticas
- [x] Implementar migraciones iniciales
- [x] Crear script de carga de datos iniciales

**Esquema implementado:**
- `juegos`: id, nombre, descripcion, reglas_json
- `sorteos`: id, juego_id, fecha, numeros_json, complementario, reintegro, joker, created_at
- `estadisticas`: id, juego_id, numero, frecuencia_total, frecuencia_ultimo_ano, ultimo_sorteo_fecha
- `estadisticas_juego`: id, juego_id, total_sorteos, primer_sorteo_fecha, ultimo_sorteo_fecha

### 3. Sistema de adquisición de datos
- [x] Implementar scraper para descargar CSVs de lawebdelaprimitiva.com
- [x] Parsear CSVs y cargar en SQLite
- [x] Crear scheduler para actualización automática (diaria)
- [x] Validar integridad de datos

**Progreso:**
- Scraper implementado para todos los juegos (Primitiva, Bonoloto, El Gordo, Euromillones)
- Parsers adaptados al formato CSV de lawebdelaprimitiva.com
- URLs correctas para todos los juegos
- Scheduler implementado con actualizaciones programadas a las 02:00 AM y 10:00 AM
- Script de configuración para Windows Task Scheduler
- Datos históricos cargados: Primitiva (4123), Bonoloto (9231), El Gordo (1094), Euromillones (1937)
- Validación de integridad implementada
- Estadísticas básicas implementadas (frecuencias, último sorteo)

### 4. Sistema de probabilidad
- [x] Calcular frecuencias de números por juego
- [ ] Implementar análisis de retrasos (números "calientes" y "fríos")
- [ ] Implementar análisis de tendencias (patrones temporales)
- [ ] Generar predicciones basadas en estadísticas
- [ ] Crear API REST para consultar predicciones

### 5. Interfaz de usuario (opcional)
- [ ] Crear dashboard web simple
- [ ] Mostrar estadísticas y predicciones

## Dependencias
- Python 3.10+
- SQLite3
- Requests / BeautifulSoup para scraping (si necesario)
- Pandas para análisis estadístico
- FastAPI para API REST (opcional)

## Criterios de éxito
- Datos históricos desde último cambio normativo por juego
- Actualización diaria automática
- Cálculos estadísticos correctos
- API funcional para consultar predicciones
