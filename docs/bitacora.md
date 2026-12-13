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
- **Fecha:** 10/12/2026
- **Propósito:** Tarea 4 - Integración del procesador Python con el workflow de n8n, línea base de las 12 consultas y prueba de persistencia.
- **Cambios:** Se configuró el entorno local (`config.json` desde `config.example.json`, Docker/n8n 2.46.5 con credencial propia de Gemini y `workflow.json` publicado en producción). Se ejecutó `py processor.py` sobre las 12 consultas de `inbox/` (11 coincidieron con lo esperado; `consulta_011` devolvió `resolved` en lugar de `needs_review`), se verificó la persistencia en una segunda corrida y el reintento selectivo borrando `consulta_001` de `data/state.json`. Se registró la línea base en `docs/pruebas.md`.
- **Decisiones:** Documentar la discrepancia de `consulta_011` en `docs/pruebas.md` como línea base antes de aplicar ajustes en la Tarea 5.
- **Uso de IA:** Se usó IA para guiar los comandos de verificación local, importación en n8n y redacción de la tabla de `docs/pruebas.md`. Todo se verificó contra las salidas reales de `py processor.py` y `data/state.json`.
- **Pendientes:** Abrir PR de `test/integracion-sistema` para revisión de Joel o Estela y continuar con la Tarea 5 (3 casos propios y 5 comprobaciones obligatorias sobre copia del estado).

- **Fecha:** 10/12/2026
- **Propósito:** Tarea 5 - Casos propios, 5 comprobaciones técnicas y comparación de mejora en el prompt.
- **Cambios:** Se crearon 3 casos propios en `inbox/` (`consulta_extra_01.txt` a `03.txt`: fuera de alcance, ambigua y multiparte con gestión humana), obteniendo `needs_review` en los tres. Se ejecutaron las 5 comprobaciones técnicas sobre copia de `data/state.json` (persistencia, fallo con n8n detenido, reintento al recuperar n8n, estado corrupto y consulta vacía). Se ajustó la regla 4 del prompt en n8n y `workflow.json` para derivar correctamente disponibilidad futura no publicada y se reejecutaron las 12 consultas públicas, pasando de 11/12 a 12/12 aciertos sin regresiones. Todo quedó documentado en `docs/pruebas.md`.
- **Dificultades:** Al editar el prompt en n8n el campo pasó momentáneamente a modo `Fixed` y devolvió `fuera_de_alcance` en las 12 consultas hasta restaurar el modo `Expression`. Además, la comprobación 5 detectó que `processor.py` no persiste en `data/state.json` las consultas vacías por un `continue` previo a `guardar_estado()`.
- **Uso de IA:** Se usó IA para diseñar los 3 casos propios, los comandos de las 5 comprobaciones y el refinamiento de la regla 4 del prompt. Todos los resultados fueron verificados con ejecuciones reales de `py processor.py`.
- **Pendientes:** Abrir PR de `test/pruebas-mejora` para revisión de Joel o Estela y pasar a la Tarea 6 (consolidación de README y presentación).

- **Fecha:** 10/12/2026
- **Propósito:** Aplicar en mi n8n la regla 4 del prompt acordada en el PR #9 y verificar la línea base con estado limpio.
- **Cambios:** Se revisó el PR #8 (Tarea 4) y el PR #9 (Tarea 5). Se actualizó la regla 4 del nodo Basic LLM Chain, se mantuvo el prompt en modo Expression y se republicó el workflow. Se ejecutó `processor.py` con estado limpio sobre las 15 consultas del `inbox` (12 públicas y 3 propias): `consulta_001` a `008` `resolved`, `consulta_009` a `012` `needs_review` y los 3 casos propios `needs_review`. Frente a la corrida del 8/12 solo cambiaron `consulta_009` y `consulta_011`, de `resolved` a `needs_review`. Una segunda corrida saltó las 15 consultas ya procesadas.
- **Decisiones:** Se acepta la regla 4 más estricta: las frases de la documentación como "no publica información" o "no hay fechas anunciadas" sobre disponibilidad futura no justifican `resolved`. Se corrige el criterio del 8/12, cuando se habían dado por válidas las respuestas de `consulta_009` y `consulta_011`.
- **Problemas:** En `consulta_extra_01` la categoría es `fuera_de_alcance` pero `sources` es `["institucion"]`; el prompt admite `[]` en ese caso. Pendiente decidir si se ajusta el prompt.
- **Pendientes:** Agregar un caso propio que deba salir `resolved`, reejecutar las 12 más de una vez para medir la variación entre corridas, y que Joel guarde el estado cuando la consulta está vacía.
- **Evidencia:** PR #8 y PR #9 en `https://github.com/jarciadca/utec_proyecto_final/pulls`; salida de consola del 10/12.

