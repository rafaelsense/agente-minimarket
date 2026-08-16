"""
Eliminar los recursos del agente en Microsoft Foundry para evitar gastos.
Borra el agente (AGENT_ID del .env), el vector store de políticas y el archivo subido.
Ejecuta desde la raíz del proyecto:  python src/eliminar_recursos.py
"""
import os
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

load_dotenv()

agent_id = os.environ.get("AGENT_ID", "").strip()
if not agent_id:
    raise SystemExit("No hay AGENT_ID en el .env. Nada que eliminar.")

confirm = input(
    f"Se eliminará el agente '{agent_id}', el vector store de políticas y el "
    "archivo subido a Foundry. ¿Confirmas? (s/n): "
)
if confirm.lower() not in ("s", "si", "sí", "y", "yes"):
    raise SystemExit("Operación cancelada.")

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

project.agents.delete_agent(agent_id)
print(f"Agente {agent_id} eliminado.")

# Vector store del documento de políticas.
for vs in project.agents.vector_stores.list():
    if vs.name == "vs-minimarket-politicas":
        project.agents.vector_stores.delete(vs.id)
        print(f"Vector store {vs.id} ({vs.name}) eliminado.")

# Archivo de políticas subido al crear el agente.
for f in project.agents.files.list():
    if f.filename == "politicas.md":
        project.agents.files.delete(f.id)
        print(f"Archivo {f.id} ({f.filename}) eliminado.")

print("Recuerda: si ya no usas el proyecto, elimina también el deployment del modelo")
print("y el proyecto desde el portal de Foundry para no generar más costos.")
