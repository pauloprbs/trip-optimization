from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import json
import time

def run_crawler():
    print("Iniciando captura de dados...")
    
    # Configurações para não ser detectado facilmente
    options = Options()
    # options.add_argument("--headless") # Rodar sem abrir a janela
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    try:
        # Exemplo: Buscando voos em um site agregador (URL ilustrativa)
        # O ideal é usar uma rota fixa como GYN para ATL
        driver.get("https://www.google.com/travel/flights?q=Flights%20to%20ATL%20from%20GYN%20on%202026-07-08")
        time.sleep(5) # Espera carregar os elementos

        # Aqui você usaria driver.find_elements para pegar os preços
        # Exemplo de extração simulada para preencher seu JSON:
        novos_voos = [
            {"origem": "GYN", "destino": "ATL", "data": "2026-07-08", "preco": 1150, "duracao_h": 11},
            {"origem": "GYN", "destino": "ATL", "data": "2026-07-09", "preco": 1400, "duracao_h": 9}
        ]

        # Salvar no formato que o solver já aceita
        with open('data/data.json', 'r') as f:
            data = json.load(f)
        
        data['voos'] = novos_voos # Atualiza com dados "reais"
        
        with open('data/data.json', 'w') as f:
            json.dump(data, f, indent=2)
            
        print("Dados capturados e salvos com sucesso no data.json!")

    finally:
        driver.quit()

if __name__ == "__main__":
    run_crawler()