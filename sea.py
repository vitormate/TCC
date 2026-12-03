import pandas as pd
import numpy as np
from math import sqrt
import matplotlib.pyplot as plt

ALFAS_CANDIDATOS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
CAFES = ['Americano', 'Americano with Milk', 'Cappuccino', 'Cocoa', 'Cortado', 'Espresso', 'Hot Chocolate', 'Latte']
JANELA = 4
ALFA_PADRAO = 0.5

# suavização exponencial simples
def ses(demanda_real, demanda_prevista, alfa):
    return alfa*demanda_real + (1-alfa)*demanda_prevista

def calibrar_alfa(demanda_real, demanda_prevista):
    melhor_alfa = None
    menor_erro = float('inf')

    for alfa in ALFAS_CANDIDATOS:
        erros = []
        for i in range(1, len(demanda_real)):
            previsao = ses(demanda_real[i - 1], demanda_prevista[i - 1], alfa)

            erros.append(abs(demanda_real[i] - previsao))

        erro = sum(erros) / len(erros)

        if erro < menor_erro:
            menor_erro = erro
            melhor_alfa = alfa

    return melhor_alfa


df = pd.read_csv("index_1.csv", parse_dates=['datetime'])

df['date'] = pd.to_datetime(df['date'])
df['week_period'] = df['date'].dt.to_period('W')
semanas_ordenadas = sorted(df['week_period'].unique())
semana_para_numero = {semana: i + 1 for i, semana in enumerate(semanas_ordenadas)}
df['week_num'] = df['week_period'].map(semana_para_numero)

df_sea = df.loc[df['week_num'].between(23, 56)].copy()

tabela_erros_mae = pd.DataFrame()
tabela_erros_rmse = pd.DataFrame()
tabela_erros_desvio_padrao = pd.DataFrame()
alfas_por_cafe = {}
tabela_erros_historico = pd.DataFrame()
tabela_erros_desvio_padrao_mae = pd.DataFrame()

for cafe in CAFES:
    dados = df[df['coffee_name'] == cafe]
    demanda_semanal = dados.groupby('week_num').size().reindex(
        range(57-30-JANELA, 56 + 1), fill_value=0
    ) # Preenche todos as semanas que não tinham valor, por não ter venda, com valor 0
    
    demanda_real_semanal = demanda_semanal.values
    demanda_prevista = [demanda_real_semanal[0]]
    alfas_usados = [ALFA_PADRAO]
    mae = []
    rmse = []
    erros = []

    for i in range(1, len(demanda_real_semanal)):
        if i >= JANELA:
            alfa_atual = calibrar_alfa(demanda_real_semanal[i - JANELA:i], demanda_prevista[i - JANELA:i])

        else:
            alfa_atual = ALFA_PADRAO
        
        previsao = ses(demanda_real_semanal[i - 1], demanda_prevista[i - 1], alfa_atual)
        alfas_usados.append(alfa_atual)
        demanda_prevista.append(previsao)

        if i >= JANELA:
            mae.append(abs(demanda_real_semanal[i] - demanda_prevista[i]))
            rmse.append((demanda_real_semanal[i] - demanda_prevista[i])**2)
            erros.append(round(demanda_real_semanal[i] - demanda_prevista[i], 2))

    tabela_erros_mae.loc[cafe, 'mae'] = sum(mae) / len(mae)
    tabela_erros_rmse.loc[cafe, 'rmse'] = sqrt(sum(rmse) / len(rmse))
    tabela_erros_desvio_padrao.loc[cafe, 'desvio_padrao'] = round(np.std(erros, ddof=0), 2)
    tabela_erros_desvio_padrao_mae.loc[cafe, 'DP MAE'] = round(np.std(mae, ddof=0), 2)
    tabela_erros_historico[cafe] = erros
    alfas_por_cafe[cafe] = alfas_usados
    # print(len(alfas_usados[4:]))
    # print(alfas_usados[4:])

print("Tabela MAE")
print(tabela_erros_mae.round(2))
# tabela_erros_mae.round(2).to_csv(f"metodologia/dados/mae_sea_{JANELA}.csv")

print("\nTabela RMSE")
print(tabela_erros_rmse.round(2))
# tabela_erros_rmse.round(2).to_csv(f"metodologia/dados/rmse_sea_{JANELA}.csv")

semanas = list(range(57-30-JANELA, 56 + 1))

# for cafe in CAFES:
#     plt.figure(figsize=(10, 4))
#     plt.plot(semanas, alfas_por_cafe[cafe], marker='o')
#     plt.axvline((27 - JANELA) + JANELA, color='gray', linestyle='--', label='início da calibração')
#     plt.ylim(0, 1)
#     plt.xlabel('Semana')
#     plt.ylabel('Alfa usado')
#     plt.title(f'Evolução do alfa - {cafe}')
#     plt.legend()
#     plt.grid(alpha=0.3)
#     plt.tight_layout()

#     nome_arquivo = f"metodologia/graficos/alfa_janela_{JANELA}_{cafe.replace(' ', '_').lower()}.png"
#     plt.savefig(nome_arquivo, dpi=150)
#     plt.show()
#     plt.close()

print("="*100)
print('Desvio padrão')
print(tabela_erros_desvio_padrao_mae)
print('Histórico')
print(tabela_erros_historico)


# # Criação da grade: 4 linhas e 2 colunas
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
#     f'historico_erros_SEA_{JANELA}.png',
#     dpi=300,
#     bbox_inches='tight'
# )

# plt.show()
