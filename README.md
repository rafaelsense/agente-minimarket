# Agente de ventas · Minimarket

Agente con herramientas conectado a **Microsoft Foundry** (Azure AI Projects, SDK 1.x / Agents classic) que vende productos de un minimarket siguiendo el flujo: **buscar → filtrar → comprobar stock → mostrar opciones → tomar selección → confirmar → crear pedido**. Además responde dudas de horarios, devoluciones, delivery y medios de pago buscando en el documento de políticas (`data/politicas.md`) con **File Search (RAG)**.

Los productos viven en `data/productos.csv`. El agente **relee el CSV en cada consulta**, así que si editas el archivo (precios, stock, productos nuevos) el agente ve los cambios sin reiniciar nada. Las políticas, en cambio, se indexan en un vector store al crear el agente: si editas `data/politicas.md`, reindexa con `python src/actualizar_politicas.py` (sin recrear el agente).

## Demo del Agente
![Demo Agente de ventas minimarket](docs/demo-agente-venta.gif)


## Arquitectura

![Demo Agente de ventas minimarket](docs/arquitectura.png)
```
Usuario (terminal)
      │
      ▼
src/agente.py  ── hilo con memoria ──►  Agente en Foundry (modelo + instrucciones)
      │                                        │ decide qué herramienta usar
      │                     ┌──────────────────┴───────────────────┐
      ▼                     ▼                                      ▼
FunctionTool (local)   buscar_productos / comprobar_stock   FileSearchTool (RAG)
      │                / crear_pedido                        vector store en Foundry
      ▼                     ▼                                      ▼
data/productos.csv (lectura)   data/pedidos.csv (escritura)   data/politicas.md (indexado)
```

Ver también `docs/arquitectura.png`, una vista por capas estilo ArchiMate (negocio / aplicación / tecnología y datos) acorde al material del curso. La fuente editable es `docs/arquitectura.drawio`: se abre en https://app.diagrams.net/ (Archivo → Abrir) y desde ahí se exporta a PNG/SVG (Archivo → Exportar como).

## Requisitos

- Python 3.10+ y Azure CLI (`az login` hecho con una cuenta con acceso al proyecto).
- Un proyecto en Microsoft Foundry con un modelo desplegado (ej. gpt-4o-mini).

## Instalación (entorno limpio)

```bash
python -m venv venv
source venv/Scripts/activate        # Git Bash en Windows
python -m pip install -r requirements.txt
cp .env.example .env                # completa PROJECT_ENDPOINT y MODEL_DEPLOYMENT_NAME
az login
```

## Uso

```bash
python src/crear_agente.py      # crea el agente (o lo actualiza si ya existe) y muestra el AGENT_ID
python src/agente.py            # chat en terminal ('salir' para terminar)
```

### Interfaz web (opcional)

```bash
uvicorn src.api:app --reload --port 8000
```

Luego abre **http://localhost:8000** en el navegador: la propia API sirve `web/index.html`. La documentación interactiva queda en `/docs`. El navegador conserva el `thread_id`, así que la conversación mantiene contexto entre mensajes.

Ejemplo de conversación:

```
Tú: ¿qué bebidas tienes?
Agente: (usa buscar_productos) ... lista con precios y stock
Tú: ¿hay stock del maní salado?
Agente: (usa comprobar_stock) ... stock: 0, te sugiere alternativas de snacks
Tú: dame 2 Coca Cola y 1 pan de molde
Agente: muestra el resumen con total y pide confirmación
Tú: sí, confirma
Agente: (usa crear_pedido) Pedido 20260815... creado. Total: S/ 15.50
Tú: ¿puedo devolver la leche si viene mala?
Agente: (usa File Search en políticas) ... perecederos solo con defecto de calidad: reposición o reembolso
```

Los pedidos quedan guardados en `data/pedidos.csv`.

## Actualizar el catálogo y las políticas

- **Catálogo:** edita `data/productos.csv` (columnas: `id,nombre,categoria,precio,stock`) y guarda. La siguiente consulta del agente ya refleja el cambio; no hay que reiniciar el chat ni recrear el agente.
- **Políticas:** edita `data/politicas.md` y reindexa con `python src/actualizar_politicas.py`. Reemplaza el contenido del vector store sin recrear el agente (conserva el mismo `AGENT_ID`).

## Límites conocidos

- El pedido **no descuenta stock** del CSV (los datos son de prueba editables).
- Validación simple de cantidades (enteros positivos); no hay pagos ni usuarios.
- Solo español y solo el catálogo del CSV y el documento de políticas; fuera de eso el agente declara su límite.

## Costos y limpieza

Los agentes e hilos no consumen tokens si no se ejecutan, pero el deployment del modelo puede generar costo. Al terminar:

```bash
python src/eliminar_recursos.py   # borra agente + vector store + archivo subido (pide confirmación)
```

y si ya no usas el proyecto, elimina el deployment del modelo y el proyecto desde el portal de Foundry.

## Estructura

```
src/crear_agente.py      crea el agente (idempotente: actualiza si ya existe) e imprime AGENT_ID
src/agente.py            chat en terminal con memoria (un solo hilo)
src/herramientas.py      function tools: buscar / stock / pedido (releen el CSV)
src/eliminar_recursos.py borra agente, vector store y archivo en Foundry
src/actualizar_politicas.py reindexa politicas.md sin recrear el agente
src/api.py               API web FastAPI: POST /chat (mensaje + thread_id)
web/index.html           interfaz web del chat (abre con la API activa)
data/productos.csv       catálogo de prueba (publicable)
data/politicas.md        políticas del minimarket indexadas con File Search
docs/                    arquitectura, matriz de pruebas y ficha
```
