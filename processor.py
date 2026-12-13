# processor.py
# Este es el programa principal que lee las consultas y las envía a n8n.
import os
import json
import time
from http_client import call_n8n, WebhookError

# 1. Leer configuración
def leer_configuracion(ruta="config.json"):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: No se encontró {ruta}. Copia config.example.json a config.json")
        exit(1)

# 2. Cargar el estado anterior (si existe)
def cargar_estado(ruta):
    if not os.path.exists(ruta):
        return {}
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"ADVERTENCIA: El archivo {ruta} está corrupto. No se sobrescribirá.")
        exit(1)

# 3. Guardar el estado en el JSON
def guardar_estado(ruta, estado):
    # Nos aseguramos de que la carpeta data exista
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)

# 4. Validar que la respuesta de n8n cumpla el contrato
def validar_respuesta(respuesta, id_esperado):
    campos_obligatorios = ["id", "category", "status", "answer", "reason", "sources"]
    for campo in campos_obligatorios:
        if campo not in respuesta:
            return False, f"Falta el campo '{campo}'"
    
    if respuesta["id"] != id_esperado:
        return False, "El ID de la respuesta no coincide"
    
    if respuesta["status"] not in ["resolved", "needs_review"]:
        return False, "Estado inválido"
        
    # Si está resuelto, debe tener respuesta y fuentes
    if respuesta["status"] == "resolved":
        if not respuesta["answer"]:
            return False, "Falta answer en resolved"
        if not respuesta["sources"]:
            return False, "Falta sources en resolved"
            
    return True, "OK"

# 5. Función principal
def main():
    config = leer_configuracion()
    url_webhook = config["webhook_url"]
    inbox_dir = config["inbox_dir"]
    state_file = config["state_file"]

    estado = cargar_estado(state_file)

    # Leer consultas de la carpeta inbox
    if not os.path.exists(inbox_dir):
        print(f"Error: No existe la carpeta {inbox_dir}")
        return

    #archivos = [f for f in os.listdir(inbox_dir) if f.endswith(".txt")]
    #optimizando
    archivos = sorted(f for f in os.listdir(inbox_dir) if f.endswith(".txt"))
    
    if not archivos:
        print("No hay consultas pendientes en el inbox.")
        return

    for archivo in archivos:
        #id_consulta = archivo.replace(".txt", "")
        #optimizando
        id_consulta = os.path.splitext(archivo)[0]
        
        # Si ya está resuelto o necesita revisión, lo saltamos
        if id_consulta in estado and estado[id_consulta]["status"] in ["resolved", "needs_review"]:
            print(f"Saltando {id_consulta}: ya fue procesada.")
            continue

        ruta_completa = os.path.join(inbox_dir, archivo)
        with open(ruta_completa, "r", encoding="utf-8") as f:
            pregunta = f.read().strip()

        if not pregunta:
            print(f"Error: {id_consulta} está vacía.")
            estado[id_consulta] = {"status": "error", "reason": "Consulta vacía", "answer": None, "category": "error", "sources": []}
            guardar_estado(state_file, estado)
            continue

        # Enviar a n8n
        print(f"Enviando {id_consulta} a n8n...")
        payload = {"id": id_consulta, "question": pregunta}
        
        try:
            respuesta = call_n8n(url_webhook, payload)
            es_valido, mensaje = validar_respuesta(respuesta, id_consulta)
            
            if es_valido:
                estado[id_consulta] = respuesta
                print(f"Éxito: {id_consulta} -> {respuesta['status']}")
            else:
                print(f"Error de contrato en {id_consulta}: {mensaje}")
                estado[id_consulta] = {"status": "error", "reason": f"Contrato inválido: {mensaje}", "answer": None, "category": "error", "sources": []}
                
        except WebhookError as e:
            print(f"Fallo de conexión en {id_consulta}: {e}")
            estado[id_consulta] = {"status": "error", "reason": str(e), "answer": None, "category": "error", "sources": []}

        # Guardamos el estado después de cada consulta para no perder progreso
        guardar_estado(state_file, estado)

if __name__ == "__main__":
    main()