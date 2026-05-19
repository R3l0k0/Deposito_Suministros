from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
from PySide6.QtGui import QRegularExpressionValidator, QIcon
from PySide6.QtCore import QRegularExpression, Qt, QSize
from database.consultas import registrar_oficina, obtener_oficinas_activas, actualizar_oficina, eliminar_oficina_logica
from configuracion import ICON_SIZE_MEDIUM
from core.asset_utils import icon_path

class PanelOficinas(QWidget):
    def __init__(self):
        super().__init__()
        self.id_oficina_seleccionada = None
        self._todas_las_oficinas = []
        self.inicializar_ui()
        self.cargar_datos_tabla()

    def inicializar_ui(self):
        layout_principal = QHBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)
        layout_principal.setSpacing(30)

        widget_formulario = QWidget()
        widget_formulario.setFixedWidth(300)
        layout_form = QVBoxLayout(widget_formulario)
        layout_form.setContentsMargins(0, 0, 0, 0)
        layout_form.setSpacing(15)

        self.label_titulo_form = QLabel("REGISTRAR NUEVA OFICINA")
        self.label_titulo_form.setStyleSheet("font-size: 14px; font-weight: bold; color: #1E293B;")
        layout_form.addWidget(self.label_titulo_form)

        regex_letras = QRegularExpression("^[a-zA-ZáéíóúÁÉÍÓÚñÑ ]+$")
        regex_numeros = QRegularExpression("^[0-9]+$")

        layout_form.addWidget(QLabel("Nombre de la Oficina:"))
        self.input_nombre = QLineEdit()
        self.input_nombre.setValidator(QRegularExpressionValidator(regex_letras, self))

        layout_form.addWidget(self.input_nombre)

        layout_form.addWidget(QLabel("Teléfono Interno:"))
        self.input_telefono = QLineEdit()
        self.input_telefono.setValidator(QRegularExpressionValidator(regex_numeros, self))

        layout_form.addWidget(self.input_telefono)

        layout_form.addWidget(QLabel("Responsable de Área: (opcional)"))
        self.input_responsable = QLineEdit()
        self.input_responsable.setValidator(QRegularExpressionValidator(regex_letras, self))

        layout_form.addWidget(self.input_responsable)

        tamanio_ic = QSize(ICON_SIZE_MEDIUM, ICON_SIZE_MEDIUM)

        self.btn_guardar = QPushButton(" GUARDAR OFICINA")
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
        layout_principal.addWidget(widget_formulario)

        widget_tabla_contenedor = QWidget()
        layout_tabla_v = QVBoxLayout(widget_tabla_contenedor)
        layout_tabla_v.setContentsMargins(0, 0, 0, 0)

        label_tabla = QLabel("OFICINAS REGISTRADAS EN EL SISTEMA")
        label_tabla.setStyleSheet("font-size: 18px; font-weight: bold; color: #1E293B; margin-bottom: 10px;")
        layout_tabla_v.addWidget(label_tabla)

        self.input_buscar = QLineEdit()
        self.input_buscar.setPlaceholderText("Buscar por ID o nombre de oficina...")
        self.input_buscar.setFixedHeight(36)
        self.input_buscar.setStyleSheet(
            "QLineEdit { border: 1px solid #CBD5E1; border-radius: 4px; padding: 0 10px; font-size: 13px; }"
            "QLineEdit:focus { border: 1px solid #3B82F6; }"
        )
        self.input_buscar.textChanged.connect(self.filtrar_tabla)
        layout_tabla_v.addWidget(self.input_buscar)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre de la Oficina", "Teléfono Interno", "Responsable de Área"])
        self.tabla.verticalHeader().setVisible(False)

        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)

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

        self.btn_eliminar_fila = QPushButton(" ELIMINAR OFICINA")
        self.btn_eliminar_fila.setIcon(QIcon(icon_path("eliminar.png")))
        self.btn_eliminar_fila.setIconSize(tamanio_ic)
        self.btn_eliminar_fila.setFixedHeight(40)
        self.btn_eliminar_fila.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold; border-radius: 4px; border: none;")
        self.btn_eliminar_fila.clicked.connect(self.procesar_eliminacion)

        layout_acciones_tabla.addWidget(self.btn_editar_fila)
        layout_acciones_tabla.addWidget(self.btn_eliminar_fila)
        layout_tabla_v.addLayout(layout_acciones_tabla)

        layout_principal.addWidget(widget_tabla_contenedor)

        self.input_nombre.returnPressed.connect(self.input_telefono.setFocus)
        self.input_telefono.returnPressed.connect(self.input_responsable.setFocus)
        self.input_responsable.returnPressed.connect(self.procesar_formulario)

        self.setTabOrder(self.input_nombre, self.input_telefono)
        self.setTabOrder(self.input_telefono, self.input_responsable)
        self.setTabOrder(self.input_responsable, self.btn_guardar)

    def confirmar_cancelar_edicion(self):
        if self.id_oficina_seleccionada is not None:
            respuesta = QMessageBox.question(
                self, "Cancelar Edición",
                "¿Está seguro de que desea cancelar la edición? Se perderán los cambios realizados.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if respuesta != QMessageBox.StandardButton.Yes:
                return
        self.limpiar_formulario()

    def item_tabla_seleccionado(self):
        fila = self.tabla.currentRow()
        if fila != -1:
            self.id_oficina_seleccionada = int(self.tabla.item(fila, 0).text())

    def cargar_datos_tabla(self):
        self._todas_las_oficinas = obtener_oficinas_activas()
        self.input_buscar.clear()
        self._poblar_tabla(self._todas_las_oficinas)
        self.input_nombre.setFocus()

    def _poblar_tabla(self, oficinas):
        self.tabla.setRowCount(0)
        for fila_idx, datos in enumerate(oficinas):
            self.tabla.insertRow(fila_idx)
            id_item = QTableWidgetItem(str(datos[0]))
            nombre_item = QTableWidgetItem(str(datos[1]))
            tel_item = QTableWidgetItem(str(datos[2]))
            resp_item = QTableWidgetItem(str(datos[3]))

            for item in [id_item, nombre_item, tel_item, resp_item]:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.tabla.setItem(fila_idx, 0, id_item)
            self.tabla.setItem(fila_idx, 1, nombre_item)
            self.tabla.setItem(fila_idx, 2, tel_item)
            self.tabla.setItem(fila_idx, 3, resp_item)

    def filtrar_tabla(self, texto):
        termino = texto.strip().lower()
        if not termino:
            self._poblar_tabla(self._todas_las_oficinas)
            return
        filtradas = [
            datos for datos in self._todas_las_oficinas
            if termino in str(datos[0]).lower() or termino in str(datos[1]).lower()
        ]
        self._poblar_tabla(filtradas)

    def procesar_formulario(self):
        nombre = self.input_nombre.text().strip()
        telefono = self.input_telefono.text().strip()
        responsable = self.input_responsable.text().strip()

        if not nombre or not telefono:
            QMessageBox.warning(self, "Validación", "El nombre y el teléfono interno son obligatorios.")
            return

        self.btn_guardar.setEnabled(False)

        modo_edicion = self.btn_cancelar.isVisible()

        if modo_edicion:
            exito, mensaje = actualizar_oficina(self.id_oficina_seleccionada, nombre, telefono, responsable)
        else:
            exito, mensaje = registrar_oficina(nombre, telefono, responsable)

        self.btn_guardar.setEnabled(True)

        if exito:
            self.limpiar_formulario()
            self.cargar_datos_tabla()
            QMessageBox.information(self, "Operación Exitosa", mensaje)
        else:
            QMessageBox.critical(self, "Error", mensaje)

    def preparar_edicion(self):
        fila = self.tabla.currentRow()
        if fila == -1:
            QMessageBox.warning(self, "Selección", "Seleccione una oficina de la tabla.")
            return

        self.input_nombre.setText(self.tabla.item(fila, 1).text())
        self.input_telefono.setText(self.tabla.item(fila, 2).text())
        self.input_responsable.setText(self.tabla.item(fila, 3).text())

        self.label_titulo_form.setText("MODIFICAR OFICINA")
        self.btn_guardar.setText(" CONFIRMAR CAMBIOS")
        self.btn_cancelar.setVisible(True)
        self.input_nombre.setFocus()

    def procesar_eliminacion(self):
        if self.tabla.currentRow() == -1:
            QMessageBox.warning(self, "Selección", "Seleccione la oficina a eliminar.")
            return

        confirmar = QMessageBox.question(
            self, "Confirmar Baja", "¿Desea eliminar esta oficina?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirmar == QMessageBox.StandardButton.Yes:
            exito, mensaje = eliminar_oficina_logica(self.id_oficina_seleccionada)
            if exito:
                QMessageBox.information(self, "Éxito", mensaje)
                self.limpiar_formulario()
                self.cargar_datos_tabla()
            else:
                QMessageBox.critical(self, "Error", mensaje)

    def limpiar_formulario(self):
        self.id_oficina_seleccionada = None
        self.input_nombre.clear()
        self.input_telefono.clear()
        self.input_responsable.clear()
        self.label_titulo_form.setText("REGISTRAR NUEVA OFICINA")
        self.btn_guardar.setText(" GUARDAR OFICINA")
        self.btn_cancelar.setVisible(False)
        self.input_nombre.setFocus()
