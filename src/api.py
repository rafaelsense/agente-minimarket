"""
Envolver el agente del minimarket en una API web con FastAPI.
Levanta desde la raíz del proyecto:  uvicorn src.api:app --reload --port 8000
Interfaz web: http://localhost:8000        (la API sirve web/index.html)
Documentación: http://localhost:8000/docs
"""
import os
import sys
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import FunctionTool, ListSortOrder, ToolSet

# Permite importar herramientas tanto desde la raíz como desde src/.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from herramientas import buscar_productos, comprobar_stock, crear_pedido

load_dotenv()

project = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
agent = project.agents.get_agent(os.environ["AGENT_ID"])

# Las function tools se ejecutan en ESTE proceso: hay que registrarlas para
# que las llamadas de herramienta del agente se resuelvan durante el run.
toolset = ToolSet()
toolset.add(FunctionTool({buscar_productos, comprobar_stock, crear_pedido}))
project.agents.enable_auto_function_calls(toolset)

app = FastAPI(title="API Minimarket", version="1.0")

# Permite que la página web local hable con esta API (ver web/index.html).
# En producción, restringe allow_origins a tu dominio.
app.add_middleware(
    CORSMiddleware, allow_origins=["*"],
    allow_methods=["*"], allow_headers=["*"],
)


class Entrada(BaseModel):
    mensaje: str
    thread_id: Optional[str] = None


INDEX_HTML = Path(__file__).resolve().parent.parent / "web" / "index.html"


@app.get("/", include_in_schema=False)
def inicio():
    """Sirve la interfaz web del chat."""
    return FileResponse(INDEX_HTML)


@app.post("/chat")
def chat(body: Entrada):
    if not body.mensaje.strip():
        raise HTTPException(status_code=400, detail="El mensaje no puede estar vacío.")

    # Reusar el hilo si viene; si no, crear uno nuevo (memoria por conversación).
    thread_id = body.thread_id or project.agents.threads.create().id

    project.agents.messages.create(thread_id=thread_id, role="user", content=body.mensaje)
    run = project.agents.runs.create_and_process(thread_id=thread_id, agent_id=agent.id)

    if run.status == "failed":
        raise HTTPException(status_code=502, detail=f"El agente falló: {run.last_error}")

    for m in project.agents.messages.list(thread_id=thread_id, order=ListSortOrder.DESCENDING):
        if m.role == "assistant" and m.text_messages:
            return {"respuesta": m.text_messages[-1].text.value, "thread_id": thread_id}

    raise HTTPException(status_code=502, detail="El agente no devolvió respuesta.")
