from data_manager import get_trip_data

datas_para_testar = ["2026-07-08", "2026-07-10", "2026-07-12", "2026-07-15"]

print("🚀 Populando banco de dados para a apresentação...")
for data in datas_para_testar:
    # O True força o crawler a buscar mesmo se já tiver algo no cache
    get_trip_data("GYN", "ATL", data, forcar_crawler=True)
    get_trip_data("ATL", "MSY", data, forcar_crawler=True)

print("✅ Banco pronto! Agora volte ao Streamlit e tente otimizar.")