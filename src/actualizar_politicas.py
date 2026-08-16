"""
Reindexar las políticas del minimarket SIN recrear el agente.
Sube la nueva versión de data/politicas.md y reemplaza el contenido del
vector store existente (el agente sigue apuntando al mismo vector store).
Ejecuta desde la raíz del proyecto:  python src/actualizar_politicas.py
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import FilePurpose

load_dotenv()

POLITICAS_MD = Path(__file__).resolve().parent.parent / "data" / "politicas.md"

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

# Localizar el vector store de políticas creado por crear_agente.py.
vector_store = next(
    (vs for vs in project.agents.vector_stores.list() if vs.name == "vs-minimarket-politicas"),
    None,
)
if vector_store is None:
    raise SystemExit("No existe el vector store 'vs-minimarket-politicas'. Ejecuta primero src/crear_agente.py.")

# Quitar los archivos antiguos del vector store y de Foundry.
for vsf in project.agents.vector_store_files.list(vector_store_id=vector_store.id):
    project.agents.vector_store_files.delete(vector_store_id=vector_store.id, file_id=vsf.id)
    project.agents.files.delete(vsf.id)
    print(f"Versión anterior eliminada ({vsf.id}).")

# Subir e indexar la nueva versión en el MISMO vector store.
archivo = project.agents.files.upload_and_poll(
    file_path=str(POLITICAS_MD), purpose=FilePurpose.AGENTS,
)
project.agents.vector_store_files.create_and_poll(
    vector_store_id=vector_store.id, file_id=archivo.id,
)
print("Políticas reindexadas. El agente ya responde con la nueva versión (mismo AGENT_ID).")
