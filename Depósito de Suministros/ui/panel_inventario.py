from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QSpinBox, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView, QFileDialog, QDialog, QLayout
from PySide6.QtGui import QColor, QRegularExpressionValidator, QIcon, QFont
from PySide6.QtCore import Qt, QRegularExpression, QSize
from database.consultas import registrar_producto, obtener_productos_activos, actualizar_producto, eliminar_producto_logico, obtener_categorias_unicas, filtrar_productos_por_termino
from core.logistica_ajustes import ajustar_stock_producto
from core.exportador_excel import generar_plantilla_vacia, exportar_inventario_completo, importar_productos_desde_excel
from configuracion import ICON_SIZE_MEDIUM
from core.asset_utils import icon_path

class PanelInventario(QWidget):
    def __init__(self):
        super().__init__()
        self.id_producto_seleccionado = None
        self.inicializar_ui()
        self.cargar_datos_productos()
        self.recargar_categorias_desplegables()

    def inicializar_ui(self):
        layout_principal = QHBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)
        layout_principal.setSpacing(30)

        widget_formulario = QWidget()
        widget_formulario.setMinimumWidth(240)
        widget_formulario.setMaximumWidth(360)
        layout_form = QVBoxLayout(widget_formulario)
        layout_form.setContentsMargins(0, 0, 0, 0)
        layout_form.setSpacing(12)

        self.label_titulo_form = QLabel("REGISTRAR NUEVO PRODUCTO")
        self.label_titulo_form.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B;")
        layout_form.addWidget(self.label_titulo_form)

        regex_codigo = QRegularExpression(r"^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ .,\-/()]+$")
        regex_alfa = QRegularExpression("^[a-zA-Z0-9áéíóúÁÉÍÓÚñÑ ]+$")
        regex_precio = QRegularExpression(r"^\d+(\.\d{0,2})?$")

        layout_form.addWidget(QLabel("Código de barras / Único:"))
        self.input_codigo = QLineEdit()
        self.input_codigo.setValidator(QRegularExpressionValidator(regex_codigo, self))

        layout_form.addWidget(self.input_codigo)

        layout_form.addWidget(QLabel("Nombre / Descripción:"))
        self.input_descripcion = QLineEdit()
        self.input_descripcion.setValidator(QRegularExpressionValidator(regex_alfa, self))

        layout_form.addWidget(self.input_descripcion)

        layout_form.addWidget(QLabel("Categoría:"))
        self.input_categoria = QComboBox()
        self.input_categoria.setEditable(True)
        self.input_categoria.lineEdit().setValidator(QRegularExpressionValidator(regex_alfa, self))

        layout_form.addWidget(self.input_categoria)

        layout_form.addWidget(QLabel("Costo ($):"))
        self.input_costo = QLineEdit()
        self.input_costo.setPlaceholderText("0.00")
        self.input_costo.setValidator(QRegularExpressionValidator(regex_precio, self))

        layout_form.addWidget(self.input_costo)

        layout_form.addWidget(QLabel("Stock Actual:"))
        self.input_stock = QSpinBox()
        self.input_stock.setMaximum(99999)

        layout_form.addWidget(self.input_stock)

        layout_form.addWidget(QLabel("Stock Mínimo:"))
        self.input_minimo = QSpinBox()
        self.input_minimo.setMaximum(9999)

        layout_form.addWidget(self.input_minimo)

        tamanio_ic = QSize(ICON_SIZE_MEDIUM, ICON_SIZE_MEDIUM)

        self.btn_guardar = QPushButton(" GUARDAR PRODUCTO")
        self.btn_guardar.setIcon(QIcon(icon_path("guardar.png")))
        self.btn_guardar.setIconSize(tamanio_ic)
        self.btn_guardar.setFixedHeight(40)
        self.btn_guardar.setStyleSheet("background-color: #22C55E; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_guardar.clicked.connect(self.procesar_formulario)

        layout_form.addWidget(self.btn_guardar)

        self.btn_cancelar = QPushButton(" CANCELAR EDICIÓN")
        self.btn_cancelar.setStyleSheet("background-color: #64748B; color: white; padding: 8px; border: none; border-radius: 4px; font-weight: bold;")
        self.btn_cancelar.setVisible(False)
        self.btn_cancelar.clicked.connect(self.confirmar_cancelar_edicion)

        layout_form.addWidget(self.btn_cancelar)

        layout_form.addStretch()

        layout_form.addWidget(QLabel("Opciones de Plantilla e Importación:"))

        self.btn_plantilla = QPushButton(" DESCARGAR PLANTILLA")
        self.btn_plantilla.setIcon(QIcon(icon_path("plantilla.png")))
        self.btn_plantilla.setIconSize(tamanio_ic)
        self.btn_plantilla.setFixedHeight(35)
        self.btn_plantilla.setStyleSheet("background-color: #475569; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_plantilla.clicked.connect(self.ejecutar_descarga_plantilla)

        self.btn_importar = QPushButton(" IMPORTAR DESDE EXCEL")
        self.btn_importar.setIcon(QIcon(icon_path("importar.png")))
        self.btn_importar.setIconSize(tamanio_ic)
        self.btn_importar.setFixedHeight(35)
        self.btn_importar.setStyleSheet("background-color: #0284C7; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_importar.clicked.connect(self.ejecutar_importacion_excel)

        self.btn_exportar = QPushButton(" EXPORTAR INVENTARIO")
        self.btn_exportar.setIcon(QIcon(icon_path("exportar.png")))
        self.btn_exportar.setIconSize(tamanio_ic)
        self.btn_exportar.setFixedHeight(35)
        self.btn_exportar.setStyleSheet("background-color: #16A34A; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_exportar.clicked.connect(self.ejecutar_exportacion_excel)

        for btn in [self.btn_plantilla, self.btn_importar, self.btn_exportar]:
            layout_form.addWidget(btn)

        layout_principal.addWidget(widget_formulario, 0)

        widget_tabla = QWidget()
        layout_tabla_v = QVBoxLayout(widget_tabla)
        layout_tabla_v.setContentsMargins(0, 0, 0, 0)
        layout_tabla_v.setSpacing(10)

        label_tabla = QLabel("INVENTARIO Y STOCK")
        label_tabla.setStyleSheet("font-size: 18px; font-weight: bold; color: #1E293B;")
        layout_tabla_v.addWidget(label_tabla)

        self.input_buscador = QLineEdit()
        self.input_buscador.setPlaceholderText("Buscador inteligente, filtrar por código de barras, nombre, categoría...")

        self.input_buscador.textChanged.connect(self.ejecutar_filtrado_en_vivo)
        layout_tabla_v.addWidget(self.input_buscador)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(7)
        self.tabla.setHorizontalHeaderLabels(["ID", "Código de barras / Único", "Nombre / Descripción", "Categoría", "Costo ($)", "Stock Actual", "Stock Mínimo"])
        self.tabla.setColumnHidden(0, True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self.tabla.clicked.connect(self.item_tabla_seleccionado)
        layout_tabla_v.addWidget(self.tabla)

        layout_acciones_tabla = QHBoxLayout()
        layout_acciones_tabla.setSpacing(15)

        self.btn_editar_fila = QPushButton(" MODIFICAR SELECCIONADO")
        self.btn_editar_fila.setIcon(QIcon(icon_path("editar.png")))
        self.btn_editar_fila.setIconSize(tamanio_ic)
        self.btn_editar_fila.setFixedHeight(40)
        self.btn_editar_fila.setStyleSheet("background-color: #D97706; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_editar_fila.clicked.connect(self.preparar_edicion)

        self.btn_eliminar_fila = QPushButton(" ELIMINAR DEL CATÁLOGO")
        self.btn_eliminar_fila.setIcon(QIcon(icon_path("eliminar.png")))
        self.btn_eliminar_fila.setIconSize(tamanio_ic)
        self.btn_eliminar_fila.setFixedHeight(40)
        self.btn_eliminar_fila.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_eliminar_fila.clicked.connect(self.procesar_eliminacion)

        self.btn_ajuste_stock = QPushButton(" AJUSTAR STOCK")
        self.btn_ajuste_stock.setIcon(QIcon(icon_path("ajuste_stock.png")))
        self.btn_ajuste_stock.setIconSize(tamanio_ic)
        self.btn_ajuste_stock.setFixedHeight(40)
        self.btn_ajuste_stock.setObjectName("btn_ajuste_stock")
        self.btn_ajuste_stock.setStyleSheet("background-color: #0D9488; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_ajuste_stock.clicked.connect(self.abrir_ajuste_stock)

        layout_acciones_tabla.addWidget(self.btn_editar_fila)
        layout_acciones_tabla.addWidget(self.btn_eliminar_fila)
        layout_acciones_tabla.addWidget(self.btn_ajuste_stock)
        layout_tabla_v.addLayout(layout_acciones_tabla)

        layout_principal.addWidget(widget_tabla, 1)

        self.input_codigo.returnPressed.connect(self.input_descripcion.setFocus)
        self.input_descripcion.returnPressed.connect(lambda: self.input_categoria.setFocus())
        self.input_categoria.lineEdit().returnPressed.connect(self.input_costo.setFocus)
        self.input_costo.returnPressed.connect(lambda: self.input_stock.setFocus())
        if self.input_stock.lineEdit():
            self.input_stock.lineEdit().returnPressed.connect(lambda: self.input_minimo.setFocus())
        if self.input_minimo.lineEdit():
            self.input_minimo.lineEdit().returnPressed.connect(self.procesar_formulario)

        self.setTabOrder(self.input_codigo, self.input_descripcion)
        self.setTabOrder(self.input_descripcion, self.input_categoria)
        self.setTabOrder(self.input_categoria, self.input_costo)
        self.setTabOrder(self.input_costo, self.input_stock)
        self.setTabOrder(self.input_stock, self.input_minimo)
        self.setTabOrder(self.input_minimo, self.btn_guardar)

    def confirmar_cancelar_edicion(self):
        if self.id_producto_seleccionado is not None:
            respuesta = QMessageBox.question(
                self, "Cancelar Edición",
                "¿Está seguro de que desea cancelar la edición? Se perderán los cambios realizados.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if respuesta != QMessageBox.StandardButton.Yes:
                return
        self.limpiar_formulario()

    def recargar_categorias_desplegables(self):
        self.input_categoria.clear()
        categorias = obtener_categorias_unicas()
        self.input_categoria.addItems(categorias)
        self.input_categoria.setCurrentText("")

    def cargar_datos_productos(self):
        productos = obtener_productos_activos()
        self.inyectar_filas_en_tabla(productos)
        self.input_codigo.setFocus()

    def ejecutar_filtrado_en_vivo(self, texto):
        texto = texto.strip()
        if not texto:
            self.cargar_datos_productos()
            return
        resultados = filtrar_productos_por_termino(texto)
        self.inyectar_filas_en_tabla(resultados)

    def inyectar_filas_en_tabla(self, lista_productos):
        self.tabla.setRowCount(0)
        for fila_idx, datos in enumerate(lista_productos):
            self.tabla.insertRow(fila_idx)
            stock_actual = int(datos[5])
            stock_minimo = int(datos[6])

            id_item = QTableWidgetItem(str(datos[0]))
            self.tabla.setItem(fila_idx, 0, id_item)

            for col_idx in range(1, 7):
                valor = datos[col_idx]
                if col_idx == 4:
                    item = QTableWidgetItem(f"$ {float(valor):.2f}")
                else:
                    item = QTableWidgetItem(str(valor))

                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if stock_actual <= stock_minimo:
                    item.setBackground(QColor("#FEE2E2"))

                self.tabla.setItem(fila_idx, col_idx, item)

    def item_tabla_seleccionado(self):
        fila = self.tabla.currentRow()
        if fila != -1:
            self.id_producto_seleccionado = int(self.tabla.item(fila, 0).text())

    def procesar_formulario(self):
        codigo = self.input_codigo.text().strip()
        descripcion = self.input_descripcion.text().strip()
        categoria = self.input_categoria.currentText().strip()
        costo_texto = self.input_costo.text().strip()
        stock = self.input_stock.value()
        minimo = self.input_minimo.value()

        if not codigo or not descripcion or not categoria or not costo_texto:
            QMessageBox.warning(self, "Validación", "Todos los campos son requeridos.")
            return

        try:
            costo = float(costo_texto)
        except ValueError:
            QMessageBox.warning(self, "Validación", "El costo debe ser un valor numérico válido.")
            return

        if self.btn_cancelar.isVisible():
            exito, mensaje = actualizar_producto(self.id_producto_seleccionado, codigo, descripcion, categoria, costo, stock, minimo)
        else:
            exito, mensaje = registrar_producto(codigo, descripcion, categoria, costo, stock, minimo)

        if exito:
            QMessageBox.information(self, "Operación Exitosa", "Inventario actualizado correctamente.")
            self.limpiar_formulario()
            self.cargar_datos_productos()
            self.recargar_categorias_desplegables()
        else:
            QMessageBox.critical(self, "Error de Integridad", mensaje)

    def ejecutar_descarga_plantilla(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Guardar Plantilla de Excel", "Plantilla_Productos.xlsx", "Excel Files (*.xlsx)")
        if ruta:
            _, msg = generar_plantilla_vacia(ruta)
            QMessageBox.information(self, "Éxito", msg)

    def ejecutar_exportacion_excel(self):
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar Inventario Actual", "Inventario_Stock.xlsx", "Excel Files (*.xlsx)")
        if ruta:
            _, msg = exportar_inventario_completo(ruta)
            QMessageBox.information(self, "Éxito", msg)

    def ejecutar_importacion_excel(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar Excel de Productos", "", "Excel Files (*.xlsx)")
        if ruta:
            exito, msg = importar_productos_desde_excel(ruta)
            if exito:
                QMessageBox.information(self, "Importación Finalizada", msg)
            else:
                QMessageBox.warning(self, "Aviso de Carga", msg)
            self.cargar_datos_productos()
            self.recargar_categorias_desplegables()

    def preparar_edicion(self):
        fila = self.tabla.currentRow()
        if fila == -1:
            QMessageBox.warning(self, "Selección", "Marque un renglon de la lista para modificar.")
            return

        self.input_codigo.setText(self.tabla.item(fila, 1).text())
        self.input_descripcion.setText(self.tabla.item(fila, 2).text())
        self.input_categoria.setCurrentText(self.tabla.item(fila, 3).text())

        costo_limpio = self.tabla.item(fila, 4).text().replace("$", "").strip()
        self.input_costo.setText(costo_limpio)
        self.input_stock.setValue(int(self.tabla.item(fila, 5).text()))
        self.input_minimo.setValue(int(self.tabla.item(fila, 6).text()))

        self.label_titulo_form.setText("MODIFICAR PRODUCTO")
        self.btn_guardar.setText(" CONFIRMAR CAMBIOS")
        self.btn_cancelar.setVisible(True)
        self.input_codigo.setFocus()

    def procesar_eliminacion(self):
        if self.tabla.currentRow() == -1:
            QMessageBox.warning(self, "Selección", "Marque el articulo que desea eliminar.")
            return

        confirmar = QMessageBox.question(
            self, "Baja de Artículo", "¿Desea dar de baja este producto?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirmar == QMessageBox.StandardButton.Yes:
            exito, mensaje = eliminar_producto_logico(self.id_producto_seleccionado)
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.limpiar_formulario()
                self.cargar_datos_productos()
                self.recargar_categorias_desplegables()
            else:
                QMessageBox.critical(self, "Error", mensaje)

    def limpiar_formulario(self):
        self.id_producto_seleccionado = None
        self.input_codigo.clear()
        self.input_descripcion.clear()
        self.input_categoria.setCurrentText("")
        self.input_costo.clear()
        self.input_stock.setValue(0)
        self.input_minimo.setValue(0)
        self.label_titulo_form.setText("REGISTRAR NUEVO PRODUCTO")
        self.btn_guardar.setText(" GUARDAR PRODUCTO")
        self.btn_cancelar.setVisible(False)
        self.input_codigo.setFocus()

    def abrir_ajuste_stock(self):
        fila = self.tabla.currentRow()
        if fila == -1:
            QMessageBox.warning(self, "Selección", "Seleccione un producto de la tabla para ajustar su stock.")
            return

        producto_id = int(self.tabla.item(fila, 0).text())
        descripcion = self.tabla.item(fila, 2).text()
        stock_actual = int(self.tabla.item(fila, 5).text())

        dialogo = DialogoAjusteStock(producto_id, descripcion, stock_actual, self)
        if dialogo.exec() == QDialog.DialogCode.Accepted:
            tipo, cantidad, motivo = dialogo.obtener_resultado()
            exito, mensaje = ajustar_stock_producto(producto_id, tipo, cantidad, motivo)
            if exito:
                QMessageBox.information(self, "Stock Ajustado", mensaje)
                self.cargar_datos_productos()
            else:
                QMessageBox.critical(self, "Error", mensaje)

class DialogoAjusteStock(QDialog):
    def __init__(self, producto_id, descripcion, stock_actual, parent=None):
        super().__init__(parent)
        self.producto_id = producto_id
        self._resultado = None
        self.setWindowTitle(f"Ajustar Stock - {descripcion[:40]}")
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSizeConstraint(QLayout.SetFixedSize)

        label_info = QLabel(f"<b>{descripcion}</b><br>Stock actual: <b>{stock_actual}</b>")
        label_info.setWordWrap(True)
        layout.addWidget(label_info)

        layout.addWidget(QLabel("Tipo de ajuste:"))
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems(["Ingreso", "Egreso"])
        layout.addWidget(self.combo_tipo)

        layout.addWidget(QLabel("Cantidad:"))
        self.spin_cantidad = QSpinBox()
        self.spin_cantidad.setMinimum(1)
        self.spin_cantidad.setMaximum(99999)
        layout.addWidget(self.spin_cantidad)

        layout.addWidget(QLabel("Motivo (opcional):"))
        self.input_motivo = QLineEdit()
        self.input_motivo.setPlaceholderText("Ej: Reposición mensual, descarte por vencimiento...")
        layout.addWidget(self.input_motivo)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        btn_confirmar = QPushButton(" CONFIRMAR AJUSTE")
        btn_confirmar.setStyleSheet("background-color: #22C55E; color: white; font-weight: bold; border-radius: 4px; padding: 8px; border: none;")
        btn_confirmar.clicked.connect(self.confirmar)

        btn_cancelar = QPushButton(" CANCELAR")
        btn_cancelar.setStyleSheet("background-color: #64748B; color: white; font-weight: bold; border-radius: 4px; padding: 8px; border: none;")
        btn_cancelar.clicked.connect(self.reject)

        btn_layout.addWidget(btn_confirmar)
        btn_layout.addWidget(btn_cancelar)
        layout.addLayout(btn_layout)

    def confirmar(self):
        self._resultado = (
            "ingreso" if self.combo_tipo.currentIndex() == 0 else "egreso",
            self.spin_cantidad.value(),
            self.input_motivo.text().strip()
        )
        self.accept()

    def obtener_resultado(self):
        return self._resultado
