# mod_reservas.py
import streamlit as st
import pandas as pd
from database import run_query, execute_query
import datetime

def show():
    # --- Todo el código de la página va aquí adentro ---
    st.header("Visualización de Reservas")

    # Filtros
    col1, col2 = st.columns(2)
    fecha_filtro = col1.date_input("Ver reservas para la fecha:", datetime.date.today())
    solo_futuras = col2.checkbox("✅ Mostrar solo reservas futuras", value=True)

    # Lógica de la consulta SQL
    if solo_futuras:
        # Si la casilla está marcada, muestra solo las de hoy que aún no han pasado
        st.info("Mostrando reservas futuras para hoy.")
        query_reservas = """
        SELECT r.id, c.nombre as cliente, ca.nombre_cancha, r.fecha_hora_inicio, r.fecha_hora_fin
        FROM reservas r
        JOIN clientes c ON r.cliente_id = c.id
        JOIN canchas ca ON r.cancha_id = ca.id
        WHERE r.fecha_hora_inicio >= datetime('now', 'localtime')
        ORDER BY r.fecha_hora_inicio;
        """
        reservas_df = run_query(query_reservas)
    else:
        # Si no, muestra todas las del día seleccionado
        st.info(f"Mostrando todas las reservas para el día {fecha_filtro.strftime('%d-%m-%Y')}.")
        query_reservas = """
        SELECT r.id, c.nombre as cliente, ca.nombre_cancha, r.fecha_hora_inicio, r.fecha_hora_fin
        FROM reservas r
        JOIN clientes c ON r.cliente_id = c.id
        JOIN canchas ca ON r.cancha_id = ca.id
        WHERE date(r.fecha_hora_inicio) = :fecha
        ORDER BY r.fecha_hora_inicio;
        """
        reservas_df = run_query(query_reservas, {"fecha": fecha_filtro})

    # Mostrar los resultados
    if reservas_df.empty:
        st.warning("No hay reservas que coincidan con los filtros seleccionados.")
    else:
        st.dataframe(reservas_df, use_container_width=True)