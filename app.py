# app.py (VERSIÓN PARA DEPLOYMENT EN STREAMLIT CLOUD)
import streamlit as st
import mod_clientes
import mod_pos
import mod_reservas
import mod_dashboard
from database import initialize_database

# --- Configuración de la Página ---
st.set_page_config(
    page_title="Gestión Club de Tenis/Padel",
    page_icon="🎾",
    layout="wide"
)

# --- Lógica de Inicialización ---
# Intenta crear la base de datos y las tablas SI NO EXISTEN.
# En Streamlit Cloud, esto usará el archivo 'club_database.db' que subiste.
# Si el archivo no estuviera, los crearía en el sistema efímero.
try:
    initialize_database()
except Exception as e:
    st.error(f"Ocurrió un error al inicializar la base de datos: {e}")
    st.error("La aplicación no puede continuar. Revisa los logs.")
    st.stop()

# --- Barra Lateral de Navegación ---
st.sidebar.title("Navegación")
selection = st.sidebar.radio("Ir a", ["Punto de Venta", "Reservas", "Clientes", "Dashboard Estratégico"])

# --- Cargar el módulo seleccionado ---
if selection == "Punto de Venta":
    mod_pos.show()
elif selection == "Reservas":
    mod_reservas.show()
elif selection == "Clientes":
    mod_clientes.show()
elif selection == "Dashboard Estratégico":
    mod_dashboard.show()