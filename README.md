# Sistema inteligente de gestión de consultas — Centro Horizonte

Solución del equipo para clasificar y responder consultas administrativas del Centro Horizonte usando Python, n8n y Gemini (`gemini-3.5-flash-lite`) a partir de la base de conocimiento institucional, derivando a revisión humana cuando falta información, hay ambigüedad o la consulta está fuera de alcance.

## Integrantes y roles

- **Joel:** Procesador Python (`processor.py`), validación de contrato JSON y persistencia en `data/state.json`.
- **Estela:** Workflow en n8n (`workflow.json`), integración con Gemini y política de estados.
- **Cristian:** Integración HTTP, pruebas, documentación (`docs/pruebas.md`, `README.md`) y consolidación de entrega.

## Cómo funciona la solución

1. `processor.py` lee los archivos `.txt` de `inbox/` (cada nombre de archivo es su `id`) y omite las consultas que ya estén en `data/state.json` con estado `resolved` o `needs_review`.
2. Envía cada consulta pendiente mediante `http_client.py` (`call_n8n`) al webhook de producción de n8n (`POST /webhook/consultas`).
3. n8n lee `knowledge/knowledge_base.md` (montado en `/files/knowledge/knowledge_base.md`), consulta a `gemini-3.5-flash-lite` con las reglas de política de estados y devuelve un JSON con `id`, `category`, `status`, `answer`, `reason` y `sources`.
4. `processor.py` valida el contrato de 6 campos y guarda el resultado en `data/state.json` tras cada consulta. Si ocurre un fallo técnico de conexión, registra `error` conservando los resultados previos para reintentar en la siguiente ejecución.

## Estructura principal del proyecto

| Archivo o carpeta | Función |
|---|---|
| `compose.yaml` | Instancia local de n8n (`2.46.5`) con volumen persistente |
| `processor.py` | Procesador principal, validación de contrato y persistencia |
| `http_client.py` | Cliente HTTP (`call_n8n`) para comunicarse con el webhook |
| `workflow.json` | Workflow exportado de n8n con el prompt y conexión a Gemini |
| `config.example.json` | Configuración de ejemplo sin claves (copiar a `config.json`) |
| `knowledge/knowledge_base.md` | Base de conocimiento sintética del Centro Horizonte |
| `inbox/` | 12 consultas públicas (`consulta_001`–`012`) + 3 casos propios (`consulta_extra_01`–`03`) |
| `data/` | Carpeta local para `state.json` (excluida de Git por `.gitignore`) |
| `docs/` | Documentación del equipo: diseño, bitácora y registro de pruebas |

## Cómo configurar y ejecutar desde una copia limpia

Para la instalación base de herramientas, consultar la [guía de inicio](guia_de_inicio.md).

1. **Crear la configuración local** (en la raíz del proyecto):
   - En Windows (Git Bash) / Linux / macOS:
     ```bash
     cp config.example.json config.json
     ```
2. **Levantar n8n con Docker:**
   ```bash
   docker compose up -d --wait