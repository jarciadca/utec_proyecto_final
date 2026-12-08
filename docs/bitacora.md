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
