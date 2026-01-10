import json
import os
from datetime import datetime
from crawler.flight_crawler import run_real_crawler

# Caminho para o banco de dados persistente (RF07)
DATA_FILE = 'data/database.json'

def get_trip_data(origem, destino, data_viagem, forcar_crawler=False):
    """
    Gerencia a obtenção de dados: tenta o cache primeiro, 
    depois aciona o crawler se necessário (RF01/RF07).
    """
    # Garante que a pasta data existe
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            banco_dados = json.load(f)
    else:
        # Estrutura inicial do banco caso não exista
        banco_dados = {"voos": [], "carros": [], "hoteis": [], "eventos_fixos": []}

    # RF07: Verifica se já temos voos para essa rota e data no cache
    historico = [v for v in banco_dados['voos'] 
                 if v['origem'] == origem and v['destino'] == destino and v['data'] == data_viagem]

    if historico and not forcar_crawler:
        print(f"📦 [CACHE] Dados encontrados para {origem} -> {destino}")
        return banco_dados
    else:
        # RF01: Busca Dados Reais via Crawler
        print(f"📡 [CRAWLER] Iniciando busca real para {origem} -> {destino} em {data_viagem}...")
        try:
            novos_voos = run_real_crawler(origem, destino, data_viagem)
            
            if novos_voos:
                # Adiciona os novos dados ao histórico existente
                banco_dados['voos'].extend(novos_voos)
                
                # RF07: Persiste no arquivo para evitar requisições redundantes
                with open(DATA_FILE, 'w') as f:
                    json.dump(banco_dados, f, indent=2)
                print(f"✅ [SUCCESS] {len(novos_voos)} novos voos adicionados ao banco.")
            else:
                print("⚠️ [WARNING] Crawler não retornou resultados. Verifique os seletores.")
                
        except Exception as e:
            print(f"❌ [ERROR] Falha na execução do crawler: {e}")
        
        return banco_dados

def save_event(cidade, data_evento, descricao):
    """Adiciona eventos fixos (Jogos da Copa) ao banco (RF05)."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
    else:
        data = {"voos": [], "carros": [], "hoteis": [], "eventos_fixos": []}
    
    # Evita duplicar o mesmo jogo
    if not any(e['cidade'] == cidade and e['data'] == data_evento for e in data['eventos_fixos']):
        data['eventos_fixos'].append({
            "cidade": cidade, 
            "data": data_evento, 
            "descricao": descricao
        })
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"⚽ Evento em {cidade} no dia {data_evento} salvo.")