# Registro de pruebas

## Entorno y procedimiento

- **Fecha:** 10/12/2026 (Tarea 4 - Integración y línea base)
- **Responsable:** Cristian (`test/integracion-sistema`)
- **Modelo:** `gemini-3.5-flash-lite` (credencial local en n8n, sin claves en el repositorio)
- **n8n:** `2.46.5` en Docker (`docker compose up -d --wait`), workflow publicado en producción (`http://127.0.0.1:5678/webhook/consultas`)
- **Python / comando:** Python 3.15.0 (`py processor.py`)
- **Datos y repetición:** Se eliminó `data/state.json` previo, se ejecutó `py processor.py` sobre las 12 consultas de `inbox/`, se ejecutó una segunda vez para validar persistencia y luego se eliminó `consulta_001` del JSON para probar el reintento selectivo. `config.json` y `data/state.json` quedan excluidos por `.gitignore`.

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
| `consulta_011` | Archivo `inbox/consulta_011.txt` | `needs_review` | `resolved` | `category: calendario`, `sources: ['cursos', 'calendario']` | Difiere de lo esperado; revisar fundamentación y prompt en Tarea 5. |
| `consulta_012` | Archivo `inbox/consulta_012.txt` | `needs_review` | `needs_review` | `category: cursos`, `sources: ['cursos']` | Cumple. |
| Persistencia (corrida 2) | `py processor.py` con las 12 ya guardadas | Omitir las 12 consultas sin llamar a n8n | Saltó las 12 (`ya fue procesada`) | Salida de consola y `data/state.json` intacto | Cumple. |
| Reintento selectivo | Se borró solo `consulta_001` de `data/state.json` | Reprocesar solo `consulta_001` y saltar `002–012` | Envió `consulta_001` (`resolved`) y saltó `002–012` | Salida de consola (`Enviando consulta_001 a n8n...`) | Cumple. |

## Comparación de una mejora

*(Pendiente para Tarea 5: describir la mejora propuesta, el motivo y comparar resultados antes/después sobre el conjunto público completo).*

## Limitaciones

- **Decisión de derivación (`consulta_011`):** En la línea base inicial devolvió `resolved` apoyándose en `cursos` y `calendario`, cuando en el diseño inicial estaba prevista como `needs_review`. Se evaluará en la Tarea 5 junto con la revisión de fundamentación.