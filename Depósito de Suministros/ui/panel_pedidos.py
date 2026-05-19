from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QCompleter, QGroupBox
from PySide6.QtCore import Qt, QStringListModel, QSize, QTimer
from PySide6.QtGui import QIcon
from database.consultas import obtener_oficinas_activas, obtener_productos_activos
from core.logistica_pedido import registrar_pedido_completo
from core.asset_utils import icon_path

class PanelPedidos(QWidget):
    def __init__(self):
        super().__init__()
        self.carrito_items = []
        self.mapa_oficinas = {}
        self.mapa_oficinas_id_a_nombre = {}
        self.mapa_productos = {}

        self.inicializar_ui()
        self.configurar_buscadores()
        self._cargar_datos_completos()

    def inicializar_ui(self):
        layout_global = QVBoxLayout(self)
        layout_global.setContentsMargins(15, 15, 15, 15)
        layout_global.setSpacing(15)

        grupo_filtros = QGroupBox("NUEVO PEDIDO")
        grupo_filtros.setStyleSheet("""
            QGroupBox { font-weight: bold; color: #1E293B; background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 6px; margin-top: 10px; padding-top: 15px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px; }
        """)
        layout_filtros = QHBoxLayout(grupo_filtros)
        layout_filtros.setContentsMargins(15, 15, 15, 15)
        layout_filtros.setSpacing(20)

        layout_filtros.addWidget(QLabel("Oficina (ID / Nombre):"))
        self.input_oficina = QLineEdit()
        self.input_oficina.setPlaceholderText("Escriba ID o Nombre...")

        layout_filtros.addWidget(self.input_oficina)

        layout_filtros.addWidget(QLabel("Producto (Nombre / Código):"))
        self.input_producto = QLineEdit()
        self.input_producto.setPlaceholderText("Nombre o Código de barra...")

        layout_filtros.addWidget(self.input_producto)

        layout_filtros.addWidget(QLabel("Cantidad:"))
        self.input_cantidad = QSpinBox()
        self.input_cantidad.setMinimum(1)
        self.input_cantidad.setMaximum(99999)

        layout_filtros.addWidget(self.input_cantidad)

        self.btn_agregar = QPushButton(" AGREGAR")
        self.btn_agregar.setObjectName("btn_agregar")
        self.btn_agregar.setIcon(QIcon(icon_path("guardar.png")))
        self.btn_agregar.setIconSize(QSize(16, 16))
        self.btn_agregar.setStyleSheet("background-color: #2563EB; color: white; font-weight: bold; border: none; padding: 8px 20px; border-radius: 4px;")
        self.btn_agregar.clicked.connect(self.agregar_producto_al_carrito)

        layout_filtros.addWidget(self.btn_agregar)

        layout_global.addWidget(grupo_filtros)

        self.tabla_carrito = QTableWidget()
        self.tabla_carrito.setColumnCount(5)
        self.tabla_carrito.setHorizontalHeaderLabels(["CÓDIGO", "NOMBRE / DESCRIPCIÓN", "CANTIDAD", "COSTO U.", "SUBTOTAL"])
        self.tabla_carrito.verticalHeader().setVisible(False)
        self.tabla_carrito.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.tabla_carrito.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_carrito.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabla_carrito.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_carrito.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        layout_global.addWidget(self.tabla_carrito)

        layout_inferior_meta = QHBoxLayout()
        layout_inferior_meta.addWidget(QLabel("Observaciones / Notas:"))
        self.input_notas = QLineEdit()
        self.input_notas.setPlaceholderText("Ej. Retira personal autorizado...")

        layout_inferior_meta.addWidget(self.input_notas)

        self.label_total = QLabel("TOTAL: $ 0.00")
        self.label_total.setStyleSheet("font-size: 16px; font-weight: bold; color: #1E293B; min-width: 150px;")
        self.label_total.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout_inferior_meta.addWidget(self.label_total)
        layout_global.addLayout(layout_inferior_meta)

        layout_botones_accion = QVBoxLayout()
        layout_botones_accion.setSpacing(10)

        self.btn_quitar = QPushButton("QUITAR SELECCIONADO")
        self.btn_quitar.setObjectName("btn_quitar")
        self.btn_quitar.setFixedWidth(220)
        self.btn_quitar.setStyleSheet("background-color: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; padding: 8px; border-radius: 4px; font-weight: bold; text-align: center;")
        self.btn_quitar.clicked.connect(self.quitar_producto_seleccionado)

        layout_botones_accion.addWidget(self.btn_quitar, alignment=Qt.AlignmentFlag.AlignCenter)

        self.btn_confirmar = QPushButton("CONFIRMAR PEDIDO FINAL")
        self.btn_confirmar.setObjectName("btn_confirmar")
        self.btn_confirmar.setFixedHeight(45)
        self.btn_confirmar.setStyleSheet("background-color: #22C55E; color: white; font-size: 14px; font-weight: bold; border: none; border-radius: 4px; text-align: center;")
        self.btn_confirmar.clicked.connect(self.finalizar_despacho_deposito)

        layout_botones_accion.addWidget(self.btn_confirmar)
        layout_global.addLayout(layout_botones_accion)

    def configurar_buscadores(self):
        self.modelo_oficinas = QStringListModel()
        self.completer_oficina = QCompleter(self.modelo_oficinas, self)
        self.completer_oficina.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer_oficina.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.completer_oficina.setFilterMode(Qt.MatchFlag.MatchContains)
        self.input_oficina.setCompleter(self.completer_oficina)

        self.modelo_productos = QStringListModel()
        self.completer_producto = QCompleter(self.modelo_productos, self)
        self.completer_producto.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer_producto.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.completer_producto.setFilterMode(Qt.MatchFlag.MatchContains)
        self.input_producto.setCompleter(self.completer_producto)

        self.input_oficina.textChanged.connect(self._on_texto_oficina_cambiado)
        self.input_producto.textChanged.connect(self._on_texto_producto_cambiado)

        self.completer_oficina.activated.connect(self.oficina_fijada_con_exito)
        self.completer_producto.activated.connect(self.producto_fijado_con_exito)

        self.input_oficina.returnPressed.connect(self._enter_oficina)
        self.input_producto.returnPressed.connect(self._enter_producto)
        self.input_cantidad.lineEdit().returnPressed.connect(self.agregar_producto_al_carrito)

    def _cargar_datos_completos(self):
        ofis = obtener_oficinas_activas()
        lista_ofis = []
        self.mapa_oficinas.clear()
        self.mapa_oficinas_id_a_nombre.clear()
        for ofi in ofis:
            id_db, nombre, codigo, resp = ofi
            nombre_limpio = str(nombre).strip()
            texto_sugerencia = f"{id_db} - {nombre_limpio}"
            lista_ofis.append(texto_sugerencia)
            self.mapa_oficinas[texto_sugerencia] = id_db
            self.mapa_oficinas[nombre_limpio] = id_db
            self.mapa_oficinas_id_a_nombre[id_db] = nombre_limpio
        self.modelo_oficinas.setStringList(sorted(set(lista_ofis)))

        prods = obtener_productos_activos()
        lista_prods = []
        self.mapa_productos.clear()
        for prod in prods:
            id_db, codigo, descripcion, categoria, costo, stock, stock_min = prod
            descripcion_limpia = str(descripcion).strip()
            cod_str = str(codigo).strip()
            texto_sugerencia = f"{cod_str} - {descripcion_limpia}"
            lista_prods.append(texto_sugerencia)
            data = {"id": id_db, "codigo": codigo, "descripcion": descripcion_limpia, "costo": costo, "stock": stock}
            self.mapa_productos[texto_sugerencia] = data
            self.mapa_productos[descripcion_limpia] = data
        self.modelo_productos.setStringList(sorted(set(lista_prods)))

    def _on_texto_oficina_cambiado(self, texto):
        texto = texto.strip()
        if not texto:
            self.completer_oficina.popup().hide()
        elif self.completer_oficina.completionCount() > 0:
            self.completer_oficina.complete()

    def _on_texto_producto_cambiado(self, texto):
        texto = texto.strip()
        if not texto:
            self.completer_producto.popup().hide()
        elif self.completer_producto.completionCount() > 0:
            self.completer_producto.complete()

    def _enter_oficina(self):
        texto = self.input_oficina.text().strip()
        if not texto:
            return
        if texto in self.mapa_oficinas:
            self.input_producto.setFocus()
            return
        if self.completer_oficina.completionCount() > 0:
            if self.completer_oficina.setCurrentRow(0):
                completion = self.completer_oficina.currentCompletion()
                if completion:
                    self.oficina_fijada_con_exito(completion)
                    return
        QMessageBox.warning(self, "Validación", "No se encontraron Oficinas.")

    def _enter_producto(self):
        texto = self.input_producto.text().strip()
        if not texto:
            return
        if texto in self.mapa_productos:
            self.input_cantidad.setFocus()
            self.input_cantidad.selectAll()
            return
        if self.completer_producto.completionCount() > 0:
            if self.completer_producto.setCurrentRow(0):
                completion = self.completer_producto.currentCompletion()
                if completion:
                    self.producto_fijado_con_exito(completion)
                    return
        QMessageBox.warning(self, "Validación", "No se encontraron Productos.")

    def oficina_fijada_con_exito(self, texto):
        if " - " in texto:
            partes = texto.split(" - ", 1)
            self.input_oficina.blockSignals(True)
            self.input_oficina.setText(str(partes[1]).strip())
            self.input_oficina.blockSignals(False)
        else:
            self.input_oficina.blockSignals(True)
            self.input_oficina.setText(str(texto).strip())
            self.input_oficina.blockSignals(False)
        self.input_producto.setFocus()

    def producto_fijado_con_exito(self, texto):
        if " - " in texto:
            partes = texto.split(" - ", 1)
            self.input_producto.blockSignals(True)
            self.input_producto.setText(str(partes[1]).strip())
            self.input_producto.blockSignals(False)
        else:
            self.input_producto.blockSignals(True)
            self.input_producto.setText(str(texto).strip())
            self.input_producto.blockSignals(False)
        self.input_cantidad.setFocus()
        self.input_cantidad.selectAll()

    def forzar_normalizacion_oficina(self, texto_ofi):
        id_real = self.mapa_oficinas[texto_ofi]
        nombre_limpio = self.mapa_oficinas_id_a_nombre.get(id_real)
        if nombre_limpio:
            self.input_oficina.blockSignals(True)
            self.input_oficina.setText(nombre_limpio)
            self.input_oficina.blockSignals(False)
        self.input_producto.setFocus()

    def agregar_producto_al_carrito(self):
        texto_ofi = self.input_oficina.text().strip()
        texto_prod = self.input_producto.text().strip()
        cantidad = self.input_cantidad.value()

        if not texto_ofi or not texto_prod:
            return

        if texto_ofi not in self.mapa_oficinas:
            QMessageBox.warning(self, "Validación", "Establezca una oficina receptora válida.")
            return

        if texto_prod not in self.mapa_productos:
            QMessageBox.warning(self, "Validación", "Seleccione un producto existente.")
            return

        datos_prod = self.mapa_productos[texto_prod]
        if cantidad > datos_prod["stock"]:
            QMessageBox.warning(self, "Stock Interno", f"Operación cancelada. Stock disponible: {datos_prod['stock']}")
            return

        for item in self.carrito_items:
            if item["id"] == datos_prod["id"]:
                nueva_cantidad = item["cantidad"] + cantidad
                if nueva_cantidad > datos_prod["stock"]:
                    QMessageBox.warning(self, "Stock Insuficiente", "La cantidad acumulada supera las existencias.")
                    return
                item["cantidad"] = nueva_cantidad
                self.actualizar_tabla_visual()
                self.limpiar_campos_carga()
                return

        self.carrito_items.append({
            "id": datos_prod["id"], "codigo": datos_prod["codigo"], "descripcion": datos_prod["descripcion"], "cantidad": cantidad, "costo": datos_prod["costo"]
        })
        self.actualizar_tabla_visual()
        self.limpiar_campos_carga()

    def limpiar_campos_carga(self):
        self.input_producto.blockSignals(True)
        self.input_producto.clear()
        self.input_producto.blockSignals(False)
        self.input_cantidad.setValue(1)
        self.input_producto.setFocus()

    def quitar_producto_seleccionado(self):
        fila_seleccionada = self.tabla_carrito.currentRow()
        if fila_seleccionada == -1:
            return
        self.carrito_items.pop(fila_seleccionada)
        self.actualizar_tabla_visual()

    def actualizar_tabla_visual(self):
        self.tabla_carrito.setRowCount(0)
        total_general = 0.0
        for fila_idx, item in enumerate(self.carrito_items):
            self.tabla_carrito.insertRow(fila_idx)
            subtotal = item["cantidad"] * item["costo"]
            total_general += subtotal

            c_codigo = QTableWidgetItem(item["codigo"])
            c_desc = QTableWidgetItem(item["descripcion"])
            c_cant = QTableWidgetItem(str(item["cantidad"]))
            c_costo = QTableWidgetItem(f"$ {item['costo']:.2f}")
            c_subt = QTableWidgetItem(f"$ {subtotal:.2f}")

            for celda in [c_codigo, c_desc, c_cant, c_costo, c_subt]:
                celda.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.tabla_carrito.setItem(fila_idx, 0, c_codigo)
            self.tabla_carrito.setItem(fila_idx, 1, c_desc)
            self.tabla_carrito.setItem(fila_idx, 2, c_cant)
            self.tabla_carrito.setItem(fila_idx, 3, c_costo)
            self.tabla_carrito.setItem(fila_idx, 4, c_subt)

        self.label_total.setText(f"TOTAL: $ {total_general:.2f}")

    def finalizar_despacho_deposito(self):
        texto_oficina = self.input_oficina.text().strip()
        encargado = self.input_notas.text().strip()

        if texto_oficina not in self.mapa_oficinas:
            QMessageBox.warning(self, "Validación", "Debe asignar una oficina receptora válida.")
            return

        oficina_id = self.mapa_oficinas[texto_oficina]
        exito, mensaje = registrar_pedido_completo(oficina_id, encargado, self.carrito_items)

        if exito:
            QMessageBox.information(self, "Pedido Guardado", mensaje)
            self.carrito_items.clear()
            self.actualizar_tabla_visual()
            self._cargar_datos_completos()
            self.input_oficina.blockSignals(True)
            self.input_oficina.clear()
            self.input_oficina.blockSignals(False)
            self.input_notas.clear()
        else:
            QMessageBox.critical(self, "Error", mensaje)
