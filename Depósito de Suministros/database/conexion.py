import sqlite3
from configuracion import DATABASE_PATH, SQLITE_TIMEOUT
from core.logger import setup_logger

logger = setup_logger("db")


def obtener_conexion():
    conexion = sqlite3.connect(DATABASE_PATH, timeout=SQLITE_TIMEOUT)
    conexion.execute("PRAGMA foreign_keys = ON;")
    conexion.execute("PRAGMA journal_mode = WAL;")
    return conexion


def ejecutar_migraciones(conexion):
    cursor = conexion.cursor()
    try:
        cursor.execute("PRAGMA table_info(productos);")
        columnas = {fila[1] for fila in cursor.fetchall()}

        if "activo" not in columnas:
            logger.info("Migración: agregando columna 'activo' a productos...")
            cursor.execute("ALTER TABLE productos ADD COLUMN activo INTEGER DEFAULT 1;")
            cursor.execute("UPDATE productos SET activo = 0 WHERE costo_interno = -1.0;")
            conexion.commit()
            logger.info("Migración de 'activo' completada.")
    except sqlite3.Error as e:
        logger.error(f"Error en migración: {e}")
        conexion.rollback()
        raise


def inicializar_base_datos():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS oficinas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE,
        codigo_interno TEXT NOT NULL UNIQUE,
        responsable TEXT,
        activo INTEGER DEFAULT 1
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_barras TEXT NOT NULL UNIQUE,
        descripcion TEXT NOT NULL,
        categoria TEXT NOT NULL,
        costo_interno REAL NOT NULL DEFAULT 0.0,
        stock_actual INTEGER NOT NULL DEFAULT 0,
        stock_minimo INTEGER NOT NULL DEFAULT 0,
        activo INTEGER DEFAULT 1
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        oficina_id INTEGER NOT NULL,
        fecha_pedido DATETIME DEFAULT CURRENT_TIMESTAMP,
        encargado_despacho TEXT,
        FOREIGN KEY (oficina_id) REFERENCES oficinas (id) ON DELETE RESTRICT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS detalle_pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER NOT NULL,
        producto_id INTEGER NOT NULL,
        cantidad INTEGER NOT NULL,
        costo_historico REAL NOT NULL,
        FOREIGN KEY (pedido_id) REFERENCES pedidos (id) ON DELETE CASCADE,
        FOREIGN KEY (producto_id) REFERENCES productos (id) ON DELETE RESTRICT
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movimientos_stock (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_id INTEGER NOT NULL,
        tipo TEXT NOT NULL CHECK(tipo IN ('ingreso', 'egreso')),
        cantidad INTEGER NOT NULL,
        motivo TEXT NOT NULL DEFAULT '',
        fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (producto_id) REFERENCES productos (id) ON DELETE RESTRICT
    );
    """)

    conexion.commit()
    ejecutar_migraciones(conexion)
    conexion.close()
    logger.info("Base de datos inicializada correctamente.")
