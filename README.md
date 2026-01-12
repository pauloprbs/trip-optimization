# ⚽ World Cup 2026 Trip Optimizer: Prova de Conceito Logística

**Alunos:** Carlos Cabral, Eduardo Martins e Paulo Renato Baliza Silva

Este projeto apresenta uma solução tecnológica para o planejamento de itinerários multimodais durante a Copa do Mundo de 2026. A implementação integra técnicas de **Web Scraping**, **Persistência de Dados** e **Programação Linear Inteira Mista (MILP)**, culminando em uma Prova de Conceito (PoC) conteinerizada.

![Interface do Sistema](figs/ui.png)

## 1. Modelagem Matemática (MILP)
A engine de otimização foi modelada como um problema de minimização multiobjetivo.

### 1.1 Função Objetivo
Minimizamos o **Score Z**, definido pela ponderação entre custos financeiros e tempo total de trânsito:
$$\min Z = \alpha \cdot (C_{transporte} + C_{hospedagem}) + \beta \cdot (T_{transito})$$
Onde:
* $\alpha$: Peso atribuído à economia financeira.
* $\beta$: Peso atribuído à eficiência temporal (conforto).

### 1.2 Restrições Estruturais
* **Continuidade de Fluxo:** Garante que, para cada cidade intermediária visitada, o número de trechos de entrada seja igual ao de saída (conservação de fluxo).
* **Janelas de Tempo (Eventos):** Define que a data de chegada ao destino ($D_{chegada}$) deve ser estritamente menor ou igual à data do evento ($D_{evento}$), garantindo a presença nos jogos.
* **Multimodalidade:** O solver avalia simultaneamente arcos de rede representados por voos comerciais e deslocamentos terrestres (carro), selecionando a combinação de menor custo global.

## 2. Implementação do Crawler
A captura de dados de mercado é realizada por um motor de busca automatizado:

* **Tecnologia:** Selenium WebDriver com execução em modo *headless*.
* **Dinâmica de Coleta:** O crawler simula navegação humana em agregadores de passagens para extrair preços e durações reais.
* **Robustez:** Implementação de seletores CSS resilientes e estratégias de espera implícita para lidar com o carregamento assíncrono de dados das companhias aéreas.

## 3. Arquitetura de Software e Persistência
Seguindo princípios de modularidade, a implementação foi dividida em camadas:

* **Data Manager (Controlador):** Atua como um *middleware* que gerencia o fluxo entre a interface e o motor de dados.
* **Cache Inteligente:** Implementação de persistência em JSON que funciona como uma base de dados local. Antes de acionar o crawler (processo oneroso), o sistema verifica se há registros históricos válidos para a rota solicitada, otimizando o tempo de resposta.
* **Interface (Frontend):** Desenvolvida em Streamlit, permitindo manipulação dinâmica de parâmetros de otimização em tempo real.



## 4. Prova de Conceito e Resultados
A viabilidade do modelo foi testada através de um cenário complexo envolvendo hubs regionais e internacionais.

* **Inteligência de Rede:** O sistema demonstrou eficiência ao sugerir o uso de transporte terrestre entre Goiânia e o hub internacional de Brasília, resultando em uma redução de custo superior a **30%** em comparação com voos de conexão domésticos tradicionais.
* **Escalabilidade:** Através do **Docker**, a solução garante que a pilha tecnológica (Python, Solver CBC e Google Chrome) seja isolada e replicável em qualquer infraestrutura.

## 5. Como Executar via Docker
1.  Certifique-se de que a porta `8501` está livre.
2.  Execute o comando na raiz do projeto:
    ```bash
    docker-compose up --build
    ```
3.  Acesse `http://localhost:8501`.

## 6. Estrutura do Repositório
* `/crawler`: Lógica de extração de dados web.
* `/optimization`: Modelagem PuLP e lógica do solver MILP.
* `/data`: Base de dados JSON persistente.
* `/ui`: Código da interface Streamlit.
* `data_manager.py`: Orquestrador central da Prova de Conceito.