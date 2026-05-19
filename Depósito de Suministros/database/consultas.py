from database.conexion import obtener_conexion
import sqlite3
from core.logger import setup_logger

logger = setup_logger("consultas")


# ==========================================
#          MÓDULO DE OFICINAS
# ==========================================

def registrar_oficina(nombre, telefono, responsable):
    query_verificar = """
    SELECT id, activo, nombre, codigo_interno FROM oficinas WHERE nombre = ? OR codigo_interno = ?;
    """
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query_verificar, (nombre, telefono))
            resultado = cursor.fetchone()

            if resultado:
                id_db, activo, nom_db, tel_db = resultado
                if activo == 0:
                    query_reactivar = """
                    UPDATE oficinas
                    SET nombre = ?, codigo_interno = ?, responsable = ?, activo = 1
                    WHERE id = ?;
                    """
                    cursor.execute(query_reactivar, (nombre, telefono, responsable, id_db))
                    conn.commit()
                    logger.info(f"Oficina reactivada: id={id_db}, nombre={nombre}")
                    return True, "Oficina histórica reactivada y actualizada con éxito."
                else:
                    if str(nom_db).lower() == str(nombre).lower():
                        return False, "Error: El NOMBRE de la oficina ingresado ya se encuentra registrado."
                    return False, "Error: El TELÉFONO INTERNO ingresado ya pertenece a otra oficina."

            query_insertar = "INSERT INTO oficinas (nombre, codigo_interno, responsable) VALUES (?, ?, ?);"
            cursor.execute(query_insertar, (nombre, telefono, responsable))
            conn.commit()
            logger.info(f"Oficina registrada: id={cursor.lastrowid}, nombre={nombre}")
            return True, cursor.lastrowid

    except sqlite3.IntegrityError as e:
        err_msg = str(e).lower()
        if "oficinas.nombre" in err_msg:
            return False, "Error: El NOMBRE de la oficina ingresado ya se encuentra registrado."
        if "oficinas.codigo_interno" in err_msg:
            return False, "Error: El TELÉFONO INTERNO ingresado ya pertenece a otra oficina."
        return False, "Error de integridad: Los datos ingresados colisionan con el sistema."


def obtener_oficinas_activas():
    query = "SELECT id, nombre, codigo_interno, responsable FROM oficinas WHERE activo = 1;"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def actualizar_oficina(oficina_id, nombre, telefono, responsable):
    query = "UPDATE oficinas SET nombre = ?, codigo_interno = ?, responsable = ? WHERE id = ?;"
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (nombre, telefono, responsable, oficina_id))
            if cursor.rowcount == 0:
                return False, "Error: No se encontró una oficina con el ID especificado."
            conn.commit()
            logger.info(f"Oficina actualizada: id={oficina_id}")
            return True, "Oficina actualizada con éxito."
    except sqlite3.IntegrityError as e:
        err_msg = str(e).lower()
        if "oficinas.nombre" in err_msg:
            return False, "Error: El NOMBRE de oficina ya pertenece a otra área activa."
        if "oficinas.codigo_interno" in err_msg:
            return False, "Error: El TELÉFONO INTERNO ya está asignado a otra oficina registrada."
        return False, "Los datos ingresados generan duplicidad con registros existentes."


def eliminar_oficina_logica(oficina_id):
    query = "UPDATE oficinas SET activo = 0 WHERE id = ?;"
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (oficina_id,))
            if cursor.rowcount == 0:
                return False, "Error: No se encontró una oficina con el ID especificado."
            conn.commit()
            logger.info(f"Oficina eliminada (lógica): id={oficina_id}")
            return True, "Oficina eliminada correctamente."
    except sqlite3.Error as e:
        logger.error(f"Error al eliminar oficina {oficina_id}: {e}")
        return False, f"Error al eliminar: {str(e)}"


def buscar_oficinas_por_texto(texto):
    query = """
    SELECT id, nombre, codigo_interno
    FROM oficinas
    WHERE activo = 1 AND (CAST(id AS TEXT) LIKE ? OR nombre LIKE ? OR codigo_interno LIKE ?);
    """
    termino = f"%{texto}%"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (termino, termino, termino))
        return cursor.fetchall()


