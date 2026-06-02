import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils import init_session_state, load_css
from transporte import resolver_modelo_transporte

st.set_page_config(page_title="EGGROUTE - Optimización", page_icon="🥚", layout="wide")

# Inicializar sesión y CSS
init_session_state()
load_css()

# Menú Lateral
st.sidebar.title("EGGROUTE 🥚")
st.sidebar.markdown("Sistema de Optimización Logística")
menu = st.sidebar.radio(
    "Navegación",
    ["⌂ Inicio", "◫ Almacenes", "◧ Clientes", "⇄ Costos de Transporte", "⚙ Optimización", "◨ Resultados", "ⓘ Acerca del Proyecto"]
)

# ----------------- INICIO -----------------
if menu == "⌂ Inicio":
    st.title("EGGROUTE: Sistema de Distribución de Huevos")
    st.markdown("""
    ### Objetivo del Sistema
    Determinar la distribución óptima de cajas de huevos desde los almacenes (La Paz y El Alto) hacia diversos mercados y clientes, minimizando el costo total de transporte mediante Programación Lineal.
    
    **Beneficios:**
    * ✅ Reducción de costos operativos.
    * ✅ Asignación eficiente de inventario.
    * ✅ Satisfacción garantizada de la demanda.
    * ✅ Toma de decisiones basada en datos matemáticos.
    """)

# ----------------- ALMACENES -----------------
elif menu == "◫ Almacenes":
    st.header("Gestión de Almacenes (Oferta)")
    st.info("Edita la tabla inferior para agregar o modificar almacenes y su oferta en cajas.")
    
    edited_df = st.data_editor(st.session_state.df_almacenes, num_rows="dynamic", use_container_width=True)
    st.session_state.df_almacenes = edited_df

# ----------------- CLIENTES -----------------
elif menu == "◧ Clientes":
    st.header("Gestión de Clientes (Demanda)")
    st.info("Edita la tabla inferior para registrar la demanda requerida por cada mercado o cliente.")
    
    edited_df = st.data_editor(st.session_state.df_clientes, num_rows="dynamic", use_container_width=True)
    st.session_state.df_clientes = edited_df

# ----------------- COSTOS DE TRANSPORTE -----------------
elif menu == "⇄ Costos de Transporte":
    st.header("Matriz de Costos de Transporte")
    st.markdown("Cada celda representa el costo de transportar **1 caja** desde el Almacén origen al Cliente destino.")
    
    # Sincronizar índices y columnas con las tablas anteriores
    almacenes = st.session_state.df_almacenes['Almacén'].dropna().tolist()
    clientes = st.session_state.df_clientes['Cliente'].dropna().tolist()
    
    current_costos = st.session_state.df_costos
    new_costos = pd.DataFrame(index=almacenes, columns=clientes)
    
    # Mantener datos anteriores si existen
    for a in almacenes:
        for c in clientes:
            if a in current_costos.index and c in current_costos.columns:
                new_costos.at[a, c] = current_costos.at[a, c]
            else:
                new_costos.at[a, c] = 0.0 # Valor por defecto
                
    new_costos = new_costos.astype(float)
    edited_costos = st.data_editor(new_costos, use_container_width=True)
    st.session_state.df_costos = edited_costos

# ----------------- OPTIMIZACIÓN -----------------
elif menu == "⚙ Optimización":
    st.header("Optimización de Ruta - Modelo Matemático")
    
    st.markdown("""
    **Método utilizado:** Modelo de Transporte (Programación Lineal - Método Simplex vía PuLP)  
    **Objetivo:** Minimizar el costo total de distribución.
    """)
    
    st.latex(r" \text{Minimizar } Z = \sum_{i=1}^{m} \sum_{j=1}^{n} C_{ij} X_{ij} ")
    st.markdown("Sujeto a:")
    st.latex(r" \sum_{j=1}^{n} X_{ij} \leq O_i \quad \forall i \text{ (La cantidad enviada no supera la oferta)}")
    st.latex(r" \sum_{i=1}^{m} X_{ij} = D_j \quad \forall j \text{ (Se satisface toda la demanda)}")
    st.latex(r" X_{ij} \geq 0 \quad \text{ (No negatividad)}")
    
    total_oferta = st.session_state.df_almacenes['Oferta'].sum()
    total_demanda = st.session_state.df_clientes['Demanda'].sum()
    
    if total_demanda > total_oferta:
        st.error(f"⚠ Datos inconsistentes: La Demanda total ({total_demanda}) es mayor a la Oferta total ({total_oferta}). El problema no tiene solución factible.")
    else:
        st.success("✅ Validación correcta. La oferta cubre la demanda requerida.")
        
    if st.button("🚀 Calcular Distribución Óptima", use_container_width=True):
        if total_demanda <= total_oferta:
            with st.spinner("Ejecutando algoritmo Simplex..."):
                estado, costo, df_res = resolver_modelo_transporte(
                    st.session_state.df_almacenes, 
                    st.session_state.df_clientes, 
                    st.session_state.df_costos
                )
                
                st.session_state.estado = estado
                st.session_state.costo = costo
                st.session_state.df_res = df_res
                
                if estado == 'Optimal':
                    st.success("✅ ¡Distribución óptima encontrada! Revisa la pestaña de Resultados.")
                else:
                    st.warning(f"❌ No se encontró solución óptima. Estado: {estado}")

# ----------------- RESULTADOS -----------------
elif menu == "◨ Resultados":
    st.header("Resultados de la Optimización")
    
    if 'estado' in st.session_state and st.session_state.estado == 'Optimal':
        df_res = st.session_state.df_res
        
        # Tarjetas KPI (Usando HTML simulado con las clases CSS)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'<div class="kpi-card success"><div class="kpi-title">Costo Total Mínimo</div><div class="kpi-value">Bs. {st.session_state.costo:,.2f}</div></div>', unsafe_allow_html=True)
        with col2:
            cajas_movidas = df_res['Cantidad'].sum()
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">Oferta Utilizada</div><div class="kpi-value">{cajas_movidas:,.0f} Cajas</div></div>', unsafe_allow_html=True)
        with col3:
            clientes_atendidos = len(df_res['Cliente'].unique())
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">Clientes Atendidos</div><div class="kpi-value">{clientes_atendidos}</div></div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="kpi-card success"><div class="kpi-title">Estado de Solución</div><div class="kpi-value">ÓPTIMO</div></div>', unsafe_allow_html=True)

        st.subheader("PLAN ÓPTIMO DE DISTRIBUCIÓN")
        st.dataframe(df_res[['Almacén', 'Cliente', 'Cantidad']], use_container_width=True)

        st.subheader("Visualizaciones")
        
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            fig1 = px.bar(df_res, x='Cliente', y='Cantidad', color='Almacén', title="Distribución de Cajas por Cliente")
            st.plotly_chart(fig1, use_container_width=True)
            
        with col_g2:
            agrupado_almacen = df_res.groupby('Almacén')['Cantidad'].sum().reset_index()
            fig2 = px.pie(agrupado_almacen, values='Cantidad', names='Almacén', title="Participación de cada Almacén", hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)
            
        st.markdown("### Flujo de Distribución (Sankey Diagram)")
        
        # Generar Sankey
        nodos_fuente = df_res['Almacén'].unique().tolist()
        nodos_destino = df_res['Cliente'].unique().tolist()
        todos_nodos = nodos_fuente + nodos_destino
        
        mapa_nodos = {nodo: i for i, nodo in enumerate(todos_nodos)}
        
        source = [mapa_nodos[row['Almacén']] for idx, row in df_res.iterrows()]
        target = [mapa_nodos[row['Cliente']] for idx, row in df_res.iterrows()]
        value = df_res['Cantidad'].tolist()
        
        fig_sankey = go.Figure(data=[go.Sankey(
            node = dict(pad = 15, thickness = 20, line = dict(color = "black", width = 0.5), label = todos_nodos),
            link = dict(source = source, target = target, value = value)
        )])
        fig_sankey.update_layout(title_text="Mapeo de Almacenes a Clientes", font_size=10)
        st.plotly_chart(fig_sankey, use_container_width=True)
        
    else:
        st.info("ℹ Aún no se ha calculado la optimización. Ve a la pestaña 'Optimización'.")

# ----------------- ACERCA DEL PROYECTO -----------------
elif menu == "ⓘ Acerca del Proyecto":
    st.header("Acerca del Proyecto")
    st.markdown("""
    **Materia:** Investigación Operativa / Ingeniería de Sistemas.
    
    ### Marco Teórico
    * **Modelo de Transporte:** Es una aplicación específica de la programación lineal orientada a encontrar el esquema de distribución de menor costo, desde múltiples puntos de origen (oferta) hacia múltiples puntos de destino (demanda).
    * **Programación Lineal:** Técnica matemática para maximizar o minimizar una función lineal sometida a restricciones lineales.
    * **Método Simplex:** Algoritmo iterativo utilizado para resolver problemas de programación lineal, moviéndose a lo largo de los bordes del polígono de soluciones factibles para encontrar el óptimo.
    
    ### Caso de Estudio
    Distribución de cajas de huevos desde los nodos logísticos en La Paz y El Alto hacia diversos mercados representativos de ambas ciudades. Se asumen costos de transporte proporcionales a las distancias y condiciones de accesibilidad entre las zonas.
    """)