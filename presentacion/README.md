# Presentación y guion de defensa — Centro Horizonte

- **Integrantes:** Joel Arcia, Estela Midón y Cristian Jara
- **Presentación oficial (Google Slides):** [Abrir presentación del equipo](https://docs.google.com/presentation/d/17WwX8BbgMjzcja8j1cdJPo7YlKiVlnvq/edit?usp=sharing&ouid=115041037372914402841&rtpof=true&sd=true)

## Reparto de la exposición y demostración en vivo

1. **Introducción y arquitectura (todos):** problema del Centro Horizonte, flujo `inbox/` → `processor.py` → n8n → Gemini → `data/state.json` y política de estados (`resolved`, `needs_review`, `error`).
2. **Joel — Procesador Python y persistencia:** explica `processor.py`, validación del contrato de 6 campos y optimizaciones (`sorted`, `os.path.splitext`). Ejecuta `py processor.py` en vivo para mostrar un caso `resolved` y la omisión en la segunda corrida.
3. **Estela — Workflow n8n, Gemini y mejora del prompt:** muestra el workflow en `http://localhost:5678`, la lectura de `/files/knowledge/knowledge_base.md`, un caso `needs_review` y el ajuste de la regla 4 (`consulta_011`, de 11/12 a 12/12 sin regresiones).
4. **Cristian — Integración, pruebas y fallo técnico:** recorre `docs/pruebas.md` (12/12, 3 casos propios, 5 comprobaciones) y realiza la demo en vivo de fallo técnico (`docker compose stop` → `py processor.py` registra `error` conservando el estado previo → `docker compose up -d --wait` → reintento exitoso).

## Puntos clave para preguntas del tribunal
- **Seguridad:** datos 100% sintéticos; API Keys solo en la credencial local de n8n; `config.json` y `data/*.json` excluidos por `.gitignore`.
- **Reintentos:** un intento por ejecución para evitar bucles infinitos y cuidar la cuota gratuita.
- **Limitación documentada:** un `.txt` vacío muestra error en consola pero no se persiste en `data/state.json` por un `continue` previo a `guardar_estado()`.