# ==========================================
#          MÓDULO DE PRODUCTOS
# ==========================================

def registrar_producto(codigo, descripcion, categoria, costo, stock_inicial, stock_minimo):
    query = """
    INSERT INTO productos (codigo_barras, descripcion, categoria, costo_interno, stock_actual, stock_minimo)
    VALUES (?, ?, ?, ?, ?, ?);
    """
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (codigo, descripcion, categoria, costo, stock_inicial, stock_minimo))
            conn.commit()
            logger.info(f"Producto registrado: id={cursor.lastrowid}, codigo={codigo}")
            return True, cursor.lastrowid
    except sqlite3.IntegrityError as e:
        err_msg = str(e).lower()
        if "codigo_barras" in err_msg:
            return False, "Error: El código de barras ingresado ya pertenece a otro producto."
        return False, f"Error de integridad: {str(e)}"


def obtener_productos_activos():
    query = """
    SELECT id, codigo_barras, descripcion, categoria, costo_interno, stock_actual, stock_minimo
    FROM productos WHERE activo = 1;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def obtener_producto_por_id(producto_id):
    query = """
    SELECT id, codigo_barras, descripcion, categoria, costo_interno, stock_actual, stock_minimo
    FROM productos WHERE id = ? AND activo = 1;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (producto_id,))
        return cursor.fetchone()


def actualizar_producto(producto_id, codigo, descripcion, categoria, costo, stock, minimo):
    query = """
    UPDATE productos
    SET codigo_barras = ?, descripcion = ?, categoria = ?, costo_interno = ?, stock_actual = ?, stock_minimo = ?
    WHERE id = ?;
    """
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (codigo, descripcion, categoria, costo, stock, minimo, producto_id))
            if cursor.rowcount == 0:
                return False, "Error: No se encontró un producto con el ID especificado."
            conn.commit()
            logger.info(f"Producto actualizado: id={producto_id}")
            return True, "Producto actualizado con éxito."
    except sqlite3.IntegrityError:
        return False, "El código de barras ingresado ya pertenece a otro artículo."


def eliminar_producto_logico(producto_id):
    query = "UPDATE productos SET activo = 0 WHERE id = ?;"
    try:
        with obtener_conexion() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (producto_id,))
            if cursor.rowcount == 0:
                return False, "Error: No se encontró un producto con el ID especificado."
            conn.commit()
            logger.info(f"Producto eliminado (lógico): id={producto_id}")
            return True, "Producto removido del catálogo."
    except sqlite3.Error as e:
        logger.error(f"Error al eliminar producto {producto_id}: {e}")
        return False, f"Error en la operación: {str(e)}"


def buscar_productos_por_texto(texto):
    query = """
    SELECT id, codigo_barras, descripcion, costo_interno, stock_actual
    FROM productos
    WHERE activo = 1 AND (descripcion LIKE ? OR CAST(codigo_barras AS TEXT) LIKE ?);
    """
    termino = f"%{texto}%"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (termino, termino))
        return cursor.fetchall()


def obtener_categorias_unicas():
    query = "SELECT DISTINCT categoria FROM productos WHERE activo = 1 AND categoria != '';"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return [fila[0] for fila in cursor.fetchall()]


def filtrar_productos_por_termino(texto):
    query = """
    SELECT id, codigo_barras, descripcion, categoria, costo_interno, stock_actual, stock_minimo
    FROM productos
    WHERE activo = 1 AND (CAST(codigo_barras AS TEXT) LIKE ? OR descripcion LIKE ? OR categoria LIKE ?);
    """
    termino = f"%{texto}%"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (termino, termino, termino))
        return cursor.fetchall()


# ==========================================
#     MÓDULO DE PEDIDOS Y TRANSACCIONES
# ==========================================

