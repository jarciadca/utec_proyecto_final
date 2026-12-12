# Sistema inteligente de gestión de consultas — Centro Horizonte

Solución del equipo para clasificar y responder consultas administrativas del Centro Horizonte usando Python, n8n y Gemini (`gemini-3.5-flash-lite`) a partir de la base de conocimiento institucional, derivando a revisión humana cuando falta información, hay ambigüedad o la consulta está fuera de alcance.

## Integrantes y roles

- **Joel Arcia:** Procesador Python (`processor.py`), validación de contrato JSON, persistencia en `data/state.json` y optimización determinista (`sorted`, `os.path.splitext`).
- **Estela Midón:** Workflow en n8n (`workflow.json`), integración con Gemini y política de estados.
- **Cristian Jara:** Integración HTTP, pruebas, documentación (`docs/pruebas.md`, `README.md`), presentación y consolidación de entrega.

## Arquitectura y flujo de una consulta

[docs/arquitectura_flujo.jpg]

1. `processor.py` lee en orden alfabético los archivos `.txt` de `inbox/` (extrayendo el `id` con `os.path.splitext`) y omite los ya finalizados (`resolved` o `needs_review`) en `data/state.json`.
2. Envía cada consulta pendiente mediante `http_client.py` (`call_n8n`) al webhook de producción de n8n (`POST /webhook/consultas`).
3. n8n lee `knowledge/knowledge_base.md` (montado en `/files/knowledge/knowledge_base.md`), consulta a `gemini-3.5-flash-lite` con las reglas de política de estados y devuelve un JSON de 6 campos (`id`, `category`, `status`, `answer`, `reason`, `sources`).
4. `processor.py` valida el contrato y guarda el estado en `data/state.json` tras cada consulta. Ante un fallo técnico de conexión, registra `error` conservando los resultados previos para reintentar en la siguiente ejecución.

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
| `docs/` | Diseño, bitácora, registro de pruebas y diagrama de arquitectura |
| `presentacion/` | Guion de defensa y reparto de demostraciones en vivo |

## Cómo configurar y ejecutar desde una copia limpia

Para la instalación base de herramientas, consultar la [guía de inicio](guia_de_inicio.md).

1. **Crear la configuración local** (en la raíz del proyecto):
   ```bash
   cp config.example.json config.json
