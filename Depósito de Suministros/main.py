import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt
from ui.ventana_principal import VentanaPrincipal
from database.conexion import inicializar_base_datos
from core.asset_utils import stylesheet_path
from core.logger import setup_logger

logger = setup_logger("main")


def cargar_hoja_estilos_qss(app):
    ruta_qss = stylesheet_path("estilos.qss")
    if os.path.exists(ruta_qss):
        try:
            with open(ruta_qss, "r", encoding="utf-8") as f:
                app.setStyleSheet(f.read())
            logger.info("Hoja de estilos QSS cargada correctamente.")
        except Exception as e:
            logger.error(f"No se pudo leer el archivo QSS: {e}")
    else:
        logger.warning(f"Archivo QSS no encontrado: {ruta_qss}")


def configurar_palette_base(app):
    paleta = QPalette()
    blanco_puro = QColor("#FFFFFF")
    gris_fondo = QColor("#F8FAFC")
    texto_oscuro = QColor("#0F172A")
    texto_mutado = QColor("#64748B")

    paleta.setColor(QPalette.ColorRole.Window, blanco_puro)
    paleta.setColor(QPalette.ColorRole.WindowText, texto_oscuro)
    paleta.setColor(QPalette.ColorRole.Base, blanco_puro)
    paleta.setColor(QPalette.ColorRole.AlternateBase, gris_fondo)
    paleta.setColor(QPalette.ColorRole.Text, texto_oscuro)
    paleta.setColor(QPalette.ColorRole.Button, gris_fondo)
    paleta.setColor(QPalette.ColorRole.ButtonText, texto_oscuro)
    paleta.setColor(QPalette.ColorRole.ToolTipBase, blanco_puro)
    paleta.setColor(QPalette.ColorRole.ToolTipText, texto_oscuro)

    paleta.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, texto_mutado)
    paleta.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, texto_mutado)
    app.setPalette(paleta)


def iniciar_aplicacion():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    configurar_palette_base(app)
    cargar_hoja_estilos_qss(app)
    inicializar_base_datos()
    ventana = VentanaPrincipal()
    ventana.show()
    logger.info("Aplicación iniciada correctamente.")
    sys.exit(app.exec())


if __name__ == "__main__":
    iniciar_aplicacion()
