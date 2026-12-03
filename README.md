## Sobre o projeto

Este repositório reúne o código, os resultados e o protótipo do TCC, que compara métodos de previsão de demanda de baixa complexidade em uma base pública de vendas, com o objetivo de apoiar a decisão de reposição de estoque em micro e pequenos negócios.

Foram comparados cinco métodos, avaliados separadamente para cada produto em 30 semanas de teste:

- **Ingênuo:** a previsão da próxima semana é a demanda da semana atual (método de referência);
- **SES** (Suavização Exponencial Simples), com $\alpha$ escolhido no treino para cada produto;
- **SEA** (Suavização Exponencial Adaptativa) com janela deslizante de 4, 8 e 16 semanas, em que o $\alpha$ é reestimado a cada semana.

O método selecionado foi implementado em um protótipo web, que ilustra como ele poderia ser incorporado a uma ferramenta de apoio à decisão.

## Estrutura do repositório

> Ajuste os nomes das pastas e dos arquivos conforme a organização real do repositório.

```
.
├── README.md
├── LICENSE
├── requirements.txt
├── tcc/                  # texto do TCC (PDF e/ou fontes LaTeX)
├── dados/                # base de dados e instruções de download
├── experimentos/         # scripts em Python: ingênuo, SES e SEA
├── resultados/           # tabelas (MAE, RMSE, desvio padrão) e figuras
└── prototipo/            # protótipo web
    ├── index.html
    ├── css/
    ├── js/               # produtos.js, previsao.js, app.js
    └── testes/           # testes do módulo de previsão
```

## Dados

- **Base:** [Coffee Sales](https://www.kaggle.com/datasets/ihelon/coffee-sales/data), de Yaroslav Isaienkov ([@ihelon](https://www.kaggle.com/ihelon)), no Kaggle, sob licença **CC0 (domínio público)**.
- **Conteúdo:** 3.636 vendas de 8 tipos de café, de 01/03/2024 a 23/03/2025. Cada linha é uma venda, com as colunas `date`, `datetime`, `cash_type`, `card` (anonimizado), `money` e `coffee_name`.
- **Preparação:** a demanda semanal de cada café é o número de vendas na semana, obtido pelo agrupamento de `coffee_name`. As semanas vão de segunda a domingo e são numeradas de 1 a 56; as semanas sem venda recebem demanda 0. A semana 1 (26/02 a 03/03/2024) tem dados apenas de sexta a domingo.
- **Divisão:** treino nas semanas 1 a 26 e teste nas semanas 27 a 56 (26/08/2024 a 23/03/2025), em ordem cronológica.
- Os scripts leem o arquivo `index_1.csv`. Coloque o CSV do Kaggle em `dados/` e ajuste o caminho, se necessário.