- **Fecha:** 11/12/2026
- **Propósito:** Aplicar mejoras de optimización y robustez en el procesamiento de archivos del `processor.py` (Tarea 5).
- **Cambios:** 
    1. Se modificó la lectura de la carpeta `inbox` agregando la función `sorted()`. Antes, el orden de procesamiento dependía de cómo el sistema operativo listaba los archivos, lo que hacía que las ejecuciones no fueran 100% reproducibles.
    2. Se reemplazó el uso de `.replace(".txt", "")` por `os.path.splitext(archivo)[0]` para extraer el ID de la consulta. 
- **Decisiones:** 
    - Decidimos usar `sorted()` para garantizar que las consultas se procesen siempre en orden alfabético (del 001 al 012), facilitando la comparación de resultados y la depuración de errores. No mejora la velocidad, pero sí la reproducibilidad del sistema.
    - Elegimos `os.path.splitext()` porque es una función nativa del sistema operativo mucho más segura y robusta que un `replace`. Si un archivo tuviera un nombre extraño (ej. `consulta.txt.txt`), el `replace` habría borrado ambos `.txt`, mientras que `splitext` separa inteligentemente el nombre de la última extensión, retornando una tupla segura.
- **Uso de IA:** Se consultó a la IA sobre buenas prácticas de Python para el manejo de archivos. La IA sugirió ambas mejoras, las cuales fueron probadas localmente y verificadas contra el archivo `state.json` para confirmar que el orden y los IDs se generaran correctamente.
- **Evidencia:** Cambios aplicados en `processor.py`. (Si tienes un PR abierto para esto, puedes poner el enlace aquí).

- **Fecha:** 12/12/2026
- **Propósito:** Tarea 6 - Consolidación de entrega final, diagrama de arquitectura, README y presentación.
- **Cambios:** Se integraron las diapositivas de pruebas, mejora y demo en la presentación del equipo, se agregó el diagrama `docs/arquitectura_flujo.jpg`, se actualizó `README.md` con instrucciones reproducibles y enlace a Google Slides, y se creó `presentacion/README.md` con el guion de defensa. Se verificó que no existan secretos ni archivos locales rastreados en Git.
- **Pendientes:** Aprobación y merge del PR final (`docs/entrega-final`) y ensayo grupal previo a la exposición.
- **Fecha:** 13/12/2026
- **Propósito:** Solucionar un bug de persistencia y consolidar la presentación final.
- **Cambios (Código):** Se corrigió un error detectado en las pruebas de la Tarea 5. Cuando una consulta estaba vacía, el procesador la marcaba como error en memoria, pero un `continue` mal ubicado hacía que se saltara la función `guardar_estado()`, por lo que el error no se persistía en el disco. Se agregó la llamada a `guardar_estado()` justo antes del `continue` en el bloque de validación de consultas vacías.
- **Cambios (Documentación):** Se finalizó la presentación oficial del proyecto, que resume la arquitectura, el flujo de ejecución, las decisiones técnicas y los resultados de las pruebas. La presentación se subió a Google Drive y se generó el enlace público de lectura.
- **Decisiones:** Consideramos que documentar y solucionar este bug era crucial para cumplir con el requisito de resiliencia. Cualquier fallo técnico, incluso una consulta vacía, debe quedar registrado en el `state.json`.
- **Evidencia:** 
  - Código corregido en `processor.py`.
  - Presentación final: https://docs.google.com/presentation/d/17WwX8BbgMjzcja8j1cdJPo7YlKiVlnvq/edit?usp=drive_link&ouid=115041037372914402841&rtpof=true&sd=true
