import json
from pulp import LpProblem, LpMinimize, LpVariable, lpSum, LpBinary, value

def solve_trip(data_path):
    # 1. Carregar dados do arquivo JSON
    try:
        with open(data_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Erro: Arquivo {data_path} não encontrado.")
        return

    # Criar o modelo de otimização
    prob = LpProblem("Otimizacao_Logistica_Copa", LpMinimize)

    # 2. Pesos de Sensibilidade (RF03/RF04)
    # Alpha: peso do dinheiro | Beta: peso do tempo/conforto
    alpha = 1.0  
    beta = 50.0 

    # 3. Definir a Lista de Trechos (Filtro de 800km para carros embutido)
    # Unimos voos e carros em uma única lista de opções
    lista_trechos = data['voos'] + [c for c in data['carros'] if c['distancia_km'] <= 800]
    
    # Criar variáveis binárias x_i para cada trecho disponível
    # x[i] = 1 se o trecho for escolhido, 0 caso contrário
    x = [LpVariable(f"trecho_{i}", cat=LpBinary) for i in range(len(lista_trechos))]

    # 4. Função Objetivo: Minimizar (Custo total + Tempo total ponderado)
    custo_total = lpSum([x[i] * lista_trechos[i].get('preco', lista_trechos[i].get('custo_total')) for i in range(len(lista_trechos))])
    tempo_total = lpSum([x[i] * lista_trechos[i]['duracao_h'] for i in range(len(lista_trechos))])
    
    prob += (alpha * custo_total) + (beta * tempo_total)

    # 5. Restrições de Fluxo (Garantir que a viagem tenha lógica)
    cidades = set([t['origem'] for t in lista_trechos] + [t['destino'] for t in lista_trechos])
    
    for cidade in cidades:
        chegadas = [x[i] for i, t in enumerate(lista_trechos) if t['destino'] == cidade]
        partidas = [x[i] for i, t in enumerate(lista_trechos) if t['origem'] == cidade]
        
        # Regra de Conservação: Se entrei numa cidade (exceto a de origem), devo sair dela
        # Isso evita que o modelo "teleporte" o viajante
        if cidade != "GYN": # GYN é assumida como o ponto de partida inicial
             prob += lpSum(chegadas) >= lpSum(partidas)

    # 6. Garantia de Presença nos Eventos (RF05)
    for evento in data['eventos_fixos']:
        # Deve haver pelo menos um trecho que chegue na cidade do evento na data correta
        presenca = [x[i] for i, t in enumerate(lista_trechos) if t['destino'] == evento['cidade'] and t['data'] <= evento['data']]
        prob += lpSum(presenca) >= 1, f"Evento_{evento['cidade']}_{evento['data']}"

    # 7. Resolver o modelo matemático
    prob.solve()

    # 8. Exibição dos Resultados (RF06)
    if prob.status == 1:
        print(f"--- SOLUÇÃO ÓTIMA ENCONTRADA ---")
        print(f"Valor da Função Objetivo (Z): {value(prob.objective):.2f}\n")
        
        print("ITINERÁRIO DETALHADO:")
        for i in range(len(lista_trechos)):
            if value(x[i]) == 1:
                t = lista_trechos[i]
                modal = "Voo" if 'preco' in t else "Carro"
                custo_t = t.get('preco', t.get('custo_total'))
                print(f"[{modal}] {t['origem']} -> {t['destino']} | Data: {t['data']} | Custo: ${custo_t} | Tempo: {t['duracao_h']}h")
    else:
        print("Não foi possível encontrar um itinerário válido com os dados fornecidos.")

if __name__ == "__main__":
    solve_trip('data/data.json')