from database.conexion import obtener_conexion
from database.consultas import obtener_historial_pedidos
import sqlite3
from core.logger import setup_logger

logger = setup_logger("logistica_pedido")


def verificar_y_descontar_stock(cursor, producto_id, cantidad_solicitada):
    cursor.execute("SELECT stock_actual, descripcion FROM productos WHERE id = ?;", (producto_id,))
    res = cursor.fetchone()
    if not res:
        raise ValueError("Producto no encontrado.")

    stock_actual, descripcion = res
    if cantidad_solicitada > stock_actual:
        raise ValueError(f"Stock insuficiente para '{descripcion}'. Disponibles: {stock_actual}")

    cursor.execute(
        "UPDATE productos SET stock_actual = stock_actual - ? WHERE id = ?;",
        (cantidad_solicitada, producto_id)
    )


def registrar_pedido_completo(oficina_id, encargado, carrito):
    if not carrito:
        return False, "El carrito de pedidos está vacío."

    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION;")

        cursor.execute(
            "INSERT INTO pedidos (oficina_id, encargado_despacho) VALUES (?, ?);",
            (oficina_id, encargado)
        )
        pedido_id = cursor.lastrowid

        for item in carrito:
            prod_id = item['id']
            cant = item['cantidad']
            costo = item['costo']

            verificar_y_descontar_stock(cursor, prod_id, cant)

            cursor.execute(
                """INSERT INTO detalle_pedidos (pedido_id, producto_id, cantidad, costo_historico)
                   VALUES (?, ?, ?, ?);""",
                (pedido_id, prod_id, cant, costo)
            )

        conn.commit()
        logger.info(f"Pedido registrado exitosamente: id={pedido_id}, oficina_id={oficina_id}, items={len(carrito)}")
        return True, "Pedido procesado y stock actualizado correctamente."
    except (sqlite3.Error, ValueError) as e:
        conn.rollback()
        logger.error(f"Error al registrar pedido para oficina_id={oficina_id}: {e}")
        return False, str(e)
    finally:
        conn.close()
