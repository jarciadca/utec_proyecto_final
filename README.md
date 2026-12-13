# Sistema inteligente de gestión de consultas — Centro Horizonte

Solución del equipo para clasificar y responder consultas administrativas del Centro Horizonte usando Python, n8n y Gemini (`gemini-3.5-flash-lite`) a partir de la base de conocimiento institucional, derivando a revisión humana cuando falta información, hay ambigüedad o la consulta está fuera de alcance.

## Integrantes y roles

- **Joel Arcia:** Procesador Python (`processor.py`), validación de contrato JSON, persistencia en `data/state.json`, optimización determinista (`sorted`, `os.path.splitext`) y corrección de persistencia en consultas vacías.
- **Estela Midón:** Workflow en n8n (`workflow.json`), integración con Gemini y política de estados.
- **Cristian Jara:** Integración HTTP, pruebas, documentación (`docs/pruebas.md`, `README.md`), presentación y consolidación de entrega.

## Arquitectura y flujo de una consulta

![Diagrama de arquitectura y flujo de datos](docs/arquitectura_flujo_datos.jpeg)

1. `processor.py` lee en orden alfabético los archivos `.txt` de `inbox/` (extrayendo el `id` con `os.path.splitext`) y omite los ya finalizados (`resolved` o `needs_review`) en `data/state.json`.
2. Envía cada consulta pendiente mediante `http_client.py` (`call_n8n`) al webhook de producción de n8n (`POST /webhook/consultas`).
3. n8n lee `knowledge/knowledge_base.md` (montado en `/files/knowledge/knowledge_base.md`), consulta a `gemini-3.5-flash-lite` con las reglas de política de estados y devuelve un JSON de 6 campos (`id`, `category`, `status`, `answer`, `reason`, `sources`).
4. `processor.py` valida el contrato y guarda el estado en `data/state.json` tras cada consulta. Ante un fallo técnico de conexión o consulta vacía, registra `error` conservando los resultados previos para reintentar en la siguiente ejecución.

## Estructura principal del proyecto

| Archivo o carpeta | Función |
|---|---|
| `compose.yaml` | Instancia local de n8n (`2.46.5`) con volumen persistente |
| `processor.py` | Procesador principal, validación de contrato y persistencia |
| `http_client.py` | Cliente HTTP (`call_n8n`) para comunicarse con el webhook |
| `workflow.json` | Workflow exportado de n8n con el prompt y conexión a Gemini |
| `config.example.json` | Configuración de ejemplo sin claves (copiar a `config.json`) |
| `knowledge/knowledge_base.md` | Base de conocimiento sintética del Centro Horizonte |
| `inbox/` | 12 consultas públicas (`consulta_001`–`012`) + casos propios y pruebas de borde |
| `data/` | Carpeta local para `state.json` (excluida de Git por `.gitignore`) |
| `docs/` | Diseño, bitácora, registro de pruebas y diagrama de arquitectura |
| `presentacion/` | Guion de defensa y reparto de demostraciones en vivo |

## Cómo configurar y ejecutar desde una copia limpia

Para la instalación base de herramientas, consultar la [guía de inicio](guia_de_inicio.md).

1. **Crear la configuración local** (en la raíz del proyecto):
   ```bash
   cp config.example.json config.json
   ```
2. **Levantar n8n con Docker:**
   ```bash
   docker compose up -d --wait
   ```
3. **Importar y publicar el workflow en n8n:**
   - Abrir `http://localhost:5678` y crear una cuenta local si es la primera vez.
   - Ir a **`+` → Credential**, crear una credencial **Google Gemini(PaLM) Api** con tu propia API Key de Google AI Studio.
   - Crear o abrir un workflow, ir a **`...` → Import from File...** y seleccionar `workflow.json`.
   - En el nodo de Gemini, seleccionar tu credencial y hacer clic en **Publish** (URL de producción: `[http://127.0.0.1:5678/webhook/consultas](http://127.0.0.1:5678/webhook/consultas)`).
4. **Ejecutar el procesador:**
   - En Windows: `py processor.py`
   - En Linux / macOS: `python3 processor.py`

## Cómo reproducir las pruebas y resultados

- **Persistencia:** ejecutar `py processor.py` una vez (procesa `inbox/`) y repetir el comando (omite todas las consultas finalizadas).
- **Fallo técnico y recuperación:** detener n8n con `docker compose stop`, correr `py processor.py` con una consulta nueva (guarda `error` conservando el estado previo), volver a levantar con `docker compose up -d --wait` y reejecutar (reintenta y resuelve).
- **Resultados y mejora:** **12/12** aciertos en el conjunto público tras refinar la regla 4 del prompt (`consulta_011`), **3/3** en casos propios iniciales (`consulta_extra_01`–`03`) y 5 comprobaciones técnicas documentadas. Además, el hallazgo inicial en consulta vacía fue corregido en `processor.py` agregando `guardar_estado()` antes del `continue`.

## Uso responsable de IA

- En ejecución, el sistema utiliza `gemini-3.5-flash-lite` únicamente con la documentación sintética como contexto y credenciales locales en n8n (sin claves ni datos reales en el repositorio).
- Durante el desarrollo y documentación el equipo utilizó asistentes de IA como apoyo, verificando cada salida contra ejecuciones reales del procesador, n8n y los criterios del proyecto.

## Documentación y presentación

- **Enlace a la presentación oficial (Google Slides):** [Ver presentación del equipo](https://docs.google.com/presentation/d/17WwX8BbgMjzcja8j1cdJPo7YlKiVlnvq/edit?usp=drive_link&ouid=115041037372914402841&rtpof=true&sd=true)
- [Guion de presentación y defensa](presentacion/README.md)
- [Diseño de la solución](docs/diseno.md)
- [Bitácora del equipo](docs/bitacora.md)
- [Registro de pruebas y comparación de mejora](docs/pruebas.md)
- [Especificación técnica](especificacion_tecnica.md)
- [Criterios de evaluación](criterios_evaluacion.md)
