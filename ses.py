import pandas as pd
import numpy as np
from math import sqrt
import matplotlib.pyplot as plt

ALFAS_CANDIDATOS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
CAFES = ['Americano', 'Americano with Milk', 'Cappuccino', 'Cocoa', 'Cortado', 'Espresso', 'Hot Chocolate', 'Latte']

# suavização exponencial simples
def ses(demanda_real, demanda_prevista, alfa):
    return alfa*demanda_real + (1-alfa)*demanda_prevista

df = pd.read_csv("index_1.csv", parse_dates=['datetime'])

df['date'] = pd.to_datetime(df['date'])
df['week_period'] = df['date'].dt.to_period('W')
semanas_ordenadas = sorted(df['week_period'].unique())
semana_para_numero = {semana: i + 1 for i, semana in enumerate(semanas_ordenadas)}
df['week_num'] = df['week_period'].map(semana_para_numero)


df_treino = df.loc[df['week_num'].between(1, 26)].copy()
df_teste = df.loc[df['week_num'].between(27, 56)].copy()

demanda_prevista_treino = []
demanda_prevista_teste = []

tabela_erros_treino_mae = pd.DataFrame()
tabela_erros_treino_rmse = pd.DataFrame()

tabela_erros_teste_mae = pd.DataFrame()
tabela_erros_teste_rmse = pd.DataFrame()
tabela_erros_desvio_padrao = pd.DataFrame()
tabela_erros_desvio_padrao_mae = pd.DataFrame()

demanda_real_semana_26 = {}

print("TREINAMENTO")
print("="*100)
for alfa in ALFAS_CANDIDATOS:

    for cafe in CAFES:
        dados = df_treino[df_treino['coffee_name'] == cafe]
        demanda_semanal = dados.groupby('week_num').size().reindex(
            range(1, 26 + 1), fill_value=0
        ) # Preenche todos as semanas que não tinham valor, por não ter venda, com valor 0

        demanda_real_semanal = demanda_semanal.values
        demanda_prevista_treino = [demanda_real_semanal[0]]
        mae = []
        rmse = []

        for i in range(1, len(demanda_real_semanal)):
            previsao = ses(demanda_real_semanal[i-1], demanda_prevista_treino[i-1], alfa)
            demanda_prevista_treino.append(previsao)

            mae.append(abs(demanda_real_semanal[i] - demanda_prevista_treino[i]))
            rmse.append((demanda_real_semanal[i] - demanda_prevista_treino[i])**2)

        tabela_erros_treino_mae.loc[cafe, alfa] = sum(mae) / len(mae)
        tabela_erros_treino_rmse.loc[cafe, alfa] = sqrt(sum(rmse) / len(rmse))

        demanda_real_semana_26[cafe] = demanda_real_semanal[-1]

print("Tabela MAE")
print(tabela_erros_treino_mae.round(2))
# tabela_erros_treino_mae.round(2).to_excel("metodologia/mae_treino.xlsx")
print("\nTabela RMSE")
print(tabela_erros_treino_rmse.round(2))
# tabela_erros_treino_rmse.round(2).to_excel("metodologia/rmse_treino.xlsx")
print("="*100)

melhor_alfa_cafe = {}

for cafe in CAFES:
    alfa_mae = tabela_erros_treino_mae.loc[cafe].idxmin()
    alfa_rmse = tabela_erros_treino_rmse.loc[cafe].idxmin()

    menor_erro_mae = tabela_erros_treino_mae.loc[cafe].min()
    menor_erro_rmse = tabela_erros_treino_rmse.loc[cafe].min()

    melhor_alfa_cafe[cafe] = alfa_mae

    print(f"{cafe}: Alfa = {alfa_mae} | MAE = {menor_erro_mae:.2f}", end=" ======== ")
    print(f"{cafe}: Alfa = {alfa_rmse} | RMSE = {menor_erro_rmse:.2f}")

print("="*100)

tabela_erros_historico = pd.DataFrame()
tabela_previsao_historico = pd.DataFrame()
resultados_teste = pd.DataFrame(index=CAFES)

print("TESTE")
for cafe in CAFES:
    dados = df_teste[df_teste['coffee_name'] == cafe]
    demanda_semanal = dados.groupby('week_num').size().reindex(
        range(27, 56 + 1), fill_value=0
    ) # Preenche todos as semanas que não tinham valor, por não ter venda, com valor 0

    alfa = melhor_alfa_cafe[cafe]
    demanda_real_semanal = demanda_semanal.values
    demanda_prevista_teste = [demanda_real_semana_26[cafe]]
    mae = []
    rmse = []
    erros = []

    print(cafe)
    print(demanda_real_semanal)

    for i in range(len(demanda_real_semanal)):
        previsao = ses(demanda_real_semanal[i], demanda_prevista_teste[i], alfa)
        print(demanda_real_semanal[i], " ", demanda_prevista_teste[i], " ", alfa, " ", previsao)
        demanda_prevista_teste.append(previsao)

        mae.append(abs(demanda_real_semanal[i] - demanda_prevista_teste[i]))
        rmse.append((demanda_real_semanal[i] - demanda_prevista_teste[i])**2)
        erros.append(round(demanda_real_semanal[i] - demanda_prevista_teste[i], 2))

    tabela_previsao_historico[cafe] = demanda_prevista_teste
    tabela_erros_historico[cafe] = erros
    tabela_erros_teste_mae.loc[cafe, alfa] = round(sum(mae) / len(mae), 2)
    tabela_erros_teste_rmse.loc[cafe, alfa] = round(sqrt(sum(rmse) / len(rmse)), 2)
    tabela_erros_desvio_padrao.loc[cafe, alfa] = round(np.std(erros, ddof=0), 2)
    tabela_erros_desvio_padrao_mae.loc[cafe, alfa] = round(np.std(mae, ddof=0), 2)

    resultados_teste.loc[cafe, 'Melhor Alfa'] = alfa
    resultados_teste.loc[cafe, 'MAE'] = tabela_erros_teste_mae.loc[cafe, alfa]
    resultados_teste.loc[cafe, 'RMSE'] = tabela_erros_teste_rmse.loc[cafe, alfa]
    resultados_teste.loc[cafe, 'Desvio Padrão'] = tabela_erros_desvio_padrao.loc[cafe, alfa]
    resultados_teste.loc[cafe, 'DP MAE'] = tabela_erros_desvio_padrao_mae.loc[cafe, alfa]

# print(resultados_teste)
# resultados_teste.to_csv("metodologia/dados/resultados_teste.csv")
print("="*100)

# print(tabela_erros_historico)
# print(tabela_erros_desvio_padrao_mae)
print(resultados_teste)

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
#     'historico_erros_SES.png',
#     dpi=300,
#     bbox_inches='tight'
# )

# plt.show()
