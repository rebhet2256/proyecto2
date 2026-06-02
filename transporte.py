import pulp
import pandas as pd

def resolver_modelo_transporte(df_almacenes, df_clientes, df_costos):
    # Preparar datos
    almacenes = df_almacenes['Almacén'].tolist()
    oferta = dict(zip(almacenes, df_almacenes['Oferta'].tolist()))
    
    clientes = df_clientes['Cliente'].tolist()
    demanda = dict(zip(clientes, df_clientes['Demanda'].tolist()))
    
    costos = {}
    for i in almacenes:
        costos[i] = {}
        for j in clientes:
            costos[i][j] = float(df_costos.at[i, j])
            
    # Crear el problema
    prob = pulp.LpProblem("Distribucion_Huevos_EggRoute", pulp.LpMinimize)
    
    # Variables de decisión (Rutas)
    rutas = [(i, j) for i in almacenes for j in clientes]
    x = pulp.LpVariable.dicts("Ruta", (almacenes, clientes), lowBound=0, cat='Continuous')
    
    # Función Objetivo
    prob += pulp.lpSum([x[i][j] * costos[i][j] for (i, j) in rutas]), "Costo_Total_Transporte"
    
    # Restricciones de Oferta (<=)
    for i in almacenes:
        prob += pulp.lpSum([x[i][j] for j in clientes]) <= oferta[i], f"Oferta_{i}"
        
    # Restricciones de Demanda (==)
    for j in clientes:
        prob += pulp.lpSum([x[i][j] for i in almacenes]) == demanda[j], f"Demanda_{j}"
        
    # Resolver
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    
    # Extraer resultados
    estado = pulp.LpStatus[prob.status]
    costo_minimo = pulp.value(prob.objective)
    
    resultados_rutas = []
    if estado == 'Optimal':
        for i in almacenes:
            for j in clientes:
                cantidad = x[i][j].varValue
                if cantidad > 0:
                    resultados_rutas.append({
                        'Almacén': i,
                        'Cliente': j,
                        'Cantidad': cantidad,
                        'Costo Unitario': costos[i][j],
                        'Costo Ruta': cantidad * costos[i][j]
                    })
                    
    df_resultados = pd.DataFrame(resultados_rutas)
    
    return estado, costo_minimo, df_resultados