def obtener_historial_pedidos():
    query = """
    SELECT
        p.id,
        o.nombre,
        p.fecha_pedido,
        p.encargado_despacho,
        (SELECT COUNT(*) FROM detalle_pedidos dp WHERE dp.pedido_id = p.id) as total_items
    FROM pedidos p
    JOIN oficinas o ON p.oficina_id = o.id
    ORDER BY p.fecha_pedido DESC;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def obtener_detalles_pedido_especifico(pedido_id):
    query = """
    SELECT prod.codigo_barras, prod.descripcion, dp.cantidad, dp.costo_historico
    FROM detalle_pedidos dp
    JOIN productos prod ON dp.producto_id = prod.id
    WHERE dp.pedido_id = ?;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (pedido_id,))
        return cursor.fetchall()


def obtener_consumo_productos_por_mes():
    query = """
    SELECT
        strftime('%Y-%m', p.fecha_pedido) as mes,
        prod.descripcion,
        SUM(dp.cantidad) as cantidad_total
    FROM detalle_pedidos dp
    JOIN pedidos p ON dp.pedido_id = p.id
    JOIN productos prod ON dp.producto_id = prod.id
    GROUP BY mes, prod.descripcion
    ORDER BY mes DESC, cantidad_total DESC;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def obtener_gasto_oficinas_por_mes():
    query = """
    SELECT
        strftime('%Y-%m', p.fecha_pedido) as mes,
        o.nombre,
        SUM(dp.cantidad * dp.costo_historico) as total_gasto
    FROM detalle_pedidos dp
    JOIN pedidos p ON dp.pedido_id = p.id
    JOIN oficinas o ON p.oficina_id = o.id
    GROUP BY mes, o.nombre
    ORDER BY mes DESC, total_gasto DESC;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()


def filtrar_historial_por_termino(texto):
    query = """
    SELECT DISTINCT
        p.id,
        o.nombre,
        p.fecha_pedido,
        p.encargado_despacho,
        (SELECT COUNT(*) FROM detalle_pedidos dp2 WHERE dp2.pedido_id = p.id) as total_items
    FROM pedidos p
    JOIN oficinas o ON p.oficina_id = o.id
    LEFT JOIN detalle_pedidos dp ON p.id = dp.pedido_id
    LEFT JOIN productos prod ON dp.producto_id = prod.id
    WHERE CAST(o.id AS TEXT) LIKE ?
       OR o.nombre LIKE ?
       OR p.encargado_despacho LIKE ?
       OR prod.descripcion LIKE ?
    ORDER BY p.fecha_pedido DESC;
    """
    termino = f"%{texto}%"
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (termino, termino, termino, termino))
        return cursor.fetchall()


def filtrar_historial_por_rango_fechas(fecha_desde, fecha_hasta):
    query = """
    SELECT
        p.id,
        o.nombre,
        p.fecha_pedido,
        p.encargado_despacho,
        (SELECT COUNT(*) FROM detalle_pedidos dp WHERE dp.pedido_id = p.id) as total_items
    FROM pedidos p
    JOIN oficinas o ON p.oficina_id = o.id
    WHERE date(p.fecha_pedido) BETWEEN date(?) AND date(?)
    ORDER BY p.fecha_pedido DESC;
    """
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (fecha_desde, fecha_hasta))
        return cursor.fetchall()


def filtrar_historial_combinado(texto, fecha_desde, fecha_hasta):
    query = """
    SELECT DISTINCT
        p.id,
        o.nombre,
        p.fecha_pedido,
        p.encargado_despacho,
        (SELECT COUNT(*) FROM detalle_pedidos dp2 WHERE dp2.pedido_id = p.id) as total_items
    FROM pedidos p
    JOIN oficinas o ON p.oficina_id = o.id
    LEFT JOIN detalle_pedidos dp ON p.id = dp.pedido_id
    LEFT JOIN productos prod ON dp.producto_id = prod.id
    WHERE date(p.fecha_pedido) BETWEEN date(?) AND date(?)
      AND (CAST(o.id AS TEXT) LIKE ?
           OR o.nombre LIKE ?
           OR p.encargado_despacho LIKE ?
           OR prod.descripcion LIKE ?)
    ORDER BY p.fecha_pedido DESC;
    """
    termino = f"%{texto}%"
    params = (fecha_desde, fecha_hasta, termino, termino, termino, termino)
    with obtener_conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()
