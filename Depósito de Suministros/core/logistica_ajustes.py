from database.conexion import obtener_conexion
import sqlite3
from core.logger import setup_logger

logger = setup_logger("logistica_ajustes")


def ajustar_stock_producto(producto_id, tipo, cantidad, motivo):
    if cantidad <= 0:
        return False, "La cantidad debe ser mayor a cero."
    if tipo not in ('ingreso', 'egreso'):
        return False, "Tipo de ajuste inválido."

    conn = obtener_conexion()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT stock_actual FROM productos WHERE id = ?;", (producto_id,))
        res = cursor.fetchone()
        if not res:
            return False, "Producto no encontrado."

        stock_actual = res[0]

        if tipo == 'egreso' and cantidad > stock_actual:
            return False, f"Stock insuficiente. Disponible: {stock_actual}"

        nuevo_stock = stock_actual + cantidad if tipo == 'ingreso' else stock_actual - cantidad

        cursor.execute("UPDATE productos SET stock_actual = ? WHERE id = ?;", (nuevo_stock, producto_id))
        cursor.execute(
            "INSERT INTO movimientos_stock (producto_id, tipo, cantidad, motivo) VALUES (?, ?, ?, ?);",
            (producto_id, tipo, cantidad, motivo)
        )
        conn.commit()
        logger.info(f"Stock ajustado: producto_id={producto_id}, tipo={tipo}, cantidad={cantidad}, nuevo_stock={nuevo_stock}")
        return True, f"Stock ajustado correctamente. Nuevo stock: {nuevo_stock}"
    except sqlite3.Error as e:
        conn.rollback()
        logger.error(f"Error al ajustar stock producto_id={producto_id}: {e}")
        return False, f"Error en la base de datos: {str(e)}"
    finally:
        conn.close()
