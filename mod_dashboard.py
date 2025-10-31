# mod_dashboard.py (Versión con Exportación a Excel)
import streamlit as st
import pandas as pd
from database import run_query
import plotly.express as px
import io # Necesario para manejar el archivo en memoria

def export_to_excel():
    """
    Prepara un archivo Excel con varias pestañas (hojas)
    conteniendo los datos de la base de datos.
    """
    # 1. Leer todas las tablas que queremos exportar
    clientes_df = run_query("SELECT * FROM clientes")
    productos_df = run_query("SELECT * FROM productos")
    reservas_df = run_query("SELECT * FROM reservas")
    
    # 2. Para las ventas, es útil unir las tablas para tener un reporte completo
    ventas_query = """
    SELECT
        v.id as venta_id,
        v.fecha_hora,
        c.nombre as nombre_cliente,
        p.nombre_producto,
        dv.cantidad,
        dv.precio_unitario_venta,
        (dv.cantidad * dv.precio_unitario_venta) as subtotal,
        v.metodo_pago
    FROM ventas_pos v
    JOIN detalle_ventas_pos dv ON v.id = dv.venta_id
    JOIN clientes c ON v.cliente_id = c.id
    JOIN productos p ON dv.producto_id = p.id
    ORDER BY v.fecha_hora DESC;
    """
    ventas_completas_df = run_query(ventas_query)

    # 3. Crear un archivo Excel en memoria
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Escribir cada DataFrame en una hoja diferente
        ventas_completas_df.to_excel(writer, sheet_name='Ventas', index=False)
        clientes_df.to_excel(writer, sheet_name='Clientes', index=False)
        reservas_df.to_excel(writer, sheet_name='Reservas', index=False)
        productos_df.to_excel(writer, sheet_name='Productos', index=False)
    
    # Mover el "cursor" al principio del archivo en memoria
    output.seek(0)
    return output


def show():
    """Muestra la página del dashboard estratégico."""
    st.title("📊 Dashboard Estratégico")

    # --- El resto del dashboard (métricas y gráficos) se mantiene igual ---
    # (Aquí va todo el código de las métricas y los gráficos que ya tenías)
    st.header("Métricas Clave")
    # ... (código de st.columns con st.markdown de las tarjetas) ...
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        # ... (código del gráfico de productos) ...
        pass # Reemplaza 'pass' con tu código de gráfico
    with col2:
        # ... (código del gráfico de canchas) ...
        pass # Reemplaza 'pass' con tu código de gráfico
    
    # --- AÑADIR SECCIÓN DE EXPORTACIÓN ---
    st.divider()
    st.header("⬇️ Exportar Datos")
    st.write("Genera un reporte completo en formato Excel con todos los datos del sistema.")

    # El botón prepara el archivo en memoria y lo guarda en el estado de la sesión
    if st.button("Preparar archivo de Excel para descarga"):
        excel_data = export_to_excel()
        st.session_state['excel_export_data'] = excel_data

    # Si el archivo está preparado, muestra el botón de descarga
    if 'excel_export_data' in st.session_state:
        st.download_button(
            label="📥 Descargar Excel",
            data=st.session_state['excel_export_data'],
            file_name="reporte_club_tenis.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )