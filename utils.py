import streamlit as st
import pandas as pd

def init_session_state():
    # Datos iniciales: Almacenes (La Paz / El Alto)
    if 'df_almacenes' not in st.session_state:
        st.session_state.df_almacenes = pd.DataFrame({
            'Almacén': ['El Alto', 'La Paz'],
            'Oferta': [3000, 2500]
        })
    
    # Datos iniciales: Clientes
    if 'df_clientes' not in st.session_state:
        st.session_state.df_clientes = pd.DataFrame({
            'Cliente': ['Mercado Rodríguez', 'Villa Dolores', 'Mercado 16 de Julio', 'Hipermaxi', 'Ketal'],
            'Demanda': [1200, 1500, 1000, 800, 1000]
        })
        
    # Datos iniciales: Matriz de Costos
    if 'df_costos' not in st.session_state:
        st.session_state.df_costos = pd.DataFrame({
            'Mercado Rodríguez': [1.5, 0.8],
            'Villa Dolores': [1.0, 1.8],
            'Mercado 16 de Julio': [0.5, 2.5],
            'Hipermaxi': [2.0, 1.0],
            'Ketal': [1.2, 1.5]
        }, index=['El Alto', 'La Paz'])

def load_css():
    try:
        with open("styles.css", "r") as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass