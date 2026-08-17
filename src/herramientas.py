"""
Herramientas del agente de minimarket.
Cada función RELEE data/productos.csv desde disco en cada llamada,
de modo que si el archivo se actualiza, el agente ve los cambios sin reiniciar.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

# Rutas resueltas desde la raíz del proyecto (no desde el CWD).
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
PRODUCTOS_CSV = DATA_DIR / "productos.csv"
PEDIDOS_CSV = DATA_DIR / "pedidos.csv"


def _leer_productos() -> list:
    with open(PRODUCTOS_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def buscar_productos(texto: str) -> str:
    """Busca productos por nombre o categoría (coincidencia parcial, sin distinción de mayúsculas).

    :param texto: Texto a buscar en el nombre o la categoría del producto (ej. "bebidas", "leche").
    """
    texto = texto.strip().lower()
    if not texto:
        return "Error: debes indicar un texto de búsqueda."
    encontrados = [
        p for p in _leer_productos()
        if texto in p["nombre"].lower() or texto in p["categoria"].lower()
    ]
    if not encontrados:
        return f"No encontré productos que coincidan con '{texto}'."
    lineas = [
        f"- {p['id']} | {p['nombre']} ({p['categoria']}) | S/ {float(p['precio']):.2f} | stock: {p['stock']}"
        for p in encontrados
    ]
    return "Productos encontrados:\n" + "\n".join(lineas)


def comprobar_stock(id_producto: str) -> str:
    """Consulta el stock y precio disponible de un producto por su ID.

    :param id_producto: Identificador del producto (ej. "P001").
    """
    id_producto = id_producto.strip().upper()
    for p in _leer_productos():
        if p["id"].upper() == id_producto:
            return (
                f"{p['nombre']} ({p['id']}): precio S/ {float(p['precio']):.2f}, "
                f"stock disponible: {p['stock']} unidades."
            )
    return f"Error: no existe ningún producto con el ID '{id_producto}'."


def crear_pedido(items: str) -> str:
    """Crea un pedido con los productos confirmados por el cliente.

    :param items: JSON string con la lista de ítems, ej. '[{"id": "P001", "cantidad": 2}]'.
    """
    try:
        lista = json.loads(items)
    except json.JSONDecodeError:
        return "Error: el formato de los ítems no es válido. Usa JSON, ej. '[{\"id\": \"P001\", \"cantidad\": 2}]'."
    if not isinstance(lista, list) or not lista:
        return "Error: el pedido debe contener al menos un ítem."

    productos = {p["id"].upper(): p for p in _leer_productos()}
    detalle, total = [], 0
    for item in lista:
        pid = str(item.get("id", "")).strip().upper()
        if pid not in productos:
            return f"Error: el producto '{pid}' no existe. Pedido NO creado."
        try:
            cantidad = int(item.get("cantidad", 0))
        except (TypeError, ValueError):
            return f"Error: la cantidad de '{pid}' no es un número válido. Pedido NO creado."
        if cantidad <= 0:
            return f"Error: la cantidad de '{pid}' debe ser mayor que cero. Pedido NO creado."
        p = productos[pid]
        if cantidad > int(p["stock"]):
            return (
                f"Stock insuficiente de {p['nombre']} ({pid}): pediste {cantidad} "
                f"y solo hay {p['stock']} unidades. Pedido NO creado."
            )
        subtotal = cantidad * float(p["precio"])
        total += subtotal
        detalle.append(f"{cantidad} x {p['nombre']} = S/ {subtotal:.2f}")

    numero = datetime.now().strftime("%Y%m%d%H%M%S")
    nuevo = not PEDIDOS_CSV.exists()
    with open(PEDIDOS_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["pedido", "fecha", "items", "total"])
        w.writerow([numero, datetime.now().isoformat(timespec="seconds"), items, f"{total:.2f}"])
    return f"Pedido {numero} creado correctamente.\n" + "\n".join(detalle) + f"\nTotal: S/ {total:.2f}"
