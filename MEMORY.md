# Memory - Estadísticas Loterías

## Estado Actual
- Última sesión: 2026-04-16
- Tareas completadas:
  - Inicialización del proyecto
  - Investigación de fuentes de datos
  - Diseño e implementación de base de datos SQLite
  - Implementación de scraper para Primitiva
  - Implementación de scrapers para Bonoloto, El Gordo y Euromillones
  - Carga de datos históricos: Primitiva (4123 sorteos), Bonoloto (9231 sorteos), El Gordo (1094 sorteos), Euromillones (1937 sorteos)
  - Creación de scheduler para actualización diaria
  - Validación de integridad de datos
  - Implementación de estadísticas básicas (frecuencias, último sorteo)
  - Implementación de análisis de retrasos, tendencias y patrones
  - Implementación de sistema de predicciones básico
  - Implementación de sistema de Machine Learning (Regresión Logística, Random Forest, Gradient Boosting, Ensemble)
- Tarea en progreso: Sistema completo implementado
- Bloqueos: Ninguno

## Siguiente Paso
- Próxima tarea: Sistema completo y operativo
- Acción requerida: Ninguna - sistema listo para uso

## Decisiones Tomadas
- Usar SQLite como base de datos para almacenar sorteos y estadísticas
- Estructura de proyecto: paquete Python `app/`, tests/, data/
- Enfoque: solo considerar sorteos desde el último cambio normativo de cada juego
- Fuente de datos principal: lawebdelaprimitiva.com (CSVs históricos completos)
- Sitio oficial (loteriasyapuestas.es) no ofrece API ni histórico descargable

## Archivos Clave
- `data/loterias.db` base de datos SQLite con datos de todos los juegos
- `app/database.py` para gestión de SQLite (esquema completo)
- `app/scraper.py` para descarga y parseo de CSVs de lawebdelaprimitiva.com
- `app/scripts/scheduler.py` para actualización diaria automática
- `app/scripts/validate_data.py` para validación de integridad de datos
- `app/scripts/show_stats.py` para mostrar estadísticas básicas
- `app/scripts/analysis.py` para análisis de retrasos, tendencias y patrones
- `app/scripts/predictions.py` para generar predicciones
- `app/scripts/ml_predictions.py` para predicciones con Machine Learning
- `predict.py` script simple para predicciones ML
- `ml_menu.py` menú interactivo para ML
- `setup_scheduler.bat` configuración para Windows Task Scheduler
- `requirements.txt` dependencias del proyecto
- `data/` directorio para bases de datos y logs
- `models/` directorio para modelos ML entrenados

## Contexto Importante
- El proyecto debe manejar múltiples juegos: Primitiva, Bonoloto, Euromillones, etc.
- Cada juego tiene reglas diferentes (números, complementarios, etc.)
- Las estadísticas deben actualizarse diariamente
- Considerar cambios normativos (ej: de 5 a 6 números acertados)
- CSV de Primitiva contiene todos los sorteos desde 1985 (4123 sorteos)
- Formato CSV: FECHA; N1;N2;N3;N4;N5;N6;C;R;Joker;...
- URL base para CSVs: `https://lawebdelaprimitiva.com/?tipo_loteria={CODIGO}&action=descarga_historico&tipo_archivo=text/csv`
- Códigos de juego: PRI (Primitiva), BON (Bonoloto), GPR (El Gordo), EMI (Euromillones)
- Euromillones usa estrellas en lugar de complementario/reintegro
- La base de datos ya tiene datos históricos de todos los juegos

## Tracking de Uso
- Total tareas completadas: 15
- Agentes utilizados: ninguno
- Modelos utilizados: ninguno
