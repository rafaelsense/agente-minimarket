"""
Chat del minimarket en la terminal.
Reutiliza el agente por su AGENT_ID y mantiene un solo hilo (memoria),
para que el flujo buscar → elegir → confirmar → pedir conserve contexto.
Ejecuta desde la raíz del proyecto:  python src/agente.py     (escribe 'salir' para terminar)
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import FunctionTool, ListSortOrder, ToolSet

# Permite ejecutar tanto desde la raíz como desde src/.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import buscar_productos, comprobar_stock, crear_pedido

load_dotenv()

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

# Recuperar el agente publicado (no lo creamos de nuevo).
agent = project.agents.get_agent(os.environ["AGENT_ID"])

# Las funciones se ejecutan en ESTE cliente: hay que registrarlas para que
# las llamadas de herramienta del agente se resuelvan localmente durante el run.
toolset = ToolSet()
toolset.add(FunctionTool({buscar_productos, comprobar_stock, crear_pedido}))
project.agents.enable_auto_function_calls(toolset)

# Un solo hilo para toda la conversación = el agente recuerda la selección.
thread = project.agents.threads.create()

print("Minimarket Online abierto. Escribe 'salir' para terminar.\n")

while True:
    texto = input("Tú: ")
    if texto.lower() in ("salir", "exit", "quit"):
        break
    if not texto.strip():
        continue

    project.agents.messages.create(thread_id=thread.id, role="user", content=texto)
    run = project.agents.runs.create_and_process(thread_id=thread.id, agent_id=agent.id)

    if run.status == "failed":
        print(f"[error] La ejecución falló: {run.last_error}\n")
        continue

    # Tomar el último mensaje del asistente.
    for m in project.agents.messages.list(thread_id=thread.id, order=ListSortOrder.DESCENDING):
        if m.role == "assistant" and m.text_messages:
            print(f"Agente: {m.text_messages[-1].text.value}\n")
            break
