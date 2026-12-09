# Bitácora del equipo

## Integrantes y acuerdos
- **Joel:** Programador Python.
- **Estela:** Diseñadora de Workflow n8n y Gemini.
- **Cristian:** Integración, pruebas y documentación.
Acordamos usar ramas protegidas y Pull Requests para revisar el trabajo cruzado.

## Registro de trabajo
**Fecha:** 6/12/2026
- **Propósito:** Reunión inicial, diseño y configuración del repositorio.
- **Cambios:** Definimos el problema, el recorrido de los datos y la política de estados. Creamos la carpeta `docs` y redactamos el diseño inicial.
- **Decisiones:** Usaremos GitHub con revisión obligatoria de PRs.

- **Fecha:** 7/12/2026
- **Propósito:** Probar la protección de la rama `main`.
- **Cambios:** Se abrió el PR #2 ("Prueba de candado") desde `feat/starter-joel` hacia `main`, con un cambio mínimo en `README.md`. Mientras no había aprobación, GitHub mostró "Review required" y "Merging is blocked". Después de que otra cuenta (`aletse088-cmd`) aprobó el PR, se habilitó el botón de merge y el PR se fusionó (commit `3ed690c`).
- **Decisiones:** `main` exige al menos 1 aprobación de una persona con permisos de escritura, y nadie puede aprobar su propio PR. Todo cambio va por rama, PR y revisión cruzada.
- **Evidencia:** PR #2: https://github.com/jarciadca/utec_proyecto_final/pull/2

- **Fecha:** 8/12/2026
- **Propósito:** Publicar y validar el workflow de n8n con Gemini y documentarlo para integrarlo con el código Python de Joel.
- **Cambios:** Se publicó el workflow `Consultas Horizonte` y quedó activo el webhook de producción `POST /webhook/consultas`. Se probaron tres consultas con curl: `consulta_001` devolvió `resolved` con `sources: ["institucion"]`; `consulta_002` (precio y cuotas) devolvió `needs_review` porque la documentación no informa costos ni cuotas; `consulta_003` (capital de Francia) devolvió `needs_review` con categoría `fuera_de_alcance` y `sources: []`. Se exportó el workflow como `workflow.json` (con el prompt incluido y sin API keys en texto plano) y se agregó la sección "Workflow de n8n" en `docs/diseno.md`. Se subió todo a la rama `feat/workflow-n8n` (commit `92520f7`), sin los archivos `consulta*.json` de prueba.
- **Decisiones:** Se usa Gemini 3.5 Flash Lite porque `gemini-2.5-flash` ya no estaba disponible para cuentas nuevas. Se deriva con `needs_review` cuando falta información, la consulta es ambigua, está fuera de alcance o requiere gestión humana; la ausencia de información no se interpreta como que algo no existe. `fuera_de_alcance` se devuelve en `category`, no en `reason`.
- **Problemas:** El error 404 en producción se debía a que el workflow no estaba publicado. El error 422 venía de las comillas del JSON en PowerShell, y se resolvió enviando el JSON desde un archivo UTF-8 con `--data-binary`.
- **Pendientes:** Esperar la aprobación del PR #4 por jarciadca o Cristian. Coordinar con Joel la conexión de su Python al webhook: n8n solo escucha en `127.0.0.1:5678`, así que debe probar desde la misma máquina o hay que abrir el puerto. Confirmar que Joel lee `category` para el caso `fuera_de_alcance`.
- **Evidencia:** Rama `feat/workflow-n8n`, commit `92520f7`. PR #4: https://github.com/jarciadca/utec_proyecto_final/pull/4

**Fecha:** 8/12/2026
- **Propósito:** Implementar el procesador Python e integrarlo con el webhook ya publicado por Estela.
- **Cambios:** Se implementó `processor.py` (Tarea 2). Incluye lectura de los archivos de `inbox/`, validación estricta del contrato JSON (6 campos), manejo de excepciones (`try/except`) para fallos de red y persistencia del diccionario en `data/state.json` para no reprocesar consultas.
- **Decisiones:** Se usó un diccionario indexado por ID para búsquedas instantáneas y se guarda en disco tras cada consulta para no perder progreso. Se acordó que el procesador lea `category` para manejar correctamente el caso de `fuera_de_alcance`.
- **Uso de IA:** Usamos IA para generar la estructura inicial de la función `validar_respuesta`. Tuvimos que corregir el código generado para verificar que si el estado es `resolved`, el campo `answer` no sea nulo y la lista `sources` no esté vacía.
- **Pendientes:** Realizar las pruebas de integración completas (Tarea 4) y las comprobaciones de fallos (Tarea 5).

- **Fecha:** 8/12/2026
- **Propósito:** Revisar y probar el PR #5 de Joel (procesador Python).
- **Cambios:** Se revisó `processor.py` y se ejecutó contra el webhook de producción de n8n con las 12 consultas del `inbox`: 10 `resolved` y 2 `needs_review`, sin errores de contrato ni de conexión. Una segunda corrida saltó las 12 consultas ya procesadas, lo que confirma la persistencia en `data/state.json`. Se verificó contra `knowledge_base.md` que las respuestas de `consulta_009` y `consulta_011` se apoyan en una negación explícita de la documentación.
- **Decisiones:** Se aprobó el PR #5 con sugerencias no bloqueantes: validar `answer: null` y `reason` no vacío en `needs_review`, validar `reason: null` en `resolved`, y guardar el estado también cuando la consulta está vacía. El PR #5 se fusionó en `main`.
- **Evidencia:** PR #5: https://github.com/jarciadca/utec_proyecto_final/pull/5

- **Fecha:** 9/12/2026
- **Propósito:** Alinear la visión global del equipo mediante la creación de un diagrama de arquitectura y flujo de ejecución.
- **Cambios:** Tras haber construido y probado el procesador en Python, notamos que cada integrante tenía una visión parcial de su propio componente. Para resolver esto, diseñamos un diagrama de arquitectura del sistema que unifica los actores. Luego, generamos una versión mejorada que enumera el "Ciclo de vida de una consulta" en 8 pasos cronológicos (desde la lectura del `.txt` hasta el guardado en `state.json`), incluyendo las flechas de lectura y escritura del estado, y aclarando el rol del volumen de Docker (`n8n_data`). El diagrama se guardó en la carpeta `presentacion/` para su uso en la defensa oral.
- **Decisiones:** Decidimos documentar este flujo *después* de programar, porque nos permitió validar que el diseño visual coincidiera exactamente con la lógica real implementada. Acordamos usar los términos "Arquitectura del Sistema" y "Flujo de Ejecución" para estandarizar nuestro lenguaje técnico de cara a la evaluación.
- **Uso de IA:** Utilizamos IA generativa para crear la representación visual. Iteramos el prompt tres veces: la primera IA cometió errores de lógica (conectó Gemini directamente al `state.json`), así que le indicamos la corrección (el flujo debía ser Gemini -> n8n -> Python -> JSON). Finalmente, verificamos manualmente que los números del 1 al 8 coincidieran con el código de `processor.py`.
- **Evidencia:** Diagrama `diagrama-arquitectura-sistema.png` en la carpeta `presentacion/`