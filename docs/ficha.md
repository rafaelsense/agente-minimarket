# Ficha del agente

- **Nombre:** Agente de ventas · Minimarket
- **Usuario objetivo:** clientes de un minimarket que quieren consultar el catálogo y comprar desde una conversación; dueños que actualizan el catálogo editando un CSV.
- **Entradas:** mensajes en lenguaje natural (búsquedas, cantidades, confirmaciones) y el catálogo `data/productos.csv`.
- **Salidas:** listas de productos con precio y stock, resumen de pedido con total, confirmación de pedido creado (persistido en `data/pedidos.csv`) y mensajes de error claros. Interfaz: chat en terminal (`agente.py`) y web (`api.py` + `web/index.html`).
- **Herramientas:** 3 function tools locales — `buscar_productos`, `comprobar_stock`, `crear_pedido` — registradas con `FunctionTool`/`ToolSet` y auto-llamadas habilitadas (el CSV se relee en cada llamada, actualización en caliente); más **File Search (RAG)** sobre `data/politicas.md` indexado en un vector store de Foundry para horarios, devoluciones, delivery y medios de pago. El agente elige solo qué herramienta usar.
- **Flujo:** buscar → filtrar → comprobar stock → mostrar opciones → tomar selección → confirmación humana → crear pedido.
- **Riesgos y controles:** el agente nunca inventa productos/precios/stock (instrucción + consulta obligatoria a herramientas); no crea pedidos sin confirmación explícita del cliente; rechaza cantidades inválidas y stock insuficiente; credenciales solo en `.env` (ignorado por git); recursos de Foundry eliminables con `src/eliminar_recursos.py`.
- **Límites:** el pedido no descuenta stock; sin pagos ni autenticación de usuarios; catálogo limitado al CSV.
- **Siguientes pasos:** descontar stock al confirmar, interfaz web simple (FastAPI), observabilidad con trazas, y despliegue protegido.
