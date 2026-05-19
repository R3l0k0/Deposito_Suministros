from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedWidget
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, QSize
from configuracion import WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT, ICON_SIZE_LARGE
from core.asset_utils import icon_path
from ui.panel_pedidos import PanelPedidos
from ui.panel_oficinas import PanelOficinas
from ui.panel_inventario import PanelInventario
from ui.panel_historial import PanelHistorial


class VentanaPrincipal(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Depósito de Suministros - Control de Stock y Pedidos")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.inicializar_interfaz()

    def inicializar_interfaz(self):
        widget_central = QWidget(self)
        self.setCentralWidget(widget_central)

        layout_principal = QVBoxLayout(widget_central)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        widget_menu = QWidget()
        widget_menu.setFixedHeight(60)
        widget_menu.setStyleSheet("background-color: #1E293B; border-bottom: 2px solid #0F172A;")

        layout_menu = QHBoxLayout(widget_menu)
        layout_menu.setContentsMargins(15, 0, 15, 0)
        layout_menu.setSpacing(10)

        self.btn_pedidos = QPushButton(" NUEVO PEDIDO")
        self.btn_oficinas = QPushButton(" OFICINAS")
        self.btn_inventario = QPushButton(" PRODUCTOS")
        self.btn_historial = QPushButton(" HISTORIAL")

        self.btn_pedidos.setIcon(QIcon(icon_path("pedido.png")))
        self.btn_oficinas.setIcon(QIcon(icon_path("oficina.png")))
        self.btn_inventario.setIcon(QIcon(icon_path("producto.png")))
        self.btn_historial.setIcon(QIcon(icon_path("historial.png")))

        tamanio_icono = QSize(ICON_SIZE_LARGE, ICON_SIZE_LARGE)

        estilo_botones_superior = """
            QPushButton {
                color: #E2E8F0;
                background-color: transparent;
                border: none;
                padding: 10px 15px;
                font-size: 13px;
                font-weight: bold;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #334155;
                border-radius: 4px;
            }
            QPushButton:pressed {
                background-color: #0F172A;
            }
        """

        for boton in [self.btn_pedidos, self.btn_oficinas, self.btn_inventario, self.btn_historial]:
            boton.setIconSize(tamanio_icono)
            boton.setStyleSheet(estilo_botones_superior)
            layout_menu.addWidget(boton)

        layout_menu.addStretch()
        layout_principal.addWidget(widget_menu)

        self.contenedor_pantallas = QStackedWidget()
        layout_principal.addWidget(self.contenedor_pantallas)

        self.inicializar_paneles()

        self.btn_pedidos.clicked.connect(lambda: self.cambiar_pantalla_dinamica(0))
        self.btn_oficinas.clicked.connect(lambda: self.cambiar_pantalla_dinamica(1))
        self.btn_inventario.clicked.connect(lambda: self.cambiar_pantalla_dinamica(2))
        self.btn_historial.clicked.connect(lambda: self.cambiar_pantalla_dinamica(3))

    def inicializar_paneles(self):
        self.pantalla_pedidos = PanelPedidos()
        self.contenedor_pantallas.addWidget(self.pantalla_pedidos)

        self.pantalla_oficinas = PanelOficinas()
        self.contenedor_pantallas.addWidget(self.pantalla_oficinas)

        self.pantalla_inventario = PanelInventario()
        self.contenedor_pantallas.addWidget(self.pantalla_inventario)

        self.pantalla_historial = PanelHistorial()
        self.contenedor_pantallas.addWidget(self.pantalla_historial)

    def cambiar_pantalla_dinamica(self, indice):
        self.contenedor_pantallas.setCurrentIndex(indice)
        if indice == 0:
            self.pantalla_pedidos._cargar_datos_completos()
        elif indice == 1:
            self.pantalla_oficinas.cargar_datos_tabla()
        elif indice == 2:
            self.pantalla_inventario.cargar_datos_productos()
            self.pantalla_inventario.recargar_categorias_desplegables()
        elif indice == 3:
            self.pantalla_historial.cargar_pedidos_principales()
