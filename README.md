# ⚽ World Cup 2026 Trip Optimizer

Sistema inteligente de planejamento logístico e otimização multimodal para torcedores da Copa do Mundo de 2026. O projeto utiliza **Programação Linear Inteira Mista (MILP)** para definir a rota mais eficiente entre cidades-sede, equilibrando custos financeiros e tempo de viagem.

![Interface do Sistema](figs/ui.png)

## 🎯 Proposta do Projeto
O sistema resolve o problema de encontrar a melhor rota entre eventos com datas fixas (jogos), permitindo que o usuário personalize sua prioridade: maior economia financeira ou maior conforto (menor tempo de deslocamento).

## 🚀 Principais Funcionalidades

### 🔍 Coleta Inteligente de Dados
Integração com um **Crawler automático** (Selenium) que captura preços e durações de voos reais diretamente da web. O sistema gerencia essas informações em um cache local (JSON), garantindo performance e disponibilidade mesmo sem consultas repetitivas à rede.

### 📅 Garantia de Itinerário
O modelo matemático assegura que todos os trechos selecionados respeitem o cronograma dos jogos. O sistema invalida automaticamente rotas que não permitam ao torcedor chegar ao destino antes do início do evento cadastrado.

### ⚖️ Otimização Multiobjetivo
Através de um motor de cálculo avançado, o sistema avalia milhares de combinações para minimizar o "Score Z" da viagem. Isso significa encontrar o ponto de equilíbrio ideal entre o custo das passagens, diárias de hotéis e o desgaste físico do passageiro.

### 🏗️ Arquitetura Moderna e Portátil
O projeto foi construído de forma modular, separando a interface visual da lógica de negócio e do motor de busca. Além disso, é totalmente distribuído via **Docker**, garantindo que o ambiente (incluindo o navegador para o crawler) funcione de forma idêntica em qualquer computador.

## 🧠 Inteligência de Decisão (O Caso dos Hubs)
O coração do sistema é o solver **CBC (Coin-or branch-and-cut)**. Durante os testes práticos, o otimizador demonstrou inteligência logística ao identificar que:
* Para sair de **Goiânia (GYN)**, o uso de transporte terrestre até o hub de **Brasília (BSB)**, seguido de voo internacional, gerou uma economia de **$1.592,00** em comparação à rota tradicional via São Paulo (GRU).
* O sistema é capaz de decidir entre diferentes modais (Carro vs. Avião) baseado na distância e no tempo de trânsito configurado.

## 🐳 Como Executar via Docker

Para rodar o projeto sem configurações manuais de dependências ou drivers:

1.  Certifique-se de que a porta `8501` está livre.
2.  No terminal, na raiz do projeto, execute:
    ```bash
    docker-compose up --build
    ```
3.  Acesse: `http://localhost:8501`

## 📂 Organização do Repositório
```text
.
├── crawler/         # Automação de coleta de dados (Scraping)
├── data/            # Persistência de dados e cache (JSON)
├── figs/            # Documentação visual (Imagens)
├── optimization/    # Modelagem matemática e lógica do Solver
├── ui/              # Interface visual em Streamlit
├── data_manager.py  # Orquestrador central do fluxo de dados
├── Dockerfile       # Configuração do ambiente isolado
└── docker-compose.yml