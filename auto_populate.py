from data_manager import get_trip_data
import time

# Definição dos trechos lógicos para a sua viagem
trechos_para_popular = [
    # 1. Conexões Internas (Hubs)
    {"origem": "GYN", "destino": "GRU", "data": "2026-07-07"},
    {"origem": "GYN", "destino": "BSB", "data": "2026-07-07"},
    
    # 2. Voos Internacionais saindo dos Hubs
    {"origem": "GRU", "destino": "ATL", "data": "2026-07-08"},
    {"origem": "BSB", "destino": "ATL", "data": "2026-07-08"},
    
    # 3. Trecho entre Cidades dos Jogos (EUA)
    {"origem": "ATL", "destino": "MSY", "data": "2026-07-15"}
]

print("🚀 Iniciando Automação de Captura Real...")

for trecho in trechos_para_popular:
    print(f"📡 Buscando: {trecho['origem']} -> {trecho['destino']} em {trecho['data']}...")
    try:
        # O forcar_crawler=True garante que ele ignore o lixo antigo e pegue novo
        get_trip_data(trecho['origem'], trecho['destino'], trecho['data'], forcar_crawler=True)
        print(f"✅ Sucesso!")
        # Pequena pausa para o Google não bloquear o robô
        time.sleep(2) 
    except Exception as e:
        print(f"❌ Erro no trecho {trecho['origem']}: {e}")

print("\n🎯 Banco de dados alimentado com sucesso! Agora execute o Streamlit.")