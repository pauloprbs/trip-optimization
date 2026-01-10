from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time

def run_real_crawler(origem, destino, data_ida):
    # Configurações do Navegador
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # No Docker, o binário costuma ficar aqui:
    chrome_options.binary_location = "/usr/bin/google-chrome"
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    
    # URL de busca (Google Flights é um bom exemplo para o trabalho)
    url = f"https://www.google.com/travel/flights?q=Flights%20to%20{destino}%20from%20{origem}%20on%20{data_ida}%20oneway"
    
    voos_encontrados = []
    
    try:
        driver.get(url)
        time.sleep(5) # Tempo para carregar os preços reais

        # Busca simples por elementos que contenham valores monetários (ajuste conforme o site)
        precos = driver.find_elements(By.XPATH, "//span[contains(text(), '$') or contains(text(), 'R$')]")
        
        for p in precos[:3]: # Pega os 3 primeiros preços encontrados
            try:
                valor = int(''.join(filter(str.isdigit, p.text)))
                if valor > 0:
                    voos_encontrados.append({
                        "origem": origem,
                        "destino": destino,
                        "data": data_ida,
                        "preco": valor,
                        "duracao_h": 10 # Valor fixo para simplificar o teste agora
                    })
            except:
                continue
    finally:
        driver.quit()
        
    return voos_encontrados