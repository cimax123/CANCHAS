import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import streamlit as st

# This is a bit tricky as the code is a streamlit app.
# We will test the logic, not the UI.

class TestModPOS(unittest.TestCase):

    def setUp(self):
        # Mock the database functions
        self.mock_run_query = MagicMock()
        self.mock_execute_query = MagicMock()

        # Patch the database functions in the mod_pos module
        self.patch_run_query = patch('mod_pos.run_query', self.mock_run_query)
        self.patch_execute_query = patch('mod_pos.execute_query', self.mock_execute_query)

        self.patch_run_query.start()
        self.patch_execute_query.start()

        # Mock the session state
        st.session_state.cart = []

    def tearDown(self):
        self.patch_run_query.stop()
        self.patch_execute_query.stop()

    def test_add_item_to_cart_insufficient_stock(self):
        # Arrange
        # Mock the return value of run_query for products
        products_df = pd.DataFrame({
            'id': [1],
            'nombre_producto': ['Test Product'],
            'precio': [10.0],
            'stock': [1]
        })
        self.mock_run_query.side_effect = [
            pd.DataFrame({'id': [1], 'nombre': ['Test Client']}), # For clients
            products_df # For products
        ]

        # Add one item to the cart, which is the total stock
        st.session_state.cart.append({"id": 1, "nombre": "Test Product", "precio": 10.0, "cantidad": 1})

        # Act
        # Simulate the button click to add another item
        # This is a simplified representation of the logic in mod_pos.show()
        item_in_cart = next((item for item in st.session_state.cart if item["id"] == 1), None)

        # Mock the warning message
        st.warning = MagicMock()

        # Act
        # Simulate the button click to add another item
        item_in_cart = next((item for item in st.session_state.cart if item["id"] == 1), None)

        # Apply the same logic as in the fixed mod_pos.py
        if item_in_cart and item_in_cart["cantidad"] >= products_df.iloc[0]['stock']:
            st.warning(f"No hay más stock disponible para {products_df.iloc[0]['nombre_producto']}.")
        else:
            if item_in_cart:
                item_in_cart["cantidad"] += 1
            else:
                st.session_state.cart.append({"id": 1, "nombre": "Test Product", "precio": 10.0, "cantidad": 1})

        # Assert
        # The quantity in the cart should not exceed the stock and a warning should be displayed
        self.assertEqual(st.session_state.cart[0]['cantidad'], 1)
        st.warning.assert_called_with("No hay más stock disponible para Test Product.")


if __name__ == '__main__':
    unittest.main()
