import sys
import os

# Adiciona a pasta raiz ao sistema de busca do Python para encontrar o data_manager
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import json
from datetime import datetime
from data_manager import get_trip_data, save_event
from pulp import LpProblem, LpMinimize, LpVariable, lpSum, LpBinary, value

# --- FUNÇÃO DO SOLVER (MILP) ---
def solve_trip_ui(data, alpha, beta, max_car_dist):
    prob = LpProblem("Otimizacao_Logistica_Copa", LpMinimize)

    # 1. Variáveis de Transporte (Trechos/Segments)
    # Filtro de 800km aplicado conforme áudio 2
    lista_trechos = data['voos'] + [c for c in data['carros'] if c['distancia_km'] <= max_car_dist]
    x = [LpVariable(f"trecho_{i}", cat=LpBinary) for i in range(len(lista_trechos))]

    # 2. Variáveis de Hospedagem (Hotéis)
    lista_hoteis = data['hoteis']
    y = [LpVariable(f"hotel_{j}", cat=LpBinary) for j in range(len(lista_hoteis))]

    # 3. Função Objetivo (Otimização Multiobjetivo)
    # Minimiza Custo (Dinheiro) e Tempo (Horas) com pesos Alpha e Beta
    custo_transporte = lpSum([x[i] * lista_trechos[i].get('preco', lista_trechos[i].get('custo_total')) for i in range(len(lista_trechos))])
    custo_hotel = lpSum([y[j] * lista_hoteis[j]['preco_noite'] for j in range(len(lista_hoteis))])
    tempo_transporte = lpSum([x[i] * lista_trechos[i]['duracao_h'] for i in range(len(lista_trechos))])
    
    prob += alpha * (custo_transporte + custo_hotel) + (beta * tempo_transporte)

    # 4. Restrições de Fluxo e Continuidade
    cidades = set([t['origem'] for t in lista_trechos] + [t['destino'] for t in lista_trechos])
    for cidade in cidades:
        if cidade != "GYN": # Goiânia como ponto de partida fixo
             prob += lpSum([x[i] for i, t in enumerate(lista_trechos) if t['destino'] == cidade]) >= \
                     lpSum([x[i] for i, t in enumerate(lista_trechos) if t['origem'] == cidade])

    # 5. Garantia de Presença em Eventos (RF05)
    for evento in data['eventos_fixos']:
        presenca = [x[i] for i, t in enumerate(lista_trechos) if t['destino'] == evento['cidade'] and t['data'] <= evento['data']]
        # Se não houver voos no banco que cheguem antes do jogo, esta restrição torna o problema inviável
        prob += lpSum(presenca) >= 1

    # 6. Lógica de Estadia (Hotel necessário entre deslocamentos)
    for j, h in enumerate(lista_hoteis):
        for evento in data['eventos_fixos']:
            if h['cidade'] == evento['cidade'] and h['data'] < evento['data']:
                chegada_antes = lpSum([x[i] for i, t in enumerate(lista_trechos) if t['destino'] == h['cidade'] and t['data'] <= h['data']])
                prob += y[j] >= chegada_antes

    prob.solve()
    return prob, lista_trechos, x, lista_hoteis, y

# --- INTERFACE STREAMLIT ---
st.set_page_config(page_title="Trip Optimizer - Copa 2026", layout="wide")

st.title("⚽ Otimizador de Itinerários - Copa do Mundo 2026")
st.markdown("Sistema inteligente para planejamento de viagens logísticas.")

# Painel Lateral: Planejamento
st.sidebar.header("📍 Planejamento de Eventos")
cidade_jogo = st.sidebar.selectbox("Cidade do Jogo", ["ATL", "MSY", "CHC"])
data_jogo = st.sidebar.date_input("Data do Jogo", datetime(2026, 7, 10))

if st.sidebar.button("Adicionar Jogo ao Roteiro"):
    save_event(cidade_jogo, str(data_jogo), "Jogo da Copa")
    st.sidebar.success(f"Evento em {cidade_jogo} cadastrado!")

# Painel Lateral: Configurações Técnicas
st.sidebar.header("⚙️ Parâmetros de Otimização")
alpha = st.sidebar.slider("Peso para Custo (Alpha)", 0.0, 2.0, 1.0, 0.1)
beta = st.sidebar.slider("Peso para Tempo/Conforto (Beta)", 0, 200, 50, 10)
max_dist = st.sidebar.number_input("Distância Máxima para Carro (km)", value=800)

# Botão Principal
if st.button('Otimizar Viagem'):
    with st.spinner('Acionando crawler e processando modelos matemáticos...'):
        # RF01/RF07: Busca dados reais ou usa cache
        data = get_trip_data("GYN", "ATL", "2026-07-08") 
    
    # Executa o solver MILP
    status, trechos, variaveis, lista_hoteis, variaveis_hotel = solve_trip_ui(data, alpha, beta, max_dist)    
    
    # Tratamento de Resultados (RF06/Métricas de Sucesso)
    if status.status == 1:
        obj_val = value(status.objective)
        
        # Proteção contra Score 0 (Problema sem variáveis selecionadas)
        if obj_val > 0:
            st.success(f"Itinerário Ótimo Encontrado! (Score Z: {obj_val:.2f})")
            
            col1, col2 = st.columns(2)
            itinerario_formatado = []
            c_total, t_total = 0, 0
            
            # Processamento de Transportes
            for i in range(len(trechos)):
                if value(variaveis[i]) == 1:
                    t = trechos[i]
                    tipo = "✈️ Voo" if 'preco' in t else "🚗 Carro"
                    custo_v = t.get('preco', t.get('custo_total'))
                    
                    itinerario_formatado.append({
                        "Tipo": tipo, "Origem": t['origem'], "Destino": t['destino'],
                        "Data": t['data'], "Custo ($)": custo_v, "Duração (h)": t['duracao_h']
                    })
                    c_total += custo_v
                    t_total += t['duracao_h']

            # Processamento de Hospedagens
            hoteis_escolhidos = []
            for j in range(len(lista_hoteis)):
                if value(variaveis_hotel[j]) == 1:
                    h = lista_hoteis[j]
                    hoteis_escolhidos.append({
                        "Cidade": h['cidade'], "Data": h['data'], "Preço Noite": f"${h['preco_noite']}"
                    })
                    c_total += h['preco_noite']

            # Exibição de Métricas
            col1.metric("Custo Total (Viagem + Hotel)", f"${c_total}")
            col2.metric("Tempo Total em Trânsito", f"{t_total}h")
            
            st.subheader("📋 Detalhes do Transporte")
            st.table(itinerario_formatado)

            st.subheader("🏨 Hospedagens Necessárias")
            if hoteis_escolhidos:
                st.table(hoteis_escolhidos)
            else:
                st.info("Nenhuma hospedagem adicional necessária para este itinerário.")
        else:
            st.warning("O Solver retornou custo zero. Verifique se existem trechos que atendem às datas dos eventos.")
    else:
        st.error("Inviável: Não há voos/carros no banco que permitam chegar à cidade do jogo na data desejada.")