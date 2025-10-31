# database.py (Versión Corregida)
import os
import pandas as pd
from sqlalchemy import create_engine, text, inspect

DB_FILENAME = "club_database.db"
DB_PATH = os.path.join(os.path.dirname(__file__), DB_FILENAME)
ENGINE = create_engine(f"sqlite:///{DB_PATH}")

def initialize_database():
    """Crea la base de datos y las tablas si no existen."""
    if not os.path.exists(DB_PATH):
        print("INICIANDO: Creando la base de datos y las tablas...")
        with ENGINE.connect() as connection:
            # Crear tabla de clientes
            connection.execute(text("""
            CREATE TABLE clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                telefono TEXT,
                email TEXT UNIQUE,
                fecha_registro DATE DEFAULT CURRENT_DATE,
                tipo_membresia TEXT DEFAULT 'Normal'
            );
            """))
            # Crear tabla de productos
            connection.execute(text("""
            CREATE TABLE productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_producto TEXT NOT NULL UNIQUE,
                precio REAL NOT NULL,
                stock INTEGER DEFAULT 0,
                categoria TEXT
            );
            """))
            # Crear tabla de canchas
            connection.execute(text("""
            CREATE TABLE canchas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_cancha TEXT NOT NULL UNIQUE,
                tipo TEXT NOT NULL CHECK(tipo IN ('Tenis', 'Padel'))
            );
            """))
            # Crear tabla de reservas
            connection.execute(text("""
            CREATE TABLE reservas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                cancha_id INTEGER,
                fecha_hora_inicio DATETIME NOT NULL,
                fecha_hora_fin DATETIME NOT NULL,
                monto_pagado REAL,
                estado TEXT DEFAULT 'Confirmada',
                FOREIGN KEY (cliente_id) REFERENCES clientes(id),
                FOREIGN KEY (cancha_id) REFERENCES canchas(id)
            );
            """))
            # Crear tabla de ventas POS
            connection.execute(text("""
            CREATE TABLE ventas_pos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER,
                fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
                total_venta REAL,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            );
            """))
            # Crear tabla de detalle de ventas
            connection.execute(text("""
            CREATE TABLE detalle_ventas_pos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venta_id INTEGER,
                producto_id INTEGER,
                cantidad INTEGER,
                precio_unitario_venta REAL,
                FOREIGN KEY (venta_id) REFERENCES ventas_pos(id),
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            );
            """))
            
            # --- Insertar Datos de Ejemplo ---
            connection.execute(text("INSERT INTO canchas (nombre_cancha, tipo) VALUES ('Tenis 1', 'Tenis'), ('Tenis 2', 'Tenis'), ('Tenis 3', 'Tenis'), ('Padel 1', 'Padel'), ('Padel 2', 'Padel'), ('Padel 3', 'Padel');"))
            connection.execute(text("INSERT INTO productos (nombre_producto, precio, stock, categoria) VALUES ('Agua Mineral 500ml', 1000, 50, 'Bebida'), ('Bebida Isotónica', 1500, 40, 'Bebida'), ('Tubo de Pelotas Tenis', 8000, 20, 'Accesorios'), ('Tubo de Pelotas Padel', 7500, 20, 'Accesorios'), ('Café Express', 1200, 100, 'Cafetería');"))
            connection.execute(text("INSERT INTO clientes (nombre, telefono, email, tipo_membresia) VALUES ('Cliente General', 'N/A', 'general@club.com', 'Normal');"))
            
            connection.commit()
        print("TERMINADO: Base de datos y tablas creadas con éxito.")

def check_db_initialized():
    """Verifica si la base de datos ya fue creada."""
    inspector = inspect(ENGINE)
    return 'clientes' in inspector.get_table_names()

def run_query(query, params=None):
    """Ejecuta una consulta y devuelve el resultado como DataFrame."""
    with ENGINE.connect() as connection:
        return pd.read_sql(text(query), connection, params=params)

def execute_query(query, params=None):
    """Ejecuta una consulta de modificación (INSERT, UPDATE, DELETE)."""
    with ENGINE.connect() as connection:
        connection.execute(text(query), params or {})
        connection.commit()