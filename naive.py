import pandas as pd
import numpy as np
from math import sqrt
import matplotlib.pyplot as plt

CAFES = ['Americano', 'Americano with Milk', 'Cappuccino', 'Cocoa', 'Cortado', 'Espresso', 'Hot Chocolate', 'Latte']

df = pd.read_csv("index_1.csv", parse_dates=['datetime'])
print(df.head(10))
# print(df.tail())
df['date'] = pd.to_datetime(df['date'])
df['week_period'] = df['date'].dt.to_period('W')
semanas_ordenadas = sorted(df['week_period'].unique())
semana_para_numero = {semana: i + 1 for i, semana in enumerate(semanas_ordenadas)}
df['week_num'] = df['week_period'].map(semana_para_numero)
print(df.head(10))
df_naive = df.loc[df['week_num'].between(26, 56)].copy()
# print(df_naive.head(10))
# print(df_naive.tail(10))
demanda_prevista = []

tabela_erros_mae = pd.DataFrame()
tabela_erros_rmse = pd.DataFrame()
tabela_erros_desvio_padrao = pd.DataFrame()
tabela_erros_historico = pd.DataFrame()
tabela_erros_desvio_padrao_mae = pd.DataFrame()

for cafe in CAFES:
    dados = df_naive[df_naive['coffee_name'] == cafe]
    demanda_semanal = dados.groupby('week_num').size().reindex(
        range(26, 56 + 1), fill_value=0
    ) # Preenche todos as semanas que não tinham valor, por não ter venda, com valor 0

    demanda_real_semanal = demanda_semanal.values
    demanda_prevista = demanda_real_semanal[:-1]
    mae = []
    rmse = []
    erros = []

    for i in range(1, len(demanda_real_semanal)):

        mae.append(abs(demanda_real_semanal[i] - demanda_prevista[i-1]))
        rmse.append((demanda_real_semanal[i] - demanda_prevista[i-1])**2)
        erros.append(demanda_real_semanal[i] - demanda_prevista[i-1])

    tabela_erros_mae.loc[cafe, "MAE"] = sum(mae) / len(mae)
    tabela_erros_rmse.loc[cafe, "RMSE"] = sqrt(sum(rmse) / len(rmse))
    tabela_erros_desvio_padrao.loc[cafe, "Desvio Padrão"] = np.std(erros, ddof=0)
    tabela_erros_desvio_padrao_mae.loc[cafe, 'DP MAE'] = round(np.std(mae, ddof=0), 2)
    tabela_erros_historico[cafe] = erros

print("Tabela MAE")
print(tabela_erros_mae.round(2))
# tabela_erros_mae.round(2).to_csv("metodologia/mae_naive.csv")

print("\nTabela RMSE")
print(tabela_erros_rmse.round(2))
# tabela_erros_rmse.round(2).to_csv("metodologia/rmse_naive.csv")

print("\nTabela Desvio Padrão")
print(tabela_erros_desvio_padrao_mae)
# tabela_erros_desvio_padrao.round(2).to_csv("metodologia/dp_naive.csv")


# Criação da grade: 4 linhas e 2 colunas
# fig, axes = plt.subplots(4, 2, figsize=(16, 16))
# axes = axes.flatten()

# for i, cafe in enumerate(CAFES):

#     ax = axes[i]

#     # Histórico dos erros do café
#     ax.plot(
#         tabela_erros_historico.index,
#         tabela_erros_historico[cafe],
#         color='royalblue',
#         linewidth=1.8,
#         marker='o',
#         markersize=3
#     )

#     # Linha de referência do erro zero
#     ax.axhline(
#         y=0,
#         color='red',
#         linestyle='--',
#         linewidth=1.2,
#         alpha=0.7
#     )

#     # Título e rótulos
#     ax.set_title(
#         cafe,
#         fontsize=12,
#         fontweight='bold'
#     )

#     ax.set_ylabel('Erro de previsão')
#     ax.set_xlabel('Semanas de Teste')

#     # Configuração dos eixos
#     ax.set_xticks(range(len(tabela_erros_historico)))
#     ax.grid(
#         True,
#         linestyle='--',
#         alpha=0.4
#     )

# # Ajustes de espaçamento
# plt.tight_layout()
# plt.subplots_adjust(
#     top=0.93,
#     hspace=0.4,
#     wspace=0.25
# )

# # Salvar imagem
# plt.savefig(
#     f'historico_erros_NAIVE.png',
#     dpi=300,
#     bbox_inches='tight'
# )

# plt.show()
