# mod_clientes.py
import streamlit as st
import pandas as pd
from database import run_query, execute_query

def show():
    """Muestra la página de gestión de clientes."""
    st.title("Gestión de Clientes (CRM)")

    # --- Formulario para añadir nuevos clientes ---
    with st.expander("➕ Añadir Nuevo Cliente", expanded=False):
        with st.form("new_client_form", clear_on_submit=True):
            nombre = st.text_input("Nombre Completo*", help="El nombre del cliente es obligatorio.")
            telefono = st.text_input("Teléfono")
            email = st.text_input("Email")
            membresia = st.selectbox("Tipo de Membresía", ["Normal", "VIP", "Socio"])
            
            submitted = st.form_submit_button("Guardar Cliente")
            if submitted:
                if not nombre:
                    st.error("El campo 'Nombre Completo' es obligatorio.")
                else:
                    try:
                        query = "INSERT INTO clientes (nombre, telefono, email, tipo_membresia) VALUES (:nombre, :telefono, :email, :tipo_membresia)"
                        params = {"nombre": nombre, "telefono": telefono, "email": email, "tipo_membresia": membresia}
                        execute_query(query, params)
                        st.success(f"Cliente '{nombre}' añadido con éxito!")
                    except Exception as e:
                        st.error(f"No se pudo añadir el cliente. Error: {e}")

    st.divider()

    # --- Visualización y edición de clientes existentes ---
    st.header("Lista de Clientes")
    
    try:
        clientes_df = run_query("SELECT id, nombre, telefono, email, fecha_registro, tipo_membresia FROM clientes")
        if clientes_df.empty:
            st.warning("No hay clientes registrados.")
        else:
            # st.data_editor permite editar la tabla directamente
            edited_df = st.data_editor(
                clientes_df,
                key="edit_clientes",
                num_rows="dynamic", # Permite añadir y borrar filas
                use_container_width=True
            )
            
            # Aquí iría la lógica para detectar cambios y actualizar la BD.
            # Nota: la lógica de "sincronización" completa puede ser compleja.
            # Por simplicidad, este ejemplo no guarda los cambios automáticamente.
            # Para un sistema real, se necesitaría un botón "Guardar Cambios"
            # que compare `clientes_df` con `edited_df`.
            
    except Exception as e:
        st.error(f"No se pudo cargar la lista de clientes. Error: {e}")