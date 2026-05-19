from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView, QMessageBox, QLineEdit, QDateEdit, QFileDialog
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QIcon
from database.consultas import obtener_historial_pedidos, obtener_detalles_pedido_especifico, filtrar_historial_por_termino, filtrar_historial_por_rango_fechas, filtrar_historial_combinado
from core.exportador_excel import exportar_reporte_auditoria_completo
from core.asset_utils import icon_path

class PanelHistorial(QWidget):
    def __init__(self):
        super().__init__()
        self.inicializar_ui()
        self.cargar_pedidos_principales()

    def inicializar_ui(self):
        layout_global = QVBoxLayout(self)
        layout_global.setContentsMargins(20, 20, 20, 20)
        layout_global.setSpacing(15)

        layout_header = QHBoxLayout()
        label_titulo = QLabel("HISTORIAL DE PEDIDOS Y AUDITORÍAS")
        label_titulo.setStyleSheet("font-size: 18px; font-weight: bold; color: #1E293B;")
        layout_header.addWidget(label_titulo)

        layout_header.addStretch()

        self.btn_reporte_excel = QPushButton(" EXPORTAR REPORTE DE CONSUMOS")
        self.btn_reporte_excel.setObjectName("btn_reporte_excel")
        self.btn_reporte_excel.setIcon(QIcon(icon_path("exportar.png")))
        self.btn_reporte_excel.setIconSize(QSize(18, 18))
        self.btn_reporte_excel.setStyleSheet("""
            QPushButton { background-color: #16A34A; color: white; padding: 8px 15px; font-weight: bold; border: none; border-radius: 4px; }
            QPushButton:hover { background-color: #15803D; }
        """)
        self.btn_reporte_excel.clicked.connect(self.ejecutar_exportacion_reporte)

        layout_header.addWidget(self.btn_reporte_excel)
        layout_global.addLayout(layout_header)

        layout_filtros = QHBoxLayout()
        layout_filtros.setSpacing(15)

        self.input_buscador = QLineEdit()
        self.input_buscador.setPlaceholderText("Filtrar por ID Oficina, Oficina, Productos o Notas...")

        self.input_buscador.textChanged.connect(self.ejecutar_filtro_combinado)
        layout_filtros.addWidget(self.input_buscador, stretch=2)

        layout_filtros.addWidget(QLabel("Desde:"))
        self.fecha_desde = QDateEdit()
        self.fecha_desde.setCalendarPopup(True)
        self.fecha_desde.setDate(QDate.currentDate().addDays(-7))
        self.fecha_desde.dateChanged.connect(self.ejecutar_filtro_combinado)

        layout_filtros.addWidget(self.fecha_desde)

        layout_filtros.addWidget(QLabel("Hasta:"))
        self.fecha_hasta = QDateEdit()
        self.fecha_hasta.setCalendarPopup(True)
        self.fecha_hasta.setDate(QDate.currentDate())
        self.fecha_hasta.dateChanged.connect(self.ejecutar_filtro_combinado)

        layout_filtros.addWidget(self.fecha_hasta)

        layout_global.addLayout(layout_filtros)

        layout_global.addWidget(QLabel("Seleccione un despacho para auditar sus componentes:"))
        self.tabla_pedidos = QTableWidget()
        self.tabla_pedidos.setColumnCount(5)
        self.tabla_pedidos.setHorizontalHeaderLabels(["N° REGISTRO", "OFICINA DESTINO", "FECHA / HORA", "OBSERVACIONES / RETIRA", "CANT. ÍTEMS"])
        self.tabla_pedidos.verticalHeader().setVisible(False)
        self.tabla_pedidos.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_pedidos.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_pedidos.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_pedidos.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabla_pedidos.clicked.connect(self.pedido_seleccionado_click)
        layout_global.addWidget(self.tabla_pedidos)

        layout_global.addWidget(QLabel("Artículos entregados en el despacho seleccionado:"))
        self.tabla_detalles = QTableWidget()
        self.tabla_detalles.setColumnCount(4)
        self.tabla_detalles.setHorizontalHeaderLabels(["CÓDIGO INSUMO", "DESCRIPCIÓN / PRODUCTO", "CANTIDAD ENTREGADA", "VALOR CONTABLE U."])
        self.tabla_detalles.verticalHeader().setVisible(False)
        self.tabla_detalles.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_detalles.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout_global.addWidget(self.tabla_detalles)

        # Temporizador para evitar sobrecarga de consultas durante escritura rápida
        self._filtro_timer = None

    def cargar_pedidos_principales(self):
        self.input_buscador.blockSignals(True)
        self.input_buscador.clear()
        self.input_buscador.blockSignals(False)
        self.fecha_desde.blockSignals(True)
        self.fecha_desde.setDate(QDate.currentDate().addDays(-7))
        self.fecha_desde.blockSignals(False)
        self.fecha_hasta.blockSignals(True)
        self.fecha_hasta.setDate(QDate.currentDate())
        self.fecha_hasta.blockSignals(False)
        pedidos = obtener_historial_pedidos()
        self.inyectar_datos_pedidos(pedidos)

    def ejecutar_filtro_combinado(self):
        texto = self.input_buscador.text().strip()
        f_desde = self.fecha_desde.date().toString("yyyy-MM-dd")
        f_hasta = self.fecha_hasta.date().toString("yyyy-MM-dd")

        if texto:
            resultados = filtrar_historial_combinado(texto, f_desde, f_hasta)
        else:
            resultados = filtrar_historial_por_rango_fechas(f_desde, f_hasta)

        self.inyectar_datos_pedidos(resultados)

    def inyectar_datos_pedidos(self, lista_pedidos):
        self.tabla_pedidos.setRowCount(0)
        self.tabla_detalles.setRowCount(0)
        for fila_idx, datos in enumerate(lista_pedidos):
            self.tabla_pedidos.insertRow(fila_idx)
            for col_idx, valor in enumerate(datos):
                item = QTableWidgetItem(str(valor))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tabla_pedidos.setItem(fila_idx, col_idx, item)

    def pedido_seleccionado_click(self):
        fila = self.tabla_pedidos.currentRow()
        if fila == -1:
            return

        pedido_id = int(self.tabla_pedidos.item(fila, 0).text())
        articulos = obtener_detalles_pedido_especifico(pedido_id)

        self.tabla_detalles.setRowCount(0)
        for fila_idx, datos in enumerate(articulos):
            self.tabla_detalles.insertRow(fila_idx)
            for col_idx, valor in enumerate(datos):
                if col_idx == 3:
                    item = QTableWidgetItem(f"$ {float(valor):.2f}")
                else:
                    item = QTableWidgetItem(str(valor))

                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.tabla_detalles.setItem(fila_idx, col_idx, item)

    def ejecutar_exportacion_reporte(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar Reporte de Auditoría", "Reporte_Consumos_Global.xlsx", "Excel Files (*.xlsx)")
        if ruta:
            exportar_reporte_auditoria_completo(ruta)
            QMessageBox.information(self, "REPORTE GENERADO", "REPORTE GENERADO CON ÉXITO")
