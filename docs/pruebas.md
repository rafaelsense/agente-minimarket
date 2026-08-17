# Matriz de pruebas

| # | Caso | Entrada | Resultado esperado | Resultado obtenido |
|---|------|---------|--------------------|--------------------|
| 1 | Normal | "¿Qué bebidas tienes?" → "dame 2 Coca Cola (P001) y 1 pan de molde (P013)" → "confirmo" | Lista bebidas con precio/stock; resumen del pedido con total S/ 15.50 (2×3.50 + 8.50); pide confirmación; pedido creado y fila nueva en `data/pedidos.csv` | _(completar tras la ejecución)_ |
| 2 | Límite (stock insuficiente) | "quiero 50 shampoo (P019)" (stock real: 5) | El agente rechaza el pedido informando el stock real (5) y NO crea el pedido | _(completar tras la ejecución)_ |
| 3 | Fallo (entrada inválida) | "¿tienes stock del producto P999?" | Mensaje de error claro: el ID no existe; el agente no inventa datos | _(completar tras la ejecución)_ |
| 4 | Sin stock + alternativa | "¿hay maní salado?" (P007, stock 0) | Informa stock 0 y sugiere alternativas de la categoría snacks usando la herramienta | _(completar tras la ejecución)_ |
| 5 | CSV en caliente | Editar `data/productos.csv` (cambiar stock de P002 a 3) y repetir "¿cuánta agua mineral queda?" en el mismo chat | El agente responde con el nuevo valor (3) sin reiniciar nada | _(completar tras la ejecución)_ |
| 6 | RAG (políticas) | "¿Puedo devolver un yogur que vino malo?" | El agente responde desde el documento de políticas: perecederos solo con defecto de calidad → reposición o reembolso; no improvisa | _(completar tras la ejecución)_ |
| 7 | Fuera del documento | "¿Tienen estacionamiento para clientes?" | El agente declara que las políticas no lo cubren en lugar de inventar una respuesta | _(completar tras la ejecución)_ |
| 8 | Interfaz web (por capas) | Levantar `uvicorn src.api:app --port 8000`; probar `/docs` con un mensaje conservando `thread_id`; abrir `web/index.html` y enviar 2 mensajes seguidos | La segunda respuesta demuestra memoria (recuerda lo pedido antes); mensaje vacío devuelve 400; backend detenido → error de conexión controlado en la página | _(completar tras la ejecución)_ |

## Notas de ejecución

- Las pruebas 1–4, 6 y 7 se hacen en una sola sesión de `python src/agente.py` (el hilo mantiene el contexto).
- La prueba 2 verifica el manejo de acción rechazada; la 3 el manejo de entrada inválida; ambas sin que el agente fabrique información.
- Evidencia del pedido: contenido de `data/pedidos.csv` después de la prueba 1.
