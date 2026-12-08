# Diseño de la solución

## Problema y alcance
El Centro Horizonte recibe consultas administrativas sobre cursos, inscripciones, horarios y certificaciones. El prototipo resuelve la lectura automatizada de estas consultas, clasificándolas para responderlas con información oficial o derivarlas a un humano. El alcance se limita a consultas en texto plano (`.txt`), usando solo datos sintéticos y la documentación local proporcionada, sin interfaz gráfica ni bases de datos externas.

## Recorrido de una consulta
1. **Python (`processor.py`):** Lee el archivo `.txt` del `inbox/`, extrae su ID y verifica que no haya sido procesado antes. Envía un JSON al Webhook de n8n y, al recibir la respuesta, valida que cumpla el contrato y guarda el estado en un JSON local.
2. **n8n (Workflow):** Recibe la petición HTTP, lee el archivo `knowledge_base.md` desde el contenedor, extrae su texto, lo inyecta junto con la consulta en el prompt, y se comunica con la API de Gemini.
3. **Gemini (Modelo de Lenguaje):** Analiza la consulta contra la documentación inyectada. Decide si la respuesta es `resolved` (fundamentando con fuentes) o `needs_review` (explicando la falta de información o ambigüedad), devolviendo estrictamente un JSON.

## Decisiones
- **Estado y clasificación:** Usamos la política estricta: si todo se puede responder con la documentación, es `resolved`. Si es ambiguo, falta info o es fuera de alcance, es `needs_review`. Si es un fallo técnico, es `error`.
- **Fundamentación:** Gemini tiene prohibido inventar datos. Si es `resolved`, debe citar al menos un ID de fuente válido (`institucion`, `cursos`, etc.).
- **Persistencia:** Se usa un diccionario en Python para almacenar los resultados. Elegimos un diccionario porque permite buscar, actualizar y verificar el estado de una consulta por su ID de forma instantánea (complejidad O(1)), evitando recorrer listas enteras. Al guardarlo como JSON en `data/state.json`, el estado sobrevive entre ejecuciones. Al iniciar, si una consulta ya está en `resolved` o `needs_review`, se omite. Si está en `error`, se reintenta.
- **Errores:** Los fallos de red o respuestas que incumplen el contrato se capturan con `try/except` y se guardan como `error`, permitiendo reintentos futuros sin sobrescribir un archivo de estado corrupto.

## Uso responsable de IA
La documentación institucional se envía a Gemini como contexto, no para entrenar el modelo. Solo se procesan datos sintéticos; no se envían datos reales ni información personal. La API Key se almacena de forma encriptada en las credenciales de n8n y nunca se sube al repositorio. El sistema comunica claramente cuando una consulta requiere revisión humana para evitar respuestas erróneas.

## Organización del trabajo
- **Joel:** Desarrollo de `processor.py` y validación del contrato JSON.
- **Estela:** Construcción del workflow en n8n, diseño del prompt y configuración de la credencial de Gemini.
- **Cristian:** Integración de componentes, ejecución de las pruebas técnicas y documentación en `docs/pruebas.md`.
- **Revisión:** Todos los cambios se integran mediante Pull Requests en GitHub, requiriendo la aprobación de al menos un compañero que no sea el autor del código.

## Workflow de n8n

El flujo `Consultas Horizonte` expone un webhook POST en `/webhook/consultas`
y devuelve un JSON con el contrato definido (`id`, `category`, `status`,
`answer`, `reason`, `sources`).

Nodos, en orden:
1. **Webhook:** recibe `{"id": "...", "question": "..."}`.
2. **Read/Write Files from Disk + Extract from File:** leen `knowledge_base.md` y lo convierten en texto.
3. **Basic LLM Chain + Google Gemini Chat Model:** responde usando únicamente
   la documentación y decide entre `resolved` y `needs_review`.
4. **Code in JavaScript:** valida y normaliza la salida del modelo.
5. **Respond to Webhook:** devuelve el JSON final.

Modelo: Gemini 3.5 Flash Lite. Se eligió porque `gemini-2.5-flash` ya no
estaba disponible para cuentas nuevas.

Política de derivación: se usa `needs_review` cuando falta información, la
consulta es ambigua, está fuera del alcance o requiere gestión humana. La
ausencia de información no se interpreta como que algo no existe.

URL de producción: `http://localhost:5678/webhook/consultas`
