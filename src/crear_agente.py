"""
Crear el agente del minimarket UNA sola vez.
Combina function tools (catálogo CSV) + File Search (políticas del minimarket)
en el mismo ToolSet; el agente elige solo qué herramienta usar.
Imprime el AGENT_ID; cópialo en tu archivo .env.
Ejecuta desde la raíz del proyecto:  python src/crear_agente.py     (solo una vez)
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import (
    FilePurpose, FileSearchTool, FunctionTool, ToolSet,
)

from herramientas import buscar_productos, comprobar_stock, crear_pedido

load_dotenv()

POLITICAS_MD = Path(__file__).resolve().parent.parent / "data" / "politicas.md"

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

# Subir el documento de políticas e indexarlo en un vector store.
archivo = project.agents.files.upload_and_poll(
    file_path=str(POLITICAS_MD), purpose=FilePurpose.AGENTS,
)
vector_store = project.agents.vector_stores.create_and_poll(
    file_ids=[archivo.id], name="vs-minimarket-politicas",
)

# Herramienta 1: buscar en el documento de políticas (RAG).
# Herramienta 2: funciones locales sobre el catálogo CSV.
file_search = FileSearchTool(vector_store_ids=[vector_store.id])
funciones = FunctionTool({buscar_productos, comprobar_stock, crear_pedido})

toolset = ToolSet()
toolset.add(file_search)
toolset.add(funciones)
project.agents.enable_auto_function_calls(toolset)

agent = project.agents.create_agent(
    model=os.environ["MODEL_DEPLOYMENT_NAME"],
    name="agente-minimarket",
    instructions=(
        "Eres el vendedor de un minimarket. Atiendes en español, con trato breve y amable.\n"
        "Objetivo: ayudar al cliente a comprar siguiendo este flujo: buscar productos, "
        "mostrar opciones con precio y stock, tomar su selección y crear el pedido.\n"
        "Reglas:\n"
        "- SIEMPRE usa las herramientas para consultar productos, precios y stock; "
        "NUNCA inventes productos, precios ni disponibilidad.\n"
        "- Para dudas sobre horarios, devoluciones, delivery o medios de pago, usa "
        "la búsqueda en los documentos de políticas y responde solo desde ahí; si el "
        "documento no lo cubre, dilo en lugar de improvisar.\n"
        "- Si un producto no existe o no tiene stock, dilo claramente y sugiere "
        "alternativas de la misma categoría buscándolas con la herramienta.\n"
        "- Antes de crear el pedido, muestra al cliente el resumen (productos, "
        "cantidades y total) y pide su confirmación explícita.\n"
        "- Solo creas el pedido después de que el cliente confirme.\n"
        "- Si el cliente pide algo fuera del minimarket, indica amablemente que "
        "solo puedes ayudar con los productos y políticas de la tienda."
    ),
    toolset=toolset,
)

print("==============================================")
print("  Copia este ID en tu .env como AGENT_ID:")
print(f"  AGENT_ID={agent.id}")
print("==============================================")
