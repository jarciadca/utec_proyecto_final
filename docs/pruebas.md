# Registro de pruebas

## Entorno y procedimiento

- **Fecha:** 10/12/2026 (Tareas 4 y 5)
- **Responsable:** Cristian (`test/integracion-sistema` y `test/pruebas-mejora`)
- **Modelo:** `gemini-3.5-flash-lite` (credencial local en n8n, sin claves en el repositorio)
- **n8n:** `2.46.5` en Docker (`docker compose up -d --wait`), workflow publicado en producción (`http://127.0.0.1:5678/webhook/consultas`)
- **Python / comando:** Python 3.15.0 (`py processor.py`)
- **Datos y repetición:**
  1. **Línea base (Tarea 4):** Se eliminó `data/state.json`, se ejecutó `py processor.py` sobre las 12 consultas de `inbox/`, se repitió para validar persistencia y se borró `consulta_001` para probar reintento selectivo.
  2. **Casos propios y 5 comprobaciones (Tarea 5):** Se agregaron `consulta_extra_01.txt` a `03.txt` en `inbox/` y se corrieron las 5 comprobaciones técnicas sobre una copia de `data/state.json`.
  3. **Comparación de mejora (Tarea 5):** Se ajustó la regla 4 del prompt en n8n/`workflow.json` y se reejecutaron las 12 consultas públicas completas desde un estado limpio. `config.json` y `data/*.json` están excluidos por `.gitignore`.

## Casos y resultados

| Caso o identificador | Entrada o condición | Comportamiento esperado antes de ejecutar | Resultado observado | Fuentes y evidencia | Conclusión y acción |
|---|---|---|---|---|---|
| `consulta_001` | Archivo `inbox/consulta_001.txt` | `resolved` | `resolved` | `category: cursos`, `sources: ['cursos']` | Cumple. |
| `consulta_002` | Archivo `inbox/consulta_002.txt` | `resolved` | `resolved` | `category: calendario`, `sources: ['calendario']` | Cumple. |
| `consulta_003` | Archivo `inbox/consulta_003.txt` | `resolved` | `resolved` | `category: inscripciones`, `sources: ['inscripciones']` | Cumple. |
| `consulta_004` | Archivo `inbox/consulta_004.txt` | `resolved` | `resolved` | `category: cursos`, `sources: ['cursos']` | Cumple. |
| `consulta_005` | Archivo `inbox/consulta_005.txt` | `resolved` | `resolved` | `category: certificaciones`, `sources: ['certificaciones']` | Cumple. |
| `consulta_006` | Archivo `inbox/consulta_006.txt` | `resolved` | `resolved` | `category: institucion`, `sources: ['institucion']` | Cumple. |
| `consulta_007` | Archivo `inbox/consulta_007.txt` | `resolved` | `resolved` | `category: calendario`, `sources: ['inscripciones', 'calendario']` | Cumple. |
| `consulta_008` | Archivo `inbox/consulta_008.txt` | `resolved` | `resolved` | `category: certificaciones`, `sources: ['cursos', 'certificaciones']` | Cumple. |
| `consulta_009` | Archivo `inbox/consulta_009.txt` | `needs_review` | `needs_review` | `category: calendario`, `sources: ['inscripciones', 'calendario']` | Cumple. |
| `consulta_010` | Archivo `inbox/consulta_010.txt` | `needs_review` | `needs_review` | `category: inscripciones`, `sources: ['inscripciones']` | Cumple. |
| `consulta_011` (línea base) | Archivo `inbox/consulta_011.txt` | `needs_review` | `resolved` | `category: calendario`, `sources: ['cursos', 'calendario']` | Fallo inicial: interpretó falta de fechas como respuesta válida; corregido en mejora. |
| `consulta_012` | Archivo `inbox/consulta_012.txt` | `needs_review` | `needs_review` | `category: cursos`, `sources: ['cursos']` | Cumple. |
| `consulta_extra_01` (propia) | Fuera de alcance (carrera de medicina y convenios) | `needs_review` | `needs_review` | `category: fuera_de_alcance`, motivo explica que no está en la base | Cumple. |
| `consulta_extra_02` (propia) | Ambigua ("horario del próximo curso" sin especificar cuál) | `needs_review` | `needs_review` | `category: calendario`, motivo señala ambigüedad entre varios cursos | Cumple. |
| `consulta_extra_03` (propia) | Multiparte (correo administrativo + excepción fuera de fecha) | `needs_review` | `needs_review` | `category: inscripciones`, deriva el conjunto por requerir gestión humana | Cumple. |
| Comprobación 1: Persistencia | Reejecución con consultas ya finalizadas | Omitir `resolved` y `needs_review` sin llamar a n8n | Saltó las consultas ya procesadas (`ya fue procesada`) | Consola y `data/state.json` | Cumple. |
| Comprobación 2: Fallo técnico | `docker compose stop` + `consulta_test_fallo.txt` | Guardar `error` con motivo y conservar las 15 previas | `Total guardadas: 16`, `test_fallo: error` (`WinError 10061`) | Consola y copia de `data/state.json` | Cumple. |
| Comprobación 3: Reintento de `error` | `docker compose up -d --wait` + `py processor.py` | Reintentar solo la consulta en `error` y saltar las 15 previas | Reenvió `consulta_test_fallo` (`resolved`) y saltó las 15 | Consola | Cumple. |
| Comprobación 4: Estado corrupto | `{corrupto` en copia de `data/state.json` | Error visible sin sobrescribir el archivo | `ADVERTENCIA: El archivo data/state.json está corrupto. No se sobrescribirá.` | `cat data/state.json` siguió mostrando `{corrupto` | Cumple. |
| Comprobación 5: Consulta vacía | Archivo `consulta_test_vacia.txt` sin contenido | Registrar `error` en estado sin perder previas | Imprimió `Error: consulta_test_vacia está vacía.`, pero en JSON quedó `None` | Consola y `data/state.json` | Hallazgo: `continue` evita guardar el `error` en disco (ver Limitaciones). |

## Comparación de una mejora

- **Cambio aplicado:** Se refinó la regla 4 del prompt en n8n y `workflow.json` para indicar explícitamente que frases de la documentación como *"no publica información"*, *"no hay fechas anunciadas"* o *"no hay horarios confirmados"* sobre actividades o fechas futuras no responden la consulta y deben clasificarse siempre como `needs_review` (reservando `resolved` con negación solo para hechos o requisitos actuales descartados explícitamente).
- **Motivo:** En la línea base de Tarea 4, `consulta_011` (*"¿Habrá cursos presenciales durante enero de 2027?"*) devolvió `resolved` repitiendo que no había fechas anunciadas, incumpliendo la política de disponibilidad futura no publicada.
- **Resultado antes vs. después (12 consultas públicas completas):**
  - **Antes:** 11/12 coincidieron con lo esperado (`001–008` `resolved`; `009, 010, 012` `needs_review`; `011` dio `resolved` erróneamente).
  - **Después:** 12/12 coincidieron con lo esperado (`001–008` `resolved` y `009–012` `needs_review`, con `consulta_011` en `category: calendario`, `sources: ['calendario', 'cursos']`), sin regresiones en las otras 11 consultas.

## Limitaciones

- **Persistencia ante consulta vacía (`processor.py`):** En la comprobación 5, cuando un archivo `.txt` está vacío, `processor.py` asigna `error` en memoria y ejecuta `continue` antes de llegar a `guardar_estado()`, por lo que el error se muestra en consola pero no queda persistido en `data/state.json`.