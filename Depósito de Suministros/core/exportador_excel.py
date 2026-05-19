# Módulo: core/exportador_excel.py
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from database.consultas import (
    obtener_productos_activos, obtener_historial_pedidos, 
    obtener_detalles_pedido_especifico, obtener_consumo_productos_por_mes, 
    obtener_gasto_oficinas_por_mes
)

def generar_plantilla_vacia(ruta_guardado):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Plantilla Productos"
    encabezados = ["Código de barras / Único", "Nombre / Descripción", "Categoría", "Costo ($)", "Stock Actual", "Stock Mínimo"]
    ws.append(encabezados)
    fuente_header = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    relleno_header = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    for col_idx in range(1, 7):
        celda = ws.cell(row=1, column=col_idx)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = 26
    wb.save(ruta_guardado)
    return True, "Plantilla generada correctamente."

def exportar_inventario_completo(ruta_guardado):
    """Extrae de forma limpia el stock activo de SQLite y genera un reporte corporativo funcional."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Inventario y Stock"
    
    encabezados = ["Código de barras / Único", "Nombre / Descripción", "Categoría", "Costo ($)", "Stock Actual", "Stock Mínimo"]
    ws.append(encabezados)
    
    fuente_header = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    relleno_header = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    for col_idx in range(1, 7):
        celda = ws.cell(row=1, column=col_idx)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center")
        
    productos = obtener_productos_activos()
    fuente_datos = Font(name="Arial", size=10)
    borde_fino = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='thin', color='CBD5E1'), bottom=Side(style='thin', color='CBD5E1'))
    
    for fila_idx, prod in enumerate(productos, start=2):
        # CORRECCIÓN SUIZA: prod = (id, codigo_barras, descripcion, categoria, costo_interno, stock_actual, stock_minimo)
        ws.cell(row=fila_idx, column=1, value=str(prod[1])) # Código de barras
        ws.cell(row=fila_idx, column=2, value=str(prod[2])) # Descripción
        ws.cell(row=fila_idx, column=3, value=str(prod[3])) # Categoría
        ws.cell(row=fila_idx, column=4, value=float(prod[4])) # Costo interno numérico puro
        ws.cell(row=fila_idx, column=5, value=int(prod[5])) # Stock actual
        ws.cell(row=fila_idx, column=6, value=int(prod[6])) # Stock mínimo
        
        # Formatear el renglón horizontal completo
        for col_idx in range(1, 7):
            celda = ws.cell(row=fila_idx, column=col_idx)
            celda.font = fuente_datos
            celda.border = borde_fino
            
            if col_idx == 4:
                celda.number_format = '"$"#,##0.00'
                celda.alignment = Alignment(horizontal="right")
            elif col_idx in (5, 6):
                celda.number_format = '#,##0'
                celda.alignment = Alignment(horizontal="center")
            else:
                celda.alignment = Alignment(horizontal="left")
                
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column) # CORRECCIÓN: Acceso seguro a la coordenada de la celda indexada
        ws.column_dimensions[col_letter].width = max(max_len + 4, 15)
        
    wb.save(ruta_guardado)
    return True, f"Se exportaron {len(productos)} productos exitosamente."

def importar_productos_desde_excel(ruta_archivo):
    from database.consultas import registrar_producto
    try:
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        ws = wb.active
        contador_exito = 0
        contador_error = 0
        errores = []
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if not row or row[0] is None:
                continue
            try:
                exito, _ = registrar_producto(
                    str(row[0]).strip(), str(row[1]).strip(), str(row[2]).strip(),
                    float(row[3]) if row[3] else 0.0,
                    int(row[4]) if row[4] else 0,
                    int(row[5]) if row[5] else 0
                )
                if exito:
                    contador_exito += 1
                else:
                    contador_error += 1
                    errores.append(f"Fila {i}: {_}")
            except (ValueError, TypeError) as e:
                contador_error += 1
                errores.append(f"Fila {i}: Dato inválido - {e}")
        mensaje = f"Éxito: Se cargaron {contador_exito} productos correctamente."
        if contador_error > 0:
            mensaje += f" {contador_error} errores."
        return True, mensaje
    except Exception as e:
        return False, f"Error al procesar el archivo Excel: {str(e)}"

def exportar_reporte_auditoria_completo(ruta_guardado):
    wb = openpyxl.Workbook()
    fuente_header = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    fuente_subtitulo = Font(name="Arial", size=12, bold=True, color="1E293B")
    fuente_datos = Font(name="Arial", size=10)
    relleno_header = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    borde_fino = Border(left=Side(style='thin', color='CBD5E1'), right=Side(style='thin', color='CBD5E1'), top=Side(style='thin', color='CBD5E1'), bottom=Side(style='thin', color='CBD5E1'))
    
    # PESTAÑA 1
    ws_pedidos = wb.active
    ws_pedidos.title = "Resumen de Pedidos"
    headers_pedidos = ["N° Registro", "Oficina Destino", "Fecha / Hora", "Observaciones / Retira", "Cant. Ítems Diferentes"]
    ws_pedidos.append(headers_pedidos)
    for col_idx in range(1, 6):
        celda = ws_pedidos.cell(row=1, column=col_idx)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center")
    pedidos = obtener_historial_pedidos()
    for fila_idx, ped in enumerate(pedidos, start=2):
        ws_pedidos.append(list(ped))
        for col_idx in range(1, 6):
            celda = ws_pedidos.cell(row=fila_idx, column=col_idx)
            celda.font = fuente_datos
            celda.border = borde_fino
            if col_idx in (1, 3, 5): celda.alignment = Alignment(horizontal="center")

    # PESTAÑA 2
    ws_detalles = wb.create_sheet(title="Desglose de Consumos")
    headers_detalles = ["N° Registro", "Oficina Destino", "Código Insumo", "Descripción / Producto", "Cantidad Entregada", "Costo U. ($)", "Subtotal ($)"]
    ws_detalles.append(headers_detalles)
    for col_idx in range(1, 8):
        celda = ws_detalles.cell(row=1, column=col_idx)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center")
    fila_actual_detalle = 2
    for ped in pedidos:
        pedido_id, oficina_nombre = ped[0], ped[1]
        articulos = obtener_detalles_pedido_especifico(pedido_id)
        for art in articulos:
            ws_detalles.cell(row=fila_actual_detalle, column=1, value=pedido_id)
            ws_detalles.cell(row=fila_actual_detalle, column=2, value=oficina_nombre)
            ws_detalles.cell(row=fila_actual_detalle, column=3, value=str(art[0]))
            ws_detalles.cell(row=fila_actual_detalle, column=4, value=str(art[1]))
            ws_detalles.cell(row=fila_actual_detalle, column=5, value=int(art[2]))
            ws_detalles.cell(row=fila_actual_detalle, column=6, value=float(art[3]))
            ws_detalles.cell(row=fila_actual_detalle, column=7, value=f"=E{fila_actual_detalle}*F{fila_actual_detalle}")
            for col_idx in range(1, 8):
                celda = ws_detalles.cell(row=fila_actual_detalle, column=col_idx)
                celda.font = fuente_datos
                celda.border = borde_fino
                if col_idx in (1, 3, 5): celda.alignment = Alignment(horizontal="center")
                elif col_idx in (6, 7):
                    celda.number_format = '"$"#,##0.00'
                    celda.alignment = Alignment(horizontal="right")
            fila_actual_detalle += 1

    # PESTAÑA 3
    ws_stats = wb.create_sheet(title="Estadísticas y Consumos")
    ws_stats.cell(row=1, column=1, value="CONTRALOR DE CANTIDADES ENTREGADAS POR MES").font = fuente_subtitulo
    headers_stats_prod = ["Período Mensual", "Descripción del Insumo", "Cantidad Total Despachada"]
    ws_stats.append(headers_stats_prod)
    for col_idx in range(1, 4):
        celda = ws_stats.cell(row=2, column=col_idx)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center")
    prod_mes = obtener_consumo_productos_por_mes()
    fila_actual = 3
    for registro in prod_mes:
        ws_stats.append(list(registro))
        for col_idx in range(1, 4):
            celda = ws_stats.cell(row=fila_actual, column=col_idx)
            celda.font = fuente_datos
            celda.border = borde_fino
            if col_idx in (1, 3): celda.alignment = Alignment(horizontal="center")
        fila_actual += 1
        
    fila_actual += 2
    ws_stats.cell(row=fila_actual, column=1, value="CONTRALOR DE PRESUPUESTO ABSORBIDO ($) POR OFICINA").font = fuente_subtitulo
    fila_actual += 1
    headers_stats_gasto = ["Período Mensual", "Oficina / Área Receptora", "Gasto Total Consolidado ($)"]
    for col_idx, text in enumerate(headers_stats_gasto, start=1):
        celda = ws_stats.cell(row=fila_actual, column=col_idx, value=text)
        celda.font = fuente_header
        celda.fill = relleno_header
        celda.alignment = Alignment(horizontal="center")
    
    gasto_mes = obtener_gasto_oficinas_por_mes()
    fila_actual += 1
    for registro in gasto_mes:
        ws_stats.cell(row=fila_actual, column=1, value=str(registro[0])).alignment = Alignment(horizontal="center")
        ws_stats.cell(row=fila_actual, column=2, value=str(registro[1]))
        celda_gasto = ws_stats.cell(row=fila_actual, column=3, value=float(registro[2]))
        celda_gasto.number_format = '"$"#,##0.00'
        celda_gasto.alignment = Alignment(horizontal="right")
        for col_idx in range(1, 4):
            ws_stats.cell(row=fila_actual, column=col_idx).font = fuente_datos
            ws_stats.cell(row=fila_actual, column=col_idx).border = borde_fino
        fila_actual += 1

    for ws in [ws_pedidos, ws_detalles, ws_stats]:
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            col_letter = openpyxl.utils.get_column_letter(col[0].column)
            ws.column_dimensions[col_letter].width = max(max_len + 4, 15)

    wb.save(ruta_guardado)
    return True, "Reporte analítico generado con éxito."
