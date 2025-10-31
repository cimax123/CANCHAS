# mod_pos.py
import streamlit as st
import pandas as pd
from database import run_query, execute_query

def show():
    """Muestra la página del Punto de Venta."""
    st.title("Punto de Venta (POS)")

    # --- Inicializar carrito en session_state ---
    if 'cart' not in st.session_state:
        st.session_state.cart = []

    # --- Selección de Cliente ---
    st.header("1. Seleccionar Cliente")
    clientes_df = run_query("SELECT id, nombre FROM clientes ORDER BY nombre")
    cliente_dict = pd.Series(clientes_df.id.values, index=clientes_df.nombre).to_dict()
    
    selected_cliente_name = st.selectbox(
        "Buscar cliente:",
        options=list(cliente_dict.keys()),
        index=0  # 'Cliente General' por defecto
    )
    selected_cliente_id = cliente_dict[selected_cliente_name]
    st.info(f"Venta para: **{selected_cliente_name}** (ID: {selected_cliente_id})")

    st.divider()
    
    # --- Columnas para Catálogo y Carrito ---
    col1, col2 = st.columns([3, 2])

    with col1:
        st.header("2. Catálogo de Productos")
        productos_df = run_query("SELECT id, nombre_producto, precio, stock FROM productos WHERE stock > 0 ORDER BY nombre_producto")
        
        for index, row in productos_df.iterrows():
            prod_col1, prod_col2 = st.columns([3,1])
            prod_col1.write(f"**{row['nombre_producto']}** - ${row['precio']:,.0f}")
            if prod_col2.button("➕ Añadir", key=f"add_{row['id']}"):
                # Añadir producto al carrito
                item_in_cart = next((item for item in st.session_state.cart if item["id"] == row["id"]), None)

                # Chequear el stock ANTES de añadir
                if item_in_cart and item_in_cart["cantidad"] >= row["stock"]:
                    st.warning(f"No hay más stock disponible para {row['nombre_producto']}.")
                else:
                    if item_in_cart:
                        item_in_cart["cantidad"] += 1
                    else:
                        st.session_state.cart.append({"id": row['id'], "nombre": row['nombre_producto'], "precio": row['precio'], "cantidad": 1})
                    st.rerun()

    with col2:
        st.header("3. Carrito de Compra")
        
        if not st.session_state.cart:
            st.warning("El carrito está vacío.")
        else:
            total_venta = 0
            for i, item in enumerate(st.session_state.cart):
                total_item = item["precio"] * item["cantidad"]
                total_venta += total_item
                
                cart_col1, cart_col2, cart_col3 = st.columns([3, 1, 1])
                cart_col1.write(f"{item['nombre']} (x{item['cantidad']})")
                cart_col2.write(f"${total_item:,.0f}")
                if cart_col3.button("🗑️", key=f"del_{i}"):
                    st.session_state.cart.pop(i)
                    st.rerun()

            st.divider()
            st.subheader(f"Total: ${total_venta:,.0f}")

            if st.button("Finalizar Venta", type="primary", use_container_width=True):
                try:
                    # 1. Insertar la venta principal
                    query_venta = "INSERT INTO ventas_pos (cliente_id, total_venta) VALUES (:cliente_id, :total)"
                    execute_query(query_venta, {"cliente_id": selected_cliente_id, "total": total_venta})
                    
                    # 2. Obtener el ID de la última venta
                    venta_id = run_query("SELECT last_insert_rowid() as id;").iloc[0]['id']

                    # 3. Insertar cada item del carrito en detalle_ventas y actualizar stock
                    for item in st.session_state.cart:
                        query_detalle = "INSERT INTO detalle_ventas_pos (venta_id, producto_id, cantidad, precio_unitario_venta) VALUES (:vid, :pid, :cant, :precio)"
                        execute_query(query_detalle, {"vid": venta_id, "pid": item['id'], "cant": item['cantidad'], "precio": item['precio']})
                        
                        query_stock = "UPDATE productos SET stock = stock - :cantidad WHERE id = :pid"
                        execute_query(query_stock, {"cantidad": item['cantidad'], "pid": item['id']})

                    st.success(f"Venta #{venta_id} registrada con éxito!")
                    st.balloons()
                    st.session_state.cart = [] # Limpiar carrito
                    st.rerun()

                except Exception as e:
                    st.error(f"Error al registrar la venta: {e}